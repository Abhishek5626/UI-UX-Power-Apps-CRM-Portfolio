// Moves the pelvis per-frame translation onto its parent 'root' bone, in place, before meshopt.
// Why: meshopt stores translation with a 12-bit mantissa per key; pelvis keys sit ~0.95 m from the origin, so
// their steps are ~0.5 mm and the planted foot slides. Root keys become the small deltas (fine steps), pelvis constant.
//   node island/chars/rootshift.mjs island/chars/raw/hero.glb
import { NodeIO } from 'file:///C:/Users/Kuki/tools/gltf-transform/node_modules/@gltf-transform/core/dist/index.js';

const file = process.argv[2];
const io = new NodeIO();
const doc = await io.read(file);
const R = doc.getRoot();
const node = n => R.listNodes().find(x => x.getName() === n);
const root = node('root'), pel = node('pelvis');
if (!root || pel?.getParentNode() !== root || root.listChildren().length !== 1) throw new Error('rootshift: need root -> pelvis only');
const P0 = pel.getTranslation();

// v' = q * v (unit quaternion [x,y,z,w])
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const rot = ([x, y, z, w], v) => { const u = [x, y, z], t = cross(u, v).map(e => 2 * e), s = cross(u, t); return v.map((e, k) => e + w * t[k] + s[k]); };
console.assert(rot([0, 0, Math.SQRT1_2, Math.SQRT1_2], [1, 0, 0]).every((e, k) => Math.abs(e - [0, 1, 0][k]) < 1e-6), 'rot');
const same = (a, b) => a.getCount() === b.getCount() && a.getArray().every((t, i) => Math.abs(t - b.getArray()[i]) < 1e-5);

let done = 0;
for (const anim of R.listAnimations()) {
  const ch = (n, p) => anim.listChannels().find(c => c.getTargetNode() === n && c.getTargetPath() === p);
  const pt = ch(pel, 'translation'), rt = ch(root, 'translation'), rr = ch(root, 'rotation'), rs = ch(root, 'scale');
  if (!pt) continue;
  const ps = pt.getSampler(), times = ps.getInput();
  // root keys on other times are fine only when constant (Blender exports a still track as 2 keys)
  const vals = (c, w) => { if (!c) return null; const s = c.getSampler(), a = s.getOutput().getArray();
    if (same(s.getInput(), times) && s.getInterpolation() === 'LINEAR') return a;
    if (a.some((e, i) => Math.abs(e - a[i % w]) > 1e-6)) throw new Error(`rootshift: ${anim.getName()} root keys differ and move`);
    return Float32Array.from({ length: w * times.getCount() }, (_, i) => a[i % w]); };
  if (ps.getInterpolation() !== 'LINEAR') continue;   // STEP = held pose (ride), nothing to slide
  const n = times.getCount(), pv = ps.getOutput().getArray();
  const rT = vals(rt, 3), rQ = vals(rr, 4), rS = vals(rs, 3);
  const outT = new Float32Array(3 * n), outP = new Float32Array(3 * n);
  for (let i = 0; i < n; i++) {
    const d = [0, 1, 2].map(k => (pv[3 * i + k] - P0[k]) * (rS ? rS[3 * i + k] : root.getScale()[k]));
    const q = rQ ? [...rQ.slice(4 * i, 4 * i + 4)] : root.getRotation();
    const w = rot(q, d), t0 = rT ? rT.slice(3 * i, 3 * i + 3) : root.getTranslation();
    for (let k = 0; k < 3; k++) { outT[3 * i + k] = t0[k] + w[k]; outP[3 * i + k] = P0[k]; }
    // self-check: pelvis in root's parent space is unchanged (old t0 + q*S*pv == new outT + q*S*P0)
    const sc = rS ? [...rS.slice(3 * i, 3 * i + 3)] : root.getScale(), o = rot(q, [0, 1, 2].map(k => pv[3 * i + k] * sc[k])), nw = rot(q, P0.map((e, k) => e * sc[k]));
    for (let k = 0; k < 3; k++) if (Math.abs(t0[k] + o[k] - outT[3 * i + k] - nw[k]) > 1e-5) throw new Error(`rootshift self-check ${anim.getName()} ${i}`);
  }
  // fresh accessors: the old ones may be shared with other channels
  const acc = a => doc.createAccessor().setType('VEC3').setArray(a).setBuffer(R.listBuffers()[0]);
  ps.setOutput(acc(outP));
  if (rt) rt.getSampler().setInput(times).setInterpolation('LINEAR').setOutput(acc(outT));
  else anim.addChannel(doc.createAnimationChannel().setTargetNode(root).setTargetPath('translation')
    .setSampler(anim.addSampler(doc.createAnimationSampler().setInput(times).setOutput(acc(outT)).setInterpolation('LINEAR')).listSamplers().at(-1)));
  done++;
}
await io.write(file, doc);
console.log(`ROOTSHIFT ${done} clips in ${file}`);
