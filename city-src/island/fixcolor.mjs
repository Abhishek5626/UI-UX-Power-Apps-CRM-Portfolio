// Blender 5.3 writes an all-white COLOR_0 and our baked albedo x AO as COLOR_1; keep only the baked one, as COLOR_0.
//   node island/fixcolor.mjs <in.glb> <out.glb>
import { NodeIO } from 'file:///C:/Users/Kuki/tools/gltf-transform/node_modules/@gltf-transform/core/dist/index.js';
const [inp, out] = process.argv.slice(2), io = new NodeIO(), doc = await io.read(inp);
let n = 0;
for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) {
  const c1 = p.getAttribute('COLOR_1'); if (!c1) continue;
  const c0 = p.getAttribute('COLOR_0'); p.setAttribute('COLOR_0', c1).setAttribute('COLOR_1', null); if (c0 && !c0.listParents().some(x => x !== doc.getRoot())) c0.dispose(); n++;
}
await io.write(out, doc); console.log('fixcolor', inp, n, 'primitives');
