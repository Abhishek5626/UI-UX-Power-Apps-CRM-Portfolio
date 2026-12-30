// per-triangle samples for meshes whose name matches window.__TRI_RE: [cx,cy,cz,nx,ny,nz,area,hex,vcBright]
(() => {
const S = window.__hisScene || (window.__rt && window.__rt.scene); if (!S) return 'noscene';
S.updateMatrixWorld(true);
const RE = new RegExp(window.__TRI_RE || 'island-seoul$|seoul-hall$|static_studio');
const s2l = c => c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4), l2s = c => c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055;
const hex = (r, g, b) => '#' + [r, g, b].map(v => Math.max(0, Math.min(255, Math.round(l2s(v) * 255 / 4) * 4)).toString(16).padStart(2, '0')).join('');
const texCache = new Map();
const pix = t => { if (!t || !t.image) return null; if (texCache.has(t)) return texCache.get(t); let r = null; try { const im = t.image, w = im.width, h = im.height; const c = new OffscreenCanvas(w, h), x = c.getContext('2d'); x.drawImage(im, 0, 0); r = { w, h, d: x.getImageData(0, 0, w, h).data, flip: t.flipY }; } catch (e) {} texCache.set(t, r); return r; };
const out = {};
S.traverse(o => {
  if (!o.isMesh || o.isInstancedMesh || !RE.test(o.name || '')) return; const g = o.geometry; const mat = Array.isArray(o.material) ? o.material[0] : o.material;
  if (mat && mat.type === 'MeshBasicMaterial' && !mat.vertexColors && !mat.map) return; // skip white proxy twins
  const P = g.attributes.position, U = g.attributes.uv, C = g.attributes.color, I = g.index; const e = o.matrixWorld.elements;
  const tf = (x, y, z) => [e[0]*x+e[4]*y+e[8]*z+e[12], e[1]*x+e[5]*y+e[9]*z+e[13], e[2]*x+e[6]*y+e[10]*z+e[14]];
  const ntri = (I ? I.count : P.count) / 3; const px = U && mat.map ? pix(mat.map) : null; const rows = [];
  for (let t = 0; t < ntri; t++) {
    const a = I ? I.getX(t*3) : t*3, b = I ? I.getX(t*3+1) : t*3+1, c = I ? I.getX(t*3+2) : t*3+2;
    const pa = tf(P.getX(a), P.getY(a), P.getZ(a)), pb = tf(P.getX(b), P.getY(b), P.getZ(b)), pc = tf(P.getX(c), P.getY(c), P.getZ(c));
    const u = [pb[0]-pa[0], pb[1]-pa[1], pb[2]-pa[2]], v = [pc[0]-pa[0], pc[1]-pa[1], pc[2]-pa[2]];
    const n = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]; const ar = Math.hypot(...n) / 2; if (!ar) continue;
    let col = mat.color ? [mat.color.r, mat.color.g, mat.color.b] : [1, 1, 1]; let vb = 1;
    if (px) { let uu = (U.getX(a)+U.getX(b)+U.getX(c))/3, vv = (U.getY(a)+U.getY(b)+U.getY(c))/3; uu -= Math.floor(uu); vv -= Math.floor(vv); const X = Math.min(px.w-1, Math.floor(uu*px.w)), Y = Math.min(px.h-1, Math.floor((px.flip ? 1-vv : vv)*px.h)); const q = (Y*px.w+X)*4; col = col.map((cc, i) => cc * s2l(px.d[q+i]/255)); }
    if (C) { const vc = [0,1,2].map(i => (C.getComponent(a,i)+C.getComponent(b,i)+C.getComponent(c,i))/3); vb = (vc[0]+vc[1]+vc[2])/3; if (!px) col = col.map((cc, i) => cc * vc[i]); }
    const r3 = x => Math.round(x * 1000) / 1000;
    const cx=(pa[0]+pb[0]+pc[0])/3,cy=(pa[1]+pb[1]+pc[1])/3,cz=(pa[2]+pb[2]+pc[2])/3; const B=window.__BOX; if(B&&(cx<B[0]||cx>B[1]||cy<B[2]||cy>B[3]||cz<B[4]||cz>B[5])) continue; rows.push([...pa,...pb,...pc].map(r3).concat([hex(...col),+vb.toFixed(2)])); if(0)rows.push([r3(cx), r3((pa[1]+pb[1]+pc[1])/3), r3((pa[2]+pb[2]+pc[2])/3), r3(n[0]/2/ar), r3(n[1]/2/ar), r3(n[2]/2/ar), +ar.toFixed(5), hex(...col), +vb.toFixed(2)]);
  }
  out[(o.name || 'x') + '_' + o.id] = rows;
});
return out;
})()
