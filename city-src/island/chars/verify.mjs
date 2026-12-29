// Loads every island/assets/chars/*.glb with three's GLTFLoader + MeshoptDecoder (as the page will), plays each clip
// in an AnimationMixer and reports: clip length, how far bones move (a clip that does nothing = FAIL), and for the hero
// walk/run the planted-sole world speed after meshopt + quantization (root moved forward at the report's speed).
//   node city-src/island/chars/verify.mjs      (run from portfolio-studio so 'three' resolves)
import fs from 'node:fs';
import path from 'node:path';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const DIR = path.resolve(process.env.CHARS_DIR || 'city-src/island/assets/chars');
const SPEED = { hero: { walk: 1.4, run: 2.8 }, dog: { walk: 0.945 } };   // built-for speeds (chars2.py)
const FEET = { hero: /^foot_/, dog: /^paw_/ };
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
await MeshoptDecoder.ready;
let fail = 0;
const out = {};
for (const f of fs.readdirSync(DIR).filter((f) => f.endsWith('.glb'))) {
  const name = f.replace('.glb', '');
  const buf = fs.readFileSync(path.join(DIR, f));
  const g = await new Promise((ok, no) => loader.parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length), '', ok, no));
  const meshes = []; g.scene.traverse((o) => o.isSkinnedMesh && meshes.push(o));
  const m = meshes[0];
  const info = { kb: Math.round(buf.length / 1024), meshes: meshes.length, color0: !!m?.geometry.attributes.color, mats: [...new Set(meshes.map((x) => x.material.name))], clips: {} };
  const mixer = new THREE.AnimationMixer(g.scene);
  const bones = m.skeleton.bones;
  for (const clip of g.animations) {
    mixer.stopAllAction();
    const a = mixer.clipAction(clip); a.reset().play();
    const N = 40, dt = clip.duration / N, P = bones.map(() => []);
    for (let i = 0; i <= N; i++) {
      mixer.setTime(i * dt); g.scene.updateMatrixWorld(true);
      bones.forEach((b, k) => P[k].push(new THREE.Vector3().setFromMatrixPosition(b.matrixWorld)));
    }
    const move = Math.max(...P.map((p) => Math.max(...p.map((v) => v.distanceTo(p[0])))));
    // rotation-only bones (wheels) do not move their origin: also measure a point 10 cm along each bone
    let spin = 0;
    for (let i = 0; i <= N; i += 10) { mixer.setTime(i * dt); g.scene.updateMatrixWorld(true); }
    const q0 = bones.map((b) => { mixer.setTime(0); g.scene.updateMatrixWorld(true); return b.getWorldQuaternion(new THREE.Quaternion()); });
    mixer.setTime(clip.duration * 0.37); g.scene.updateMatrixWorld(true);
    bones.forEach((b, k) => { spin = Math.max(spin, b.getWorldQuaternion(new THREE.Quaternion()).angleTo(q0[k])); });
    const r = { s: +clip.duration.toFixed(3), tracks: clip.tracks.length, maxBoneMove_m: +move.toFixed(3), maxTurn_deg: +(spin * 57.3).toFixed(1) };
    if (move < 0.002 && spin < 0.01) { r.FAIL = 'no motion'; fail++; }
    const v = SPEED[name]?.[clip.name];
    if (v) {   // planted sole speed: sample densely; the sole = foot bone origin (ankle) dropped to the ground plane under it
      const feet = bones.filter((b) => FEET[name].test(b.name)); const M = 120, h = clip.duration / M; let worst = 0, planted = 0;
      for (const ft of feet) {
        const S = [];
        for (let i = 0; i <= M; i++) { mixer.setTime(i * h); g.scene.updateMatrixWorld(true); S.push(new THREE.Vector3().setFromMatrixPosition(ft.matrixWorld)); }
        const z0 = Math.min(...S.map((p) => p.y));
        for (let i = 1; i < M; i++) {
          if (S[i - 1].y < z0 + 0.004 && S[i].y < z0 + 0.004 && S[i + 1].y < z0 + 0.004) {
            const vz = (S[i + 1].z - S[i - 1].z) / (2 * h) + v, vx = (S[i + 1].x - S[i - 1].x) / (2 * h);   // root moves +Z at v
            worst = Math.max(worst, Math.hypot(vx, vz)); planted++;
          }
        }
      }
      r.planted_samples = planted; r.planted_max_mps = +worst.toFixed(4);
      if (worst >= 0.02 || planted < 10) { r.FAIL = 'foot slides'; fail++; }
    }
    info.clips[clip.name] = r;
  }
  if (!info.color0 || meshes.length !== 1) { info.FAIL = 'need 1 skinned mesh with COLOR_0'; fail++; }
  out[name] = info;
  console.log(name, JSON.stringify(info));
}
fs.writeFileSync(path.join(DIR, '..', '..', 'chars', 'raw', 'verify.json'), JSON.stringify(out, null, 1));
console.log(fail ? `VERIFY FAIL ${fail}` : 'VERIFY OK');
process.exit(fail ? 1 : 0);
