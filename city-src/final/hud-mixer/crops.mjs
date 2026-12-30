// Tile crops for island/mixer.html: one shot of ui-preview per slot option, clipped to that slot's containers.
// node crops.mjs [cdpPort=9455] [slot,slot (default all)] [desk]  -> island/mix-crops/<slot>-<n>.jpg (dev server on 5207 must be running)
import { writeFileSync, mkdirSync } from 'node:fs';
const PORT = +process.argv[2] || 9455, BASE = 'http://127.0.0.1:5207/city-src/island/ui-preview.html';
const OUT = new URL('../../island/mix-crops/', import.meta.url);
mkdirSync(OUT, { recursive: true });
// slot: [state, selectors, options, desktop?]
const JOBS = {
  // desktop slot first: once touch is emulated, (hover: none) sticks and the page stays is-phone (no .u-cam)
  zoom: ['play', '.u-cam', [1, 2, 3, 4], true],
  nav: ['play', '.u-nav', [1, 2, 3, 4, 5]],
  chip: ['play', '.u-name', [1, 2, 3, 4, 5]],
  menu: ['menu', '.u-drop', [1, 2, 3, 4, 5]],
  panel: ['panel', '.u-panel', [1, 2, 3, 4, 5]],
  toast: ['toast', '.u-toast', [1, 2, 3]],
  pass: ['passport', '.u-pass', [1, 2, 3, 4, 5]],
  ctrl: ['play', '.u-joy,.u-acts', [1, 2, 3]],
  skin: ['play', '.u-joy,.u-acts', ['a', 'b', 'c', 'd', 'e']],
  icon: ['play', '.u-nav', [1, 2, 3]],
};
const extra = { 'nav-5': 's=menu', 'chip-4': 'nav=3' };
// desktop crops that need more than the slot's own box: nav 4 is the whole top bar, nav 5 only shows beside an open menu
const DSEL = { 'nav-4': '.u-top', 'nav-5': '.u-nav,.u-drop' };
const t = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find(t => t.type === 'page');
const ws = new WebSocket(t.webSocketDebuggerUrl); let id = 0; const wait = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait[m.id]) { wait[m.id](m); delete wait[m.id]; } };
await new Promise(r => { ws.onopen = r; });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ev = async js => (await send('Runtime.evaluate', { expression: js, returnByValue: true })).result?.result?.value;
let first = true, misses = [];
const ONLY = process.argv[3]?.split(','), DESK = process.argv[4] === 'desk'; // desk: every slot at 1440 -> d-<slot>-<n>.jpg
for (const [slot, [state, sel, opts, desk0]] of Object.entries(JOBS)) { const desk = desk0 || DESK; if (ONLY && !ONLY.includes(slot)) continue;
  const [w, h] = desk ? [1440, 900] : [390, 844];
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: desk ? 1 : 2, mobile: !desk });
  // same phone as refshot.mjs: touch + iPhone UA (phone-only layouts key off touch)
  await send('Emulation.setTouchEmulationEnabled', { enabled: !desk, maxTouchPoints: desk ? 0 : 5 });
  await send('Emulation.setUserAgentOverride', { userAgent: desk ? '' : 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' });
  for (const n of opts) {
    const q = new URLSearchParams(`s=${state}&${slot}=${n}&dev=${desk ? "desk" : "phone"}`); // extra overrides (nav-5 needs s=menu, not a second s)
    for (const [k, v] of new URLSearchParams(extra[`${slot}-${n}`] || '')) q.set(k, v);
    const url = `${BASE}?${q}`;
    await send('Page.navigate', { url }); await sleep(first ? 5000 : 2600); first = false;
    // union of visible boxes, padded, kept inside the viewport
    const csel = (desk && DSEL[`${slot}-${n}`]) || sel;
    const r = await ev(`(() => { let a = [1e9, 1e9, -1e9, -1e9];
      for (const el of document.querySelectorAll(${JSON.stringify(csel)})) { const b = el.getBoundingClientRect(), cs = getComputedStyle(el);
        if (b.width < 4 || b.height < 4 || cs.visibility === 'hidden' || +cs.opacity < .05 || cs.display === 'none') continue;
        a = [Math.min(a[0], b.left), Math.min(a[1], b.top), Math.max(a[2], b.right), Math.max(a[3], b.bottom)]; }
      return a[2] < 0 ? null : a; })()`);
    let [x0, y0, x1, y1] = r || [0, 0, w, h];
    if (!r) misses.push(`${slot}-${n}`);
    x0 = Math.max(0, x0 - 12); y0 = Math.max(0, y0 - 12); x1 = Math.min(w, x1 + 12); y1 = Math.min(h, y1 + 12);
    const cw = x1 - x0, ch = y1 - y0, scale = Math.min(desk ? 1 : 2, 360 / Math.max(cw, ch * 1.6)) / (desk ? 1 : 2);
    const s = await send('Page.captureScreenshot', { format: 'jpeg', quality: 82, clip: { x: x0, y: y0, width: cw, height: ch, scale: Math.max(scale, .2) } });
    writeFileSync(new URL(`${DESK ? "d-" : ""}${slot}-${n}.jpg`, OUT), Buffer.from(s.result.data, 'base64'));
  }
}
console.log('done; full-screen fallbacks:', misses.join(' ') || 'none');
ws.close(); process.exit(0);
