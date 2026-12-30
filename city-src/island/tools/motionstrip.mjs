// motionstrip.mjs <outdir> <WxH> <url> <name> <timeline> : load page, Look around, zoom in x2, then run a timeline while shooting a centre crop every 50 ms.
// timeline: "ms:act;ms:act" act = D:code | U:code | J:angleDeg (joystick finger to angle, 0 = up, cw) | JE (finger up) | END
// writes <name>_NN.jpg and <name>.json (t, plus ours' hero yaw/roll/speed when window.__rt exists)
import { writeFileSync, mkdirSync } from 'node:fs';
const PORT = +process.env.CDP_PORT || 9462, ZOOM = +(process.env.ZOOM ?? 2), CROP = +(process.env.CROP || 0.42);
const [out, size, url, name, tl] = process.argv.slice(2); mkdirSync(out, { recursive: true });
const t = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find(t => t.type === 'page');
const ws = new WebSocket(t.webSocketDebuggerUrl); let id = 0; const wait = {};
let onFrame = null;
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait[m.id]) { wait[m.id](m); delete wait[m.id]; } else if (m.method === 'Page.screencastFrame' && onFrame) onFrame(m.params); };
await new Promise(r => { ws.onopen = r; });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ev = async js => (await send('Runtime.evaluate', { expression: js, awaitPromise: true, returnByValue: true })).result?.result?.value;
const [w, h] = size.split('x').map(Number), mobile = w < 700;
await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile });
await send('Emulation.setTouchEmulationEnabled', { enabled: mobile, maxTouchPoints: mobile ? 5 : 0 });
await send('Page.enable');
// virtual clock: free-running until __manual = true, then each __step(n) advances exactly n x 1/60 s and runs the queued rAF callbacks (frame-exact strips, headless speed no matter)
await send('Page.addScriptToEvaluateOnNewDocument', { source: `(() => { const pn = performance.now.bind(performance), raf = window.requestAnimationFrame.bind(window); let off = 0, vt = 0, q = [];
  window.__manual = false; performance.now = () => window.__manual ? vt : pn() + off;
  window.requestAnimationFrame = cb => { if (!window.__manual) return raf(t => cb(window.__manual ? vt : pn() + off)); q.push(cb); return q.length; };
  window.__go = () => { vt = pn() + off; window.__manual = true; };
  window.__step = n => { for (let i = 0; i < n; i++) { vt += 1000 / 60; const c = q; q = []; c.forEach(f => { try { f(vt); } catch (e) {} }); } return vt; }; })()` });
await send('Page.navigate', { url }); for (let i = 0; i < 60; i++) { await sleep(1000); if (await ev(`[...document.querySelectorAll('button')].some(b => /look around/i.test(b.innerText))`)) break; } await sleep(1500);
const click = async txt => { const r = await ev(`(() => { const el = [...document.querySelectorAll('button,a,[role=button]')].find(b => ((b.innerText||'') + ' ' + (b.getAttribute('aria-label')||'')).toLowerCase().includes(${JSON.stringify(txt)})); if (!el) return null; const r = el.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2]; })()`);
  if (!r) return console.log('no', txt);
  const ty = mobile ? ['touchStart', 'touchEnd'] : ['mousePressed', 'mouseReleased'];
  for (const type of ty) await send(mobile ? 'Input.dispatchTouchEvent' : 'Input.dispatchMouseEvent', mobile ? { type, touchPoints: type === 'touchEnd' ? [] : [{ x: r[0], y: r[1] }] } : { type, x: r[0], y: r[1], button: 'left', clickCount: 1 }); };
await click('look around'); await sleep(2500); for (let i = 0; i < ZOOM; i++) { await click('zoom in'); await sleep(700); } await sleep(1500);
// joystick centre: ours .u-joy; his: bottom-left area guess (overridable JOY=x,y)
let J = process.env.JOY ? process.env.JOY.split(',').map(Number) : JSON.parse(await ev(`JSON.stringify((() => { const e = document.querySelector('.u-joy'); if (!e) return null; const r = e.getBoundingClientRect(); return [r.x + r.width/2, r.y + r.height/2]; })())`) || 'null');
const key = (type, code) => send('Input.dispatchKeyEvent', { type, code, key: code.startsWith('Shift') ? 'Shift' : code.startsWith('Key') ? code.slice(3).toLowerCase() : code.replace('Arrow', 'Arrow'), windowsVirtualKeyCode: code.startsWith('Shift') ? 16 : code.startsWith('Key') ? code.charCodeAt(3) : 0, modifiers: type === 'keyDown' && code.startsWith('Shift') ? 8 : 0 });
let fingerDown = false;
const joy = async deg => { const a = deg * Math.PI / 180, p = { x: J[0] + Math.sin(a) * 45, y: J[1] - Math.cos(a) * 45, id: 1 };
  if (!fingerDown) { await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: J[0], y: J[1], id: 1 }] }); fingerDown = true; }
  await send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [p] }); };
const steps = tl.split(';').map(s => { const [ms, act] = s.split(':'); return { ms: +ms, act: s.slice(ms.length + 1) }; });
const log = []; let si = 0; const end = steps.find(s => s.act === 'END').ms, EVERY = 3;   // shot every 3 frames = 50 ms
await ev('__go()'); await ev('__step(2)');
let n = 0;
for (let f = 0; f * 1000 / 60 <= end; f += EVERY) {
  const now = f * 1000 / 60;
  while (si < steps.length && steps[si].ms <= now) { const a = steps[si++].act;
    if (a.startsWith('D:')) await key('keyDown', a.slice(2)); else if (a.startsWith('U:')) await key('keyUp', a.slice(2));
    else if (a.startsWith('J:')) await joy(+a.slice(2)); else if (a === 'JE') { await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); fingerDown = false; } }
  await ev(`__step(${EVERY})`);
  const st = await ev(`window.__rt ? [+__rt.G.hero.yaw.toFixed(3), +__rt.G.hero.speed.toFixed(2), __rt.ui.getState().ride, ...(() => { const h = __rt.G.hero, c = __rt.camera; c.updateMatrixWorld(); const v = [h.x, h.z + 0.9, -h.y, 1], m = c.matrixWorldInverse.elements, P = c.projectionMatrix.elements, mul = (M, a) => [0, 1, 2, 3].map(r => M[r] * a[0] + M[4 + r] * a[1] + M[8 + r] * a[2] + M[12 + r] * a[3]); const q = mul(P, mul(m, v)); return [Math.round((q[0] / q[3] + 1) / 2 * innerWidth), Math.round((1 - q[1] / q[3]) / 2 * innerHeight)]; })()] : null`);
  const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 80 });
  writeFileSync(`${out}/${name}_${String(n++).padStart(3, '0')}.jpg`, Buffer.from(r.result.data, 'base64'));
  log.push({ t: Math.round(now), s: st });
}
const t0 = Date.now() - 1;
writeFileSync(`${out}/${name}.json`, JSON.stringify(log)); console.log(name, 'frames', n, 'joy', J);
ws.close(); process.exit(0);
