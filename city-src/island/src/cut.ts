// See-through circle around the hero (island/SEETHROUGH_TEARDOWN.md): every scenery material (buildings, kit, trees) discards a dithered disc
// around the hero's screen point, only on the camera side of the hero and above his feet (ground never cut). One eased global cutOn: on while
// the hero->camera ray hits any occluder box (colliders taller than 1.5 m, trees, place footprints). No transparency, no sorting.
import * as THREE from 'three';
import { useFrame, useThree } from '@react-three/fiber';
import { G, WORLD } from './store';
import { HS } from './Hero';

// their numbers are in their units (hero ~1.19 u tall on screen): radius 1.05 u, centre +0.75 u, feet 0.06 u. Ours in hero heights.
const HERO_H = 1.75 * HS, R = 1.05 / 1.19 * HERO_H, UP = 0.75 / 1.19 * HERO_H, FEET = 0.06 / 1.19 * HERO_H;
const N = 16;   // places with a footprint, for the hover lift only (our island.json has 9)
const U = {
  uCut: { value: new THREE.Vector3(0, 0, 1) }, uCutPlane: { value: new THREE.Vector4() }, uCutOn: { value: 0 },
  uHov: { value: -1 }, uHovK: { value: 0 },
  uBld: { value: Array.from({ length: N }, () => new THREE.Vector4(1e5, 1e5, 0, 0)) },
};
const BOX: THREE.Box3[] = [];
let built = false;
function box(x: number, y: number, z0: number, hx: number, hy: number, h: number) {   // game coords -> three AABB, padded by half the hole
  BOX.push(new THREE.Box3(new THREE.Vector3(x - hx, z0, -y - hy), new THREE.Vector3(x + hx, z0 + h, -y + hy)).expandByScalar(R * 0.5));
}
function build() {
  built = true;
  Object.values<any>(WORLD.places).slice(0, N).forEach((b, i) => {
    U.uBld.value[i].set(b.x, -b.y, b.w / 2 + 0.6, b.d / 2 + 0.6);
    box(b.x, b.y, b.z ?? WORLD.islands[0].top, b.w / 2, b.d / 2, b.h);
  });
  // colliders [x, y, zCentre, hx, hy, hUp, rotY]: rotated box -> its AABB
  for (const c of WORLD.colliders) if (2 * c[5] > 1.5) {
    const s = Math.abs(Math.sin(c[6] || 0)), k = Math.abs(Math.cos(c[6] || 0));
    box(c[0], c[1], c[2] - c[5], k * c[3] + s * c[4], s * c[3] + k * c[4], 2 * c[5]);
  }
  for (const t of WORLD.trees) box(t[0], t[1], t[2] ?? WORLD.islands[0].top ?? 0, 1.3, 1.3, 5);   // tree [x, y, base z]: ~1.3 m crown half, 5 m tall
}

const VERT_HEAD = 'varying vec3 vCutW;\n';
const VERT_POS = `#include <project_vertex>
#ifdef USE_INSTANCING
vCutW = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz;
#else
vCutW = (modelMatrix * vec4(transformed, 1.0)).xyz;
#endif`;
const FRAG_HEAD = `uniform vec3 uCut; uniform vec4 uCutPlane; uniform float uCutOn; uniform vec4 uBld[${N}]; uniform int uHov; uniform float uHovK; varying vec3 vCutW;
float bayer4(vec2 p) { ivec2 q = ivec2(mod(floor(p), 4.0)); float m[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.); return (m[q.x + q.y * 4] + 0.5) / 16.0; }
`;
const FRAG_MAIN = `void main() {
  if (uCutOn > 0.001 && dot(vCutW.xz, uCutPlane.xy) - uCutPlane.z > 0.0 && vCutW.y - uCutPlane.w > ${FEET.toFixed(3)}) {
    float cutK = uCutOn * uCutOn * (3.0 - 2.0 * uCutOn);
    float rr = length(gl_FragCoord.xy - uCut.xy) / (uCut.z * cutK);
    if (smoothstep(0.8, 1.0, rr) < bayer4(gl_FragCoord.xy - uCut.xy)) discard;
  }
`;
// chain onto whatever patch the material already has (glow at dusk, tree sway)
export function cutout(m: THREE.Material) {
  const prev = m.onBeforeCompile, key = 'cut' + prev.toString();
  m.onBeforeCompile = (s, r) => {
    prev.call(m, s, r);
    Object.assign(s.uniforms, U);
    s.vertexShader = VERT_HEAD + s.vertexShader.replace('#include <project_vertex>', VERT_POS);
    s.fragmentShader = FRAG_HEAD + s.fragmentShader.replace('void main() {', FRAG_MAIN).replace('#include <color_fragment>', `#include <color_fragment>
      if (uHov >= 0 && uHovK > 0.001) { vec4 hb = uBld[uHov]; if (abs(vCutW.x - hb.x) < hb.z && abs(vCutW.z - hb.y) < hb.w) diffuseColor.rgb *= mix(vec3(1.0), vec3(1.10, 1.04, 0.97), uHovK); }`);
  };
  m.customProgramCacheKey = () => key;
}

const V = new THREE.Vector3(), F = new THREE.Vector3(), O = new THREE.Vector3(), RAY = new THREE.Ray(), S = new THREE.Vector2(), B = new THREE.Vector2();
// place footprint under a ground point (island x, y), -1 if none
export function placeAt(x: number, y: number) {
  if (!built) build();
  for (let i = 0; i < N; i++) { const b = U.uBld.value[i]; if (Math.abs(x - b.x) < b.z && Math.abs(-y - b.y) < b.w) return i; }
  return -1;
}
export function Cutout() {
  const cam = useThree(s => s.camera) as THREE.OrthographicCamera, gl = useThree(s => s.gl);
  useFrame((_, dtRaw) => {
    if (!WORLD) return; if (!built) build();
    const dt = Math.min(dtRaw, 0.1), h = G.hero;
    cam.getWorldDirection(F); F.y = 0; F.negate().normalize();   // points from the scene toward the camera
    U.uCutPlane.value.set(F.x, F.z, F.x * h.x + F.z * -h.y, h.z);
    V.set(h.x, h.z + UP, -h.y); O.copy(V); V.project(cam);
    // gl_FragCoord is in drawing-buffer pixels: use the real buffer size, right at any DPR (3, or capped by PerformanceMonitor)
    gl.getSize(S); gl.getDrawingBufferSize(B); const pr = B.y / S.y;
    U.uCut.value.set((V.x + 1) / 2 * B.x, (V.y + 1) / 2 * B.y, R * cam.zoom * pr);
    cam.getWorldDirection(F).negate(); RAY.set(O, F);
    let hit = 0, bi = -1; for (let i = 0; i < BOX.length && !hit; i++) if (RAY.intersectsBox(BOX[i])) { hit = 1; bi = i; }
    U.uCutOn.value += (hit - U.uCutOn.value) * (1 - Math.exp(-8 * dt));
    if (G.hov >= 0) U.uHov.value = G.hov;   // keep the last index while the lift eases out
    U.uHovK.value += ((G.hov >= 0 ? 1 : 0) - U.uHovK.value) * (1 - Math.exp(-12 * dt));
    (W.__rt ||= {}).cut = { on: U.uCutOn.value, hit, box: bi >= 0 ? [BOX[bi].min.toArray(), BOX[bi].max.toArray()].map(a => a.map(v => +v.toFixed(1))) : null, px: U.uCut.value.toArray(), boxes: BOX.length };
  });
  return null;
}
const W = window as any;
