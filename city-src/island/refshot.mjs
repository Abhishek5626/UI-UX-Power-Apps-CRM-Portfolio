// node refshot.mjs <outdir> <WxH> <url> <steps...>  steps: n:kbps (throttle; 0 = off) | b:pat,pat (block urls) | h:pat (hold matching requests forever: freezes the loading frame) | K:code,ms,name,every (hold a key, shot every <every> ms -> name_00..) | D:code / U:code (key down / up) | S:ms,name,every (shots only) | g:url (navigate) | w:ms | s:name | c:text (click button/link containing text) | t:x,y (tap) | d:x1,y1,x2,y2 (drag) | e:js
import { writeFileSync, mkdirSync } from 'node:fs';
const PORT = +process.env.CDP_PORT || 9444;
const [out, size, url, ...steps] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const t = list.find(t => t.type === 'page');
const ws = new WebSocket(t.webSocketDebuggerUrl); let id = 0; const wait = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait[m.id]) { wait[m.id](m); delete wait[m.id]; } };
await new Promise(r => { ws.onopen = r; });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const [w, h] = size.split('x').map(Number), mobile = w < 700;
await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: +process.env.DPR || (mobile ? 3 : 1), mobile });
await send('Emulation.setTouchEmulationEnabled', { enabled: mobile, maxTouchPoints: mobile ? 5 : 0 });
if (mobile) await send('Emulation.setUserAgentOverride', { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' });
await send('Page.enable');
if (url !== '-') { await send('Page.navigate', { url }); await sleep(2000); }
const ev = async js => (await send('Runtime.evaluate', { expression: js, awaitPromise: true, returnByValue: true })).result?.result?.value;
const tap = async (x, y) => {
  if (mobile) { for (const type of ['touchStart', 'touchEnd']) await send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] }); }
  else { for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 }); }
};
for (const s of steps) {
  const [k, v] = [s[0], s.slice(2)];
  if (k === 'n') { await send('Network.enable'); await send('Network.setCacheDisabled', { cacheDisabled: +v > 0 }); await send('Network.emulateNetworkConditions', { offline: false, latency: +v ? 40 : 0, downloadThroughput: +v ? +v * 128 : -1, uploadThroughput: -1 }); }
  else if (k === 'b') { await send('Network.enable'); await send('Network.setBlockedURLs', { urls: v ? v.split(',') : [] }); }
  else if (k === 'h') await send('Fetch.enable', { patterns: [{ urlPattern: v }] });
  else if (k === 'K' || k === 'S') {
    const a = v.split(','), [code, ms, name, every] = k === 'K' ? [a[0], +a[1], a[2], +(a[3] || 200)] : [null, +a[0], a[1], +(a[2] || 200)];
    const key = code && { code, key: code === 'Space' ? ' ' : code.startsWith('Key') ? code.slice(3).toLowerCase() : code, windowsVirtualKeyCode: code === 'Space' ? 32 : code.startsWith('Key') ? code.charCodeAt(3) : code === 'ShiftLeft' ? 16 : 0 };
    if (key) await send('Input.dispatchKeyEvent', { type: 'keyDown', ...key });
    const t0 = Date.now(); let n = 0;
    while (Date.now() - t0 < ms) { const t = Date.now(); const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 70, clip: { x: 0, y: 0, width: w, height: h, scale: mobile ? 0.25 : 0.45 } }); writeFileSync(`${out}/${name}_${String(n++).padStart(2, '0')}.jpg`, Buffer.from(r.result.data, 'base64')); const left = every - (Date.now() - t); if (left > 0) await sleep(left); }
    if (key) await send('Input.dispatchKeyEvent', { type: 'keyUp', ...key });
    console.log('frames', name, n, 'in', Date.now() - t0, 'ms');
  }
  else if (k === 'D' || k === 'U') await send('Input.dispatchKeyEvent', { type: k === 'D' ? 'keyDown' : 'keyUp', code: v, key: v.startsWith('Shift') ? 'Shift' : v, windowsVirtualKeyCode: v.startsWith('Shift') ? 16 : 0, modifiers: k === 'D' && v.startsWith('Shift') ? 8 : 0 });
  else if (k === 'g') await send('Page.navigate', { url: v });
  else if (k === 'w') await sleep(+v);
  else if (k === 's') { const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 80 }); writeFileSync(`${out}/${v}.jpg`, Buffer.from(r.result.data, 'base64')); console.log('shot', v); }
  else if (k === 'c') { const r = await ev(`(() => { const el = [...document.querySelectorAll('button,a,[role=button]')].find(b => ((b.innerText||'') + ' ' + (b.getAttribute('aria-label')||'')).toLowerCase().includes(${JSON.stringify(v.toLowerCase())})); if (!el) return 'none'; const r = el.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2]; })()`); if (r === 'none') console.log('no', v); else { await tap(r[0], r[1]); console.log('click', v); } }
  else if (k === 't') { const [x, y] = v.split(',').map(Number); await tap(x, y); }
  else if (k === 'd') { const [x1, y1, x2, y2] = v.split(',').map(Number);
    await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: x1, y: y1 }] });
    for (let i = 1; i <= 10; i++) { await send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: x1 + (x2 - x1) * i / 10, y: y1 + (y2 - y1) * i / 10 }] }); await sleep(40); }
    await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); }
  else if (k === 'e') console.log(String(JSON.stringify(await ev(v))).slice(0, 1500));
}
ws.close(); process.exit(0);
