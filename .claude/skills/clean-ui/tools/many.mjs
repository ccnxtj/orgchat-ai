// Screenshots of OrgChat in light and dark, on desktop and phone.
// node shot.mjs <output-folder> ["JavaScript to run first"] [url]
// To see screens after login: LOGIN=somchai:'Passw0rd!123' node shot.mjs out "showView('leave')" http://127.0.0.1:5077/
// Needs Node 22+ and Chrome. Set CHROME if Chrome is installed somewhere else.
import { spawn } from 'node:child_process';
import { readFileSync, mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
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
  const m = JSON.parse(e.data); if (m.method==='Runtime.exceptionThrown') console.log('EXC', (m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text).slice(0,400)); if (m.method==='Runtime.consoleAPICalled' && m.params.type==='error') console.log('ERR', m.params.args.map(a=>a.value||a.description||'').join(' ').slice(0,300)); if (m.method==='Page.javascriptDialogOpening') cdp('Page.handleJavaScriptDialog',{accept:true});
  if (m.id) { pending.get(m.id)(m.result ?? m.error); pending.delete(m.id); }
};
const cdp = (method, params = {}) => new Promise(r => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async expression => {
  const r = await cdp('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) console.error('page error:', r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
  return r.result?.value;
};

await cdp('Page.enable'); await cdp('Runtime.enable'); await cdp('Log.enable');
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


const items = process.env.ITEMS.split('|');
const phone = process.env.PHONE;
await cdp('Emulation.setDeviceMetricsOverride', phone ? { width: 390, height: 844, deviceScaleFactor: 1, mobile: true } : { width: +(process.env.W || 1440), height: +(process.env.H || 800), deviceScaleFactor: 1, mobile: false });
await cdp('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: process.env.THEME || 'light' }] });
await cdp('Page.navigate', { url }); await sleep(4000);
if (process.env.INIT) await js(readFileSync(process.env.INIT, 'utf8') + ';0'); // e.g. fake API answers
for (const [i, it] of items.entries()) {
  await js(it.includes('(') ? it : `showView('${it}')`); await sleep(1500);
  await js("document.querySelectorAll('.chat-notification-toast,.app-toast').forEach(t=>t.remove())");
  const o = await js('document.documentElement.scrollWidth - innerWidth'); if (o > 0) console.log(it, 'OVERFLOW', o);
  if (process.env.AUDIT) { console.log('## ' + it); console.log(await js(readFileSync(process.env.AUDIT, 'utf8'))); }
  const { data } = await cdp('Page.captureScreenshot', { format: 'png' }); writeFileSync(join(out, `m${String(i).padStart(2, '0')}.png`), Buffer.from(data, 'base64'));
}
await cdp('Browser.close'); process.exit(0);
