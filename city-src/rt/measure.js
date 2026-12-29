// Dev-only look check: render the page with city.py's ortho audit camera (az -45, el 35) and compare it with the Cycles still.
//   (await import('/city-src/rt/measure.js')).run('overview' | 'street')  -> per-region mean colours + mean abs difference
// Samples (pixel + region) are classified once by raycast and kept in localStorage, so before/after use the same pixels.
import * as THREE from 'three';

const CAMS = {   // city.py cams: target (m), ortho width (m), still size, file
  overview: { t: [-27, 47, 0], w: 168, W: 1600, H: 900, img: '/city-src/final/city_overview_4k.png', step: 36 },
  street: { t: [2.5, -1.5, 0], w: 16, W: 1200, H: 900, img: '/city-src/final/city_street.png', step: 30 },
};

function orthoCam(c) {
  const { T } = window.__rt;
  const h = c.w * c.H / c.W, el = THREE.MathUtils.degToRad(35), az = THREE.MathUtils.degToRad(-45);
  const cam = new THREE.OrthographicCamera(-c.w / 2, c.w / 2, h / 2, -h / 2, 0.1, 600);
  const tgt = T(...c.t);
  const v = new THREE.Vector3(Math.cos(el) * Math.cos(az), Math.sin(el), -Math.cos(el) * Math.sin(az));   // Blender VIEW -> Y-up
  cam.position.copy(tgt).addScaledVector(v, 200); cam.lookAt(tgt); cam.updateMatrixWorld();
  return { cam, tgt };
}

function classify(hit) {   // same rules as rt_bake.py region()
  const o = hit.object, look = (o.name.split('|')[1] || '');
  if (look === 'water') return 'sea';
  if (look !== 'solid' && look !== 'prop') return null;
  const n = hit.face.normal.clone().transformDirection(o.matrixWorld), h = hit.point.y, north = -hit.point.z;
  if (n.y > 0.85) {
    if (h > 2.5) return 'roof';
    if (h > 0.5) return null;
    if (north >= 70 && north <= 76.5 && h < 0.3) return 'sand';
    if (h < 0.06) return 'road';
    const col = o.geometry.attributes.color; if (!col) return null;
    const i = hit.face.a, r = col.getX(i), g = col.getY(i), b = col.getZ(i);
    return g > r * 1.08 && g > b * 1.08 ? 'lawn' : 'pavement';
  }
  if (Math.abs(n.y) < 0.3 && h > 0.6) return 'wall';
  return null;
}

const STILLS = {};   // decoded stills, per url + size (a 4k PNG decode takes seconds; minutes in a hidden pane)
async function still(c) {
  const k = c.img + c.W; if (STILLS[k]) return STILLS[k];
  const im = new Image(); im.src = c.img; await im.decode();
  const cv = new OffscreenCanvas(c.W, c.H), x = cv.getContext('2d');
  x.drawImage(im, 0, 0, c.W, c.H);
  return (STILLS[k] = x.getImageData(0, 0, c.W, c.H).data);
}

export async function run(name = 'overview', o = {}) {
  if (o.bg) { window.__mres = null; run(name, { ...o, bg: false }).then(r => { window.__mres = r; }, e => { window.__mres = 'ERR ' + e.message; }); return 'started'; }   // hidden pane: start, read window.__mres later
  if (o.brief) { const r = await run(name, { ...o, brief: false }); return Object.entries(r).map(([k, v]) => typeof v === 'object' && v.n ? `${k} n${v.n} rt${v.rt} cy${v.cycles} d${v.dMean} g${v.gain} hi${v.hiPct}` : typeof v === 'object' ? '' : `${k} ${v}`).join('\n'); }
  const c = { ...CAMS[name], ...(o.img ? { img: o.img } : {}) }, { renderer, scene } = window.__rt;
  const { cam, tgt } = orthoCam(c);
  const key = 'rt.measure.' + name;
  let S = !o.reclassify && JSON.parse(localStorage.getItem(key) || 'null');
  if (!S) {
    const rc = new THREE.Raycaster(), meshes = []; scene.traverse(m => { if (m.isMesh && m.visible && m.name.includes('|')) meshes.push(m); });   // city meshes only (rigs, birds, cars are unnamed)
    S = [];
    for (let py = c.step / 2; py < c.H; py += c.step) for (let px = c.step / 2; px < c.W; px += c.step) {
      rc.setFromCamera(new THREE.Vector2(px / c.W * 2 - 1, 1 - py / c.H * 2), cam);
      const hit = rc.intersectObjects(meshes, false)[0];
      const k = hit && classify(hit); if (k) S.push([px, py, k]);
    }
    localStorage.setItem(key, JSON.stringify(S));
  }
  // render at the still's size, pixel ratio 1, no fog, shadow box on the view target (as frame() does)
  const size = renderer.getSize(new THREE.Vector2()), pr = renderer.getPixelRatio(), fog = scene.fog;
  renderer.setPixelRatio(1); renderer.setSize(c.W, c.H, false); scene.fog = null;
  let sun; scene.traverse(l => { if (l.isDirectionalLight) sun = l; });
  const sd = sun.position.clone().sub(sun.target.position), st0 = sun.target.position.clone();
  sun.target.position.copy(tgt); sun.position.copy(tgt).add(sd); sun.target.updateMatrixWorld(); sun.updateMatrixWorld();
  renderer.render(scene, cam);
  sun.target.position.copy(st0); sun.position.copy(st0).add(sd);
  const cv = new OffscreenCanvas(c.W, c.H), x = cv.getContext('2d'); x.drawImage(renderer.domElement, 0, 0, c.W, c.H);
  const A = x.getImageData(0, 0, c.W, c.H).data;
  renderer.setPixelRatio(pr); renderer.setSize(size.x, size.y, false); scene.fog = fog;
  const B = await still(c);
  // the stills sit a few px off this camera (measured by align()): sample them at the registered offset, kept with the samples
  const ak = key + '.align'; let al = !o.reclassify && JSON.parse(localStorage.getItem(ak) || 'null');
  if (!o.align) al = { dx: 0, dy: 0 };   // registration was unreliable (street best shift at the search edge): off by default
  else if (!al) { al = await align(name, name === 'street' ? 24 : 12); localStorage.setItem(ak, JSON.stringify(al)); }
  const R = {};
  for (const [px, py, k] of S) {
    if (px + al.dx < 3 || px + al.dx > c.W - 4 || py + al.dy < 3 || py + al.dy > c.H - 4) continue;
    const r = R[k] || (R[k] = { n: 0, a: [0, 0, 0], b: [0, 0, 0], d: 0 });
    let sa = [0, 0, 0], sb = [0, 0, 0];
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
      const i = ((py + dy) * c.W + px + dx) * 4;
      const j = i + (al.dy * c.W + al.dx) * 4;
      for (let ch = 0; ch < 3; ch++) { sa[ch] += A[i + ch] / 25; sb[ch] += B[j + ch] / 25; }
      const la = A[i] * 0.3 + A[i + 1] * 0.59 + A[i + 2] * 0.11, lb = B[j] * 0.3 + B[j + 1] * 0.59 + B[j + 2] * 0.11;
      r.ha = (r.ha || 0) + (la > (o.hi || 140)); r.hb = (r.hb || 0) + (lb > (o.hi || 140));   // bright-pixel share (glint/foam)
    }
    r.n++; for (let ch = 0; ch < 3; ch++) { r.a[ch] += sa[ch]; r.b[ch] += sb[ch]; r.d += Math.abs(sa[ch] - sb[ch]) / 3; }
  }
  const out = {};
  let all = 0, n = 0, dm = 0;
  const lin = v => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
  for (const [k, r] of Object.entries(R)) {
    const rt = r.a.map(v => v / r.n), cy = r.b.map(v => v / r.n);
    out[k] = { n: r.n, rt: rt.map(Math.round), cycles: cy.map(Math.round), meanAbs: +(r.d / r.n).toFixed(1),
      dMean: +((Math.abs(rt[0] - cy[0]) + Math.abs(rt[1] - cy[1]) + Math.abs(rt[2] - cy[2])) / 3).toFixed(1),   // region mean colour difference
      hiPct: [+(100 * r.ha / r.n / 25).toFixed(2), +(100 * r.hb / r.n / 25).toFixed(2)],   // [page, still]
      gain: rt.map((v, i) => +(lin(cy[i]) / Math.max(1e-4, lin(v))).toFixed(3)) };   // linear gain that would match the means
    dm += out[k].dMean * r.n;
    all += r.d; n += r.n;
  }
  out.all = +(all / n).toFixed(1); out.allMean = +(dm / n).toFixed(1);
  if (o.thumb) { const t = new OffscreenCanvas(480, Math.round(480 * c.H / c.W)); t.getContext('2d').drawImage(cv, 0, 0, t.width, t.height); out.thumb = t; }
  return out;
}

// registration check: best integer shift (at 1/4 scale) of the page render against the still, by mean abs luma difference
export async function align(name = 'overview', R = 10) {
  const c = CAMS[name], { renderer, scene } = window.__rt, { cam } = orthoCam(c);
  const size = renderer.getSize(new THREE.Vector2()), pr = renderer.getPixelRatio();
  renderer.setPixelRatio(1); renderer.setSize(c.W, c.H, false); renderer.render(scene, cam);
  const w = c.W / 4 | 0, h = c.H / 4 | 0, g = src => { const o = new OffscreenCanvas(w, h), x = o.getContext('2d'); x.drawImage(src, 0, 0, w, h); const d = x.getImageData(0, 0, w, h).data, L = new Float32Array(w * h); for (let i = 0; i < w * h; i++) L[i] = d[i * 4] * 0.3 + d[i * 4 + 1] * 0.59 + d[i * 4 + 2] * 0.11; return L; };
  const A = g(renderer.domElement); renderer.setPixelRatio(pr); renderer.setSize(size.x, size.y, false);
  const im = new Image(); im.src = c.img; await im.decode(); const B = g(im);
  let best = [1e9, 0, 0];
  for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++) {
    let s = 0, n = 0;
    for (let y = R; y < h - R; y += 2) for (let x = R; x < w - R; x += 2) { s += Math.abs(A[y * w + x] - B[(y + dy) * w + x + dx]); n++; }
    if (s / n < best[0]) best = [s / n, dx * 4, dy * 4];
  }
  return { diff: +best[0].toFixed(1), dx: best[1], dy: best[2] };
}

// forced-frame cost at the page's own size + pixel ratio: ms per frame (gl.finish), draws, tris, for the start and overview views
export function bench(n = 30) {
  const { renderer, scene, camera, controls, glide, T, hero } = window.__rt, gl = renderer.getContext(), out = {};
  const views = { start: [T(hero.x, hero.y, 1), 40], overview: [T(-27, 30, 0), 200] };
  for (const [k, [t, d]] of Object.entries(views)) {
    glide(t, d, 0); controls.update();
    renderer.render(scene, camera); gl.finish();
    const t0 = performance.now();
    for (let i = 0; i < n; i++) renderer.render(scene, camera);
    gl.finish();
    const i = renderer.info.render;
    out[k] = { ms: +((performance.now() - t0) / n).toFixed(2), calls: i.calls, tris: i.triangles };
  }
  const c = renderer.domElement;
  out.canvas = [c.width, c.height, renderer.getPixelRatio()];
  return out;
}

// Dev: frame a city point (x, y m) from az/el at distance d and force one render (works with the pane hidden: no rAF needed).
export function view(x, y, d = 60, el = 30, az = -45) {
  const R = window.__rt, t = R.T(x, y, 0), e = el * Math.PI / 180, a = az * Math.PI / 180;
  ['welcome', 'welcomeScrim'].forEach(id => document.getElementById(id)?.setAttribute('hidden', ''));
  R.controls.target.copy(t);
  R.camera.position.copy(t).add(R.T(0, 0, 0).set(Math.cos(e) * Math.sin(-a), Math.sin(e), Math.cos(e) * Math.cos(a)).multiplyScalar(d));
  R.controls.update(); R.renderer.render(R.scene, R.camera);
  const i = R.renderer.info.render; return { calls: i.calls, tris: i.triangles, bad: R.renderer.info.programs.filter(p => p.diagnostics && !p.diagnostics.runnable).length };
}

// Dev: luma/colour stats of a box (in a 640x400 copy of the canvas) after a forced render, fog off: mean rgb, mean L, share L > hi
export function stat(x0, y0, w, h, hi = 150) {
  const R = window.__rt, fog = R.scene.fog; R.scene.fog = null; R.renderer.render(R.scene, R.camera); R.scene.fog = fog;
  const c = new OffscreenCanvas(640, 400), x = c.getContext('2d'); x.drawImage(R.renderer.domElement, 0, 0, 640, 400);
  const d = x.getImageData(x0, y0, w, h).data, n = d.length / 4, m = [0, 0, 0]; let s = 0, k = 0;
  for (let i = 0; i < d.length; i += 4) { const L = d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11; s += L; if (L > hi) k++; for (let j = 0; j < 3; j++) m[j] += d[i + j] / n; }
  return { rgb: m.map(Math.round), L: +(s / n).toFixed(1), hiPct: +(100 * k / n).toFixed(2) };
}

// Dev: the page rendered from a still's camera (same size, no fog), as a JPEG data URL (cdp.mjs ortho saves it for A/B with the still)
export async function orthoShot(name = 'overview') {
  const c = CAMS[name], { renderer, scene } = window.__rt, { cam, tgt } = orthoCam(c);
  const size = renderer.getSize(new THREE.Vector2()), pr = renderer.getPixelRatio(), fog = scene.fog;
  renderer.setPixelRatio(1); renderer.setSize(c.W, c.H, false); scene.fog = null;
  let sun; scene.traverse(l => { if (l.isDirectionalLight && l.castShadow) sun = l; });
  const sd = sun.position.clone().sub(sun.target.position), st0 = sun.target.position.clone();
  sun.target.position.copy(tgt); sun.position.copy(tgt).add(sd); sun.target.updateMatrixWorld(); sun.updateMatrixWorld();
  renderer.render(scene, cam);
  const url = renderer.domElement.toDataURL('image/jpeg', 0.85);
  sun.target.position.copy(st0); sun.position.copy(st0).add(sd);
  renderer.setPixelRatio(pr); renderer.setSize(size.x, size.y, false); scene.fog = fog;
  return url;
}
