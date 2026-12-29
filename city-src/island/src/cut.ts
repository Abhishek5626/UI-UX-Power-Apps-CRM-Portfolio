// See-through circle around the hero (island/SEETHROUGH_TEARDOWN.md): building materials discard a dithered disc around the hero's
// screen point, only on the camera side of the hero and above his feet, eased in per building. No transparency, no sorting.
import * as THREE from 'three';
import { useFrame, useThree } from '@react-three/fiber';
import { G, WORLD } from './store';
import { HS } from './Hero';

// their numbers are in their units (hero ~1.19 u tall on screen): radius 1.05 u, centre +0.75 u, feet 0.06 u. Ours in hero heights.
const HERO_H = 1.75 * HS, R = 1.05 / 1.19 * HERO_H, UP = 0.75 / 1.19 * HERO_H, FEET = 0.06 / 1.19 * HERO_H;
const N = 16;   // places with a footprint (our island.json has 11)
const U = {
  uCut: { value: new THREE.Vector3(0, 0, 1) }, uCutPlane: { value: new THREE.Vector4() },
  uHov: { value: -1 }, uHovK: { value: 0 },
  uBld: { value: Array.from({ length: N }, () => new THREE.Vector4(1e5, 1e5, 0, 0)) }, uBldOn: { value: new Float32Array(N) },
};
const BOX: THREE.Box3[] = [];
let built = false;
function build() {   // three-space footprints (x, -y), half sizes padded so the hole covers eaves and props on the facade
  built = true;
  Object.values<any>(WORLD.places).slice(0, N).forEach((b, i) => {
    U.uBld.value[i].set(b.x, -b.y, b.w / 2 + 0.6, b.d / 2 + 0.6);
    const z0 = b.z ?? WORLD.islands[0].top;
    BOX.push(new THREE.Box3(new THREE.Vector3(b.x - b.w / 2, z0, -b.y - b.d / 2), new THREE.Vector3(b.x + b.w / 2, z0 + b.h, -b.y + b.d / 2)).expandByScalar(R * 0.5));
  });
}

const VERT_HEAD = 'varying vec3 vCutW;\n';
const FRAG_HEAD = `uniform vec3 uCut; uniform vec4 uCutPlane; uniform vec4 uBld[${N}]; uniform float uBldOn[${N}]; uniform int uHov; uniform float uHovK; varying vec3 vCutW;
float bayer4(vec2 p) { ivec2 q = ivec2(mod(floor(p), 4.0)); float m[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.); return (m[q.x + q.y * 4] + 0.5) / 16.0; }
`;
const FRAG_MAIN = `void main() {
  if (dot(vCutW.xz, uCutPlane.xy) - uCutPlane.z > 0.0 && vCutW.y - uCutPlane.w > ${FEET.toFixed(3)}) {
    float cutK = 0.0;
    for (int i = 0; i < ${N}; i++) { vec4 b = uBld[i]; if (abs(vCutW.x - b.x) < b.z && abs(vCutW.z - b.y) < b.w) cutK = max(cutK, uBldOn[i]); }
    if (cutK > 0.001) {
      cutK = cutK * cutK * (3.0 - 2.0 * cutK);
      float rr = length(gl_FragCoord.xy - uCut.xy) / (uCut.z * cutK);
      if (smoothstep(0.8, 1.0, rr) < bayer4(gl_FragCoord.xy - uCut.xy)) discard;
    }
  }
`;
// chain onto whatever patch the material already has (glow at dusk)
export function cutout(m: THREE.Material) {
  const prev = m.onBeforeCompile, key = 'cut' + (m.onBeforeCompile.toString().length);
  m.onBeforeCompile = (s, r) => {
    prev.call(m, s, r);
    Object.assign(s.uniforms, U);
    s.vertexShader = VERT_HEAD + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvCutW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    s.fragmentShader = FRAG_HEAD + s.fragmentShader.replace('void main() {', FRAG_MAIN).replace('#include <color_fragment>', `#include <color_fragment>
      if (uHov >= 0 && uHovK > 0.001) { vec4 hb = uBld[uHov]; if (abs(vCutW.x - hb.x) < hb.z && abs(vCutW.z - hb.y) < hb.w) diffuseColor.rgb *= mix(vec3(1.0), vec3(1.10, 1.04, 0.97), uHovK); }`);
  };
  m.customProgramCacheKey = () => key;
}

const V = new THREE.Vector3(), F = new THREE.Vector3(), O = new THREE.Vector3(), RAY = new THREE.Ray(), S = new THREE.Vector2();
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
    gl.getSize(S); const pr = gl.getPixelRatio();
    U.uCut.value.set(Math.round((V.x + 1) / 2 * S.x * pr), Math.round((V.y + 1) / 2 * S.y * pr), R * cam.zoom * pr);
    // per building: does the line from the hero toward the camera pass through its (padded) box? ease the hole open / shut
    cam.getWorldDirection(F).negate(); RAY.set(O, F);
    const on = U.uBldOn.value, k = 1 - Math.exp(-8 * dt);
    for (let i = 0; i < BOX.length; i++) on[i] += ((RAY.intersectsBox(BOX[i]) ? 1 : 0) - on[i]) * k;
    if (G.hov >= 0) U.uHov.value = G.hov;   // keep the last index while the lift eases out
    U.uHovK.value += ((G.hov >= 0 ? 1 : 0) - U.uHovK.value) * (1 - Math.exp(-12 * dt));
    (W.__rt ||= {}).cut = on;
  });
  return null;
}
const W = window as any;
