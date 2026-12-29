// Dev: drive a headless Chrome (real GPU) over CDP, so page checks don't depend on the app's (often hidden, throttled) browser pane.
//   node rt/cdp.mjs start                       -> launches Chrome on port 9333 (kept running; profile in final/tmp_chrome)
//   node rt/cdp.mjs eval "<js>" [WxH] [url]     -> evaluates <js> (awaited) in the city page and prints the JSON result
//   node rt/cdp.mjs shot <out.jpg> [WxH] [url]  -> screenshot of the page as it is
//   node rt/cdp.mjs stop
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url)), PORT = 9333;
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const DEF_URL = 'http://localhost:5200/city-src/rt/index.html?stats';
const [cmd, a1, a2, a3] = process.argv.slice(2);

if (cmd === 'start') {
  const prof = resolve(HERE, '../final/tmp_chrome'); mkdirSync(prof, { recursive: true });
  spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`, '--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--no-first-run', 'about:blank'],
    { detached: true, stdio: 'ignore' }).unref();
  console.log('started'); process.exit(0);
}

async function page() {
  const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  let t = list.find(t => t.type === 'page');
  if (!t) t = await (await fetch(`http://127.0.0.1:${PORT}/json/new?about:blank`, { method: 'PUT' })).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl); let id = 0; const wait = {};
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait[m.id]) { wait[m.id](m); delete wait[m.id]; } };
  await new Promise(r => { ws.onopen = r; });
  const send = (method, params = {}) => new Promise(r => { const i = ++id; wait[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
  return { send, ws, url: t.url };
}

async function prep(p, size, url) {
  if (size) {   // no size: keep the current emulation
    const [w, h] = size.split('x').map(Number), mobile = w < 700;
    await p.send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: mobile ? 3 : 1, mobile });
    await p.send('Emulation.setTouchEmulationEnabled', { enabled: mobile, maxTouchPoints: mobile ? 5 : 0 });
  }
  const u = url || (p.url.startsWith('http') ? p.url : DEF_URL);   // no url: stay on the page that is open
  if (p.url !== u || process.env.RELOAD) {
    await p.send('Page.enable');
    await p.send('Page.navigate', { url: u });
    await new Promise(r => setTimeout(r, 1500));
    await p.send('Runtime.evaluate', { expression: `new Promise(r => { const t = setInterval(() => { if (window.__rt && __rt.stats.loadMs) { clearInterval(t); r(); } }, 200); })`, awaitPromise: true });
    await p.send('Runtime.evaluate', { expression: `import('/city-src/rt/measure.js?' + Date.now()).then(m => { window.M = m; })`, awaitPromise: true });
  }
}

if (cmd === 'eval') {
  const p = await page(); await prep(p, a2, a3);
  const r = await p.send('Runtime.evaluate', { expression: `(async () => { if (!window.M) window.M = await import('/city-src/rt/measure.js?' + Date.now()); return await (async () => (${a1}))(); })()`, awaitPromise: true, returnByValue: true });
  console.log(r.result.exceptionDetails ? 'ERR ' + JSON.stringify(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text).slice(0, 800) : JSON.stringify(r.result.result.value, null, 0));
  p.ws.close(); process.exit(0);
}
if (cmd === 'shot') {
  const p = await page(); await prep(p, a2, a3);
  const r = await p.send('Page.captureScreenshot', { format: 'jpeg', quality: 82 });
  writeFileSync(a1, Buffer.from(r.result.data, 'base64')); console.log('saved', a1);
  p.ws.close(); process.exit(0);
}
if (cmd === 'ortho') {   // node rt/cdp.mjs ortho overview|street out.jpg
  const p = await page(); await prep(p, null, null);
  const r = await p.send('Runtime.evaluate', { expression: `(async () => { if (!window.M) window.M = await import('/city-src/rt/measure.js?' + Date.now()); return M.orthoShot('${a1}'); })()`, awaitPromise: true, returnByValue: true });
  writeFileSync(a2, Buffer.from(r.result.result.value.split(',')[1], 'base64')); console.log('saved', a2); p.ws.close(); process.exit(0);
}
if (cmd === 'stop') { try { const p = await page(); await p.send('Browser.close'); } catch (e) { /* not running */ } console.log('stopped'); process.exit(0); }
