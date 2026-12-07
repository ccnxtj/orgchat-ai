// Screenshots of OrgChat in light and dark, on desktop and phone.
// node shot.mjs <output-folder> ["JavaScript to run first"] [url]
// To see screens after login: LOGIN=somchai:'Passw0rd!123' node shot.mjs out "showView('leave')" http://127.0.0.1:5077/
// Needs Node 22+ and Chrome. Set CHROME if Chrome is installed somewhere else.
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [out, action = '', url = 'http://localhost:5005/'] = process.argv.slice(2);
if (!out) { console.error('usage: node shot.mjs <output-folder> ["js"] [url]'); process.exit(1); }
mkdirSync(out, { recursive: true });

const port = 9334;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const chrome = spawn(process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', [
  '--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${process.env.LOGIN ? join(tmpdir(), 'clean-ui-login') : mkdtempSync(join(tmpdir(), 'clean-ui-'))}`,
  '--no-first-run', 'about:blank'], { stdio: 'ignore' });
chrome.on('error', e => { console.error('Chrome did not start:', e.message); process.exit(1); });

let page;
for (let i = 0; i < 40 && !page; i++) {
  await sleep(250);
  try { page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page'); } catch { /* not up yet */ }
}
if (!page) { console.error('Chrome did not answer'); chrome.kill(); process.exit(1); }

const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise(r => { ws.onopen = r; });
let id = 0;
const pending = new Map();
ws.onmessage = e => {
  const m = JSON.parse(e.data);
  if (m.id) { pending.get(m.id)(m.result ?? m.error); pending.delete(m.id); }
};
const cdp = (method, params = {}) => new Promise(r => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async expression => {
  const r = await cdp('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) console.error('page error:', r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
  return r.result?.value;
};

await cdp('Page.enable');
await cdp('Network.enable');
await cdp('Network.setCacheDisabled', { cacheDisabled: true }); await cdp('Network.setBypassServiceWorker', { bypass: true });
await cdp('Emulation.setFocusEmulationEnabled', { enabled: true });

if (process.env.LOGIN) {
  const [username, ...rest] = process.env.LOGIN.split(':');
  await cdp('Page.navigate', { url });
  await sleep(2500);
  // The session is kept between runs, because the app limits how often you can log in
  await js(`localStorage.setItem('orgchat_tour_done', '1'); window.pdpaConsent?.saveConsent(true, false, false)`);
  const login = await js(`fetch('/api/status').then(r => r.ok ? 'ok' : fetch('/api/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: ${JSON.stringify(JSON.stringify({ username, password: rest.join(':') }))} }).then(r => r.ok ? 'ok' : r.text()))`);
  if (login !== 'ok') { console.error('login failed:', login); await cdp('Browser.close'); process.exit(1); }
}

for (const [device, width, height, mobile] of [['desktop', 1440, 800, false], ['phone', 390, 844, true]]) {
  for (const theme of ['light', 'dark']) {
    await cdp('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: mobile ? 2 : 1, mobile });
    // A fresh profile has no saved theme, so the app follows this setting
    await cdp('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: theme }] });
    const nav = await cdp('Page.navigate', { url });
    if (nav.errorText) { console.error(`${url}: ${nav.errorText}. Is the app running?`); await cdp('Browser.close'); process.exit(1); }
    await sleep(4500);
    if (action) { const value = await js(action); if (value !== undefined) console.log(value); await sleep(1000); }
    const overflow = await js('document.documentElement.scrollWidth - innerWidth');
    const { data } = await cdp('Page.captureScreenshot', { format: 'png' });
    const file = join(out, `${device}-${theme}.png`);
    writeFileSync(file, Buffer.from(data, 'base64'));
    console.log(file, overflow > 0 ? `OVERFLOWS by ${overflow}px` : 'ok');
  }
}
await cdp('Browser.close');
process.exit(0);
