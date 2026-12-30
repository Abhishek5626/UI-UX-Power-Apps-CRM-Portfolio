(() => {
const S = window.__hisScene || (window.__rt && window.__rt.scene); if (!S) return 'noscene';
S.updateMatrixWorld(true);
const s2l = c => c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4), l2s = c => c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055;
const hex = (r, g, b) => '#' + [r, g, b].map(v => Math.max(0, Math.min(255, Math.round(l2s(v) * 255 / 4) * 4)).toString(16).padStart(2, '0')).join('');
const texCache = new Map();
const pix = t => { if (!t || !t.image) return null; if (texCache.has(t)) return texCache.get(t); let r = null; try { const im = t.image, w = im.width, h = im.height; if (w && h && w * h <= 4194304) { const c = new OffscreenCanvas(w, h), x = c.getContext('2d'); x.drawImage(im, 0, 0); r = { w, h, d: x.getImageData(0, 0, w, h).data, flip: t.flipY }; } } catch (e) {} texCache.set(t, r); return r; };
const tf = (e, x, y, z) => [e[0]*x+e[4]*y+e[8]*z+e[12], e[1]*x+e[5]*y+e[9]*z+e[13], e[2]*x+e[6]*y+e[10]*z+e[14]];
const mul = (a, b) => { const o = new Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) o[j*4+i] = a[i]*b[j*4] + a[4+i]*b[j*4+1] + a[8+i]*b[j*4+2] + a[12+i]*b[j*4+3]; return o; };
const out = [];
S.traverse(o => {
  if (!o.isMesh && !o.isPoints && !o.isLine) return; const g = o.geometry; if (!g || !g.attributes.position) return;
  const P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, C = g.attributes.color, I = g.index;
  const mats = Array.isArray(o.material) ? o.material : [o.material];
  const ntri = (I ? I.count : P.count) / 3;
  if (!g.boundingBox) g.computeBoundingBox(); const bb = g.boundingBox; const e = o.matrixWorld.elements;
  const cnt = o.isInstancedMesh ? o.count : 1; const ms = [];
  for (let k = 0; k < Math.min(cnt, 400); k++) { let m = e; if (o.isInstancedMesh) m = mul(e, Array.from(o.instanceMatrix.array.slice(k*16, k*16+16))); ms.push(m); }
  let mn = [1e9,1e9,1e9], mx = [-1e9,-1e9,-1e9];
  for (const m of ms) for (const cx of [bb.min.x, bb.max.x]) for (const cy of [bb.min.y, bb.max.y]) for (const cz of [bb.min.z, bb.max.z]) { const p = tf(m, cx, cy, cz); for (let i = 0; i < 3; i++) { mn[i] = Math.min(mn[i], p[i]); mx[i] = Math.max(mx[i], p[i]); } }
  // one instance size (world)
  const m0 = ms[0]; const cx0=(bb.min.x+bb.max.x)/2, cy0=bb.min.y, cz0=(bb.min.z+bb.max.z)/2; const pos = ms.slice(0,80).map(m => tf(m, cx0, cy0, cz0).map(v => +v.toFixed(2))); const sx = Math.hypot(m0[0], m0[1], m0[2]), sy = Math.hypot(m0[4], m0[5], m0[6]), sz = Math.hypot(m0[8], m0[9], m0[10]);
  const one = [(bb.max.x-bb.min.x)*sx, (bb.max.y-bb.min.y)*sy, (bb.max.z-bb.min.z)*sz].map(v => +v.toFixed(3));
  const hist = { up: {}, side: {}, down: {} }; let vcs = 0, vcn = 0;
  const step = Math.max(1, Math.floor(ntri / 20000)); const groups = g.groups && g.groups.length ? g.groups : null;
  for (let t = 0; t < ntri; t += step) {
    const a = I ? I.getX(t*3) : t*3, b = I ? I.getX(t*3+1) : t*3+1, c = I ? I.getX(t*3+2) : t*3+2;
    const pa = tf(m0, P.getX(a), P.getY(a), P.getZ(a)), pb = tf(m0, P.getX(b), P.getY(b), P.getZ(b)), pc = tf(m0, P.getX(c), P.getY(c), P.getZ(c));
    const u = [pb[0]-pa[0], pb[1]-pa[1], pb[2]-pa[2]], v = [pc[0]-pa[0], pc[1]-pa[1], pc[2]-pa[2]];
    const n = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]; const ar = Math.hypot(...n) / 2; if (!ar) continue; const ny = n[1] / (2*ar);
    let mat = mats[0]; if (groups) { const gi = groups.find(G => t*3 >= G.start && t*3 < G.start + G.count); if (gi) mat = mats[gi.materialIndex] || mat; }
    let col = mat && mat.color ? [mat.color.r, mat.color.g, mat.color.b] : [1, 1, 1];
    const px = U && mat && mat.map ? pix(mat.map) : null;
    if (px) { let uu = (U.getX(a)+U.getX(b)+U.getX(c))/3, vv = (U.getY(a)+U.getY(b)+U.getY(c))/3; uu -= Math.floor(uu); vv -= Math.floor(vv); const X = Math.min(px.w-1, Math.floor(uu*px.w)), Y = Math.min(px.h-1, Math.floor((px.flip ? 1-vv : vv)*px.h)); const q = (Y*px.w+X)*4; col = col.map((cc, i) => cc * s2l(px.d[q+i]/255)); }
    if (C) { const vc = [C.getX(a), C.getY(a), C.getZ(a)]; const br = (vc[0]+vc[1]+vc[2])/3; vcs += br; vcn++; if (!px) col = col.map((cc, i) => cc * vc[i]); }
    const key = hex(...col) + (mat && mat.emissive && (mat.emissive.r+mat.emissive.g+mat.emissive.b) > 0 && (mat.emissiveMap || mat.emissiveIntensity > 0.3) ? '*' : '');
    const H = ny > 0.7 ? hist.up : ny < -0.7 ? hist.down : hist.side; H[key] = (H[key] || 0) + ar;
  }
  const top = H => { const tot = Object.values(H).reduce((a, b) => a + b, 0); return Object.entries(H).sort((a, b) => b[1]-a[1]).filter(x => x[1]/tot > 0.02).slice(0, 7).map(([k, v]) => k + ':' + Math.round(100*v/tot)); };
  const area = H => +Object.values(H).reduce((a, b) => a + b, 0).toFixed(2);
  const chain = []; let p = o; for (let i = 0; i < 6 && p; i++, p = p.parent) chain.push(p.name || p.type);
  out.push({ id: o.uuid, g: g.name || '', mn: mats.map(m=>m&&m.name).join('|'), pos, skin: o.isSkinnedMesh ? 1 : 0, n: chain.join('<'), type: o.isInstancedMesh ? 'I' : o.isPoints ? 'P' : o.isLine ? 'L' : 'M', vis: o.visible, tri: Math.round(ntri), cnt, bb: [...mn, ...mx].map(v => +v.toFixed(2)), one,
    mat: mats.map(m => m && [m.name, m.type, m.color && '#' + m.color.getHexString(), m.map ? (m.map.image ? m.map.image.width + 'x' + m.map.image.height : 'map') : '', m.emissive && '#' + m.emissive.getHexString(), m.emissiveIntensity, m.emissiveMap ? 'eMap' : '', m.vertexColors ? 'vc' : '', m.transparent ? 'tr' + m.opacity : '', m.isShaderMaterial ? 'shader' : ''].filter(x => x !== '' && x != null).join(' ')),
    vc: vcn ? +(vcs/vcn).toFixed(2) : null, up: top(hist.up), side: top(hist.side), down: top(hist.down), aUp: area(hist.up), aSide: area(hist.side) });
});
return out;
})()
