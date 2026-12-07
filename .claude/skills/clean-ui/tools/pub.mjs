// node pub.mjs <out> <width> <height> <light|dark> "url|js" "|js on the same page" ...
// FULL=1 takes the whole page. WAIT=5000 waits longer after the js, needed after a login.
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os'; import { join } from 'node:path';
const [out, w, h, theme, ...items] = process.argv.slice(2);
rmSync(out, { recursive: true, force: true }); mkdirSync(out, { recursive: true });
const port = 9335, sleep = ms => new Promise(r => setTimeout(r, ms));
spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${mkdtempSync(join(tmpdir(), 'pub-'))}`, '--no-first-run', 'about:blank'], { stdio: 'ignore' });
let page; for (let i = 0; i < 40 && !page; i++) { await sleep(250); try { page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === 'page'); } catch {} }
const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; });
let id = 0; const pending = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { pending.get(m.id)(m.result ?? m.error); pending.delete(m.id); }
  else if (m.method === 'Page.javascriptDialogOpening') { console.log('  DIALOG', m.params.type, m.params.message); cdp('Page.handleJavaScriptDialog', { accept: true }); }
  else if (m.method === 'Runtime.exceptionThrown') console.log('  JS ERROR', m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
const cdp = (method, params = {}) => new Promise(r => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async x => { const r = await Promise.race([cdp('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true }), sleep(40000).then(() => ({ result: { value: 'TIMEOUT' } }))]); return r.exceptionDetails ? 'ERR ' + (r.exceptionDetails.exception?.description ?? r.exceptionDetails.text) : r.result?.value; };
await cdp('Page.enable'); await cdp('Runtime.enable'); await cdp('Network.enable'); await cdp('Network.setCacheDisabled', { cacheDisabled: true });
await cdp('Emulation.setFocusEmulationEnabled', { enabled: true });
await cdp('Emulation.setDeviceMetricsOverride', { width: +w, height: +h, deviceScaleFactor: w < 500 ? 2 : 1, mobile: w < 500 });
await cdp('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: theme }] });
let n = 0;
for (const it of items) {
  const [url, ...act] = it.split('|'); 
  if (url) { await cdp('Page.navigate', { url: 'http://127.0.0.1:5077/' + url }); await sleep(1300); }
  if (act.length) { const v = await js(act.join('|')); if (v !== undefined) console.log('  ->', v); await sleep(+(process.env.WAIT || 900)); }
  const o = await js('document.documentElement.scrollWidth - innerWidth');
  const full = process.env.FULL ? { captureBeyondViewport: true, clip: { x: 0, y: 0, width: +w, height: await js('document.documentElement.scrollHeight'), scale: 1 } } : {};
  const { data } = await cdp('Page.captureScreenshot', { format: 'png', ...full });
  writeFileSync(join(out, `m${String(n++).padStart(2, '0')}.png`), Buffer.from(data, 'base64'));
  console.log(url, o > 0 ? 'OVERFLOW ' + o : 'ok', await js('location.pathname+location.search'));
}
await cdp('Browser.close'); process.exit(0);
