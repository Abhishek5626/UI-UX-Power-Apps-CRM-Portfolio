// Option B: the real-time 3D city. Assets from rt_export.py (rt/assets/*.glb, metres, Y-up); HUD markup, styles, config,
// store/progress and sounds are option A's (../web/). City metres: x east, y north, z up -> three: (x, z, -y).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';

const C = window.CITY_CONFIG, K = window.CityCore, A = window.CityAudio;
const $ = id => document.getElementById(id);
const RM = matchMedia('(prefers-reduced-motion: reduce)');
const COARSE = matchMedia('(hover: none) and (pointer: coarse)');
const PHONE = COARSE.matches || innerWidth < 700;
if (/[?&]flowtest/.test(location.search)) localStorage.removeItem('city.rt.v1');
const store = K.makeStore('city.rt.v1', localStorage);   // own key: option A progress stays separate
const st = store.load();
const save = () => store.save(st);
const vib = p => { if (navigator.vibrate) try { navigator.vibrate(p); } catch (e) { /* needs a gesture */ } };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const PLACES = K.built();
const T = (x, y, z = 0) => new THREE.Vector3(x, z, -y);
const PAVE = 0.145;   // paving top (m), rt_export PAVE_Z
const t0 = performance.now();

// ---------------------------------------------------------------- icons (small line SVGs, option A set)
const P = {
  stamp: '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12.2l2.3 2.3 4.7-4.9"/>', check: '<path d="M6 12.5l4 4 8-9"/>',
  soundOn: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M15.5 9a4 4 0 010 6M18 6.5a7.5 7.5 0 010 11"/>',
  soundOff: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M16 9.5l5 5M21 9.5l-5 5"/>',
  expand: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
  target: '<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>', left: '<path d="M14.5 6l-6 6 6 6"/>', right: '<path d="M9.5 6l6 6-6 6"/>',
  arrow: '<path d="M7 17L17 7M9 7h8v8"/>',
  scooter: '<circle cx="6" cy="17" r="2.5"/><circle cx="18" cy="17" r="2.5"/><path d="M8.5 17h7M15 6h2.5l.5 8.5M18 14.5L15.5 17M6 14.5h5.5l1.5-3"/>',
  walk: '<circle cx="13" cy="4.5" r="1.8"/><path d="M10 21l2.5-6 2.5 2.5V21M12.5 15l.5-6.5-3.5 2-1.5 3M13 8.5l2.5 3 2.5.5"/>',
};
const icon = k => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${P[k]}</svg>`;
document.querySelectorAll('[data-icon]').forEach(el => { el.innerHTML = icon(el.dataset.icon); });

// ---------------------------------------------------------------- renderer, scene, light = city.py's Cycles rig in the same units
// Checked in Blender 5.3 (rt/cal notes in REALTIME_PLAN r3): a Blender sun of strength S lights white diffuse to S/pi, as a three
// DirectionalLight of intensity S does; a Blender world of radiance L gives white diffuse L, i.e. three hemisphere irradiance pi*L.
// AgX "Very High Contrast" = three's AgX + log-space contrast 1.6 about 0.7, +0.36 EV, saturation 0.9 (fit to Blender: 3.6/255 mean error).
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(
  'color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );',
  `color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = ( color + 0.3561 / ( AgxMaxEv - AgxMinEv ) - 0.7 ) * 1.6 + 0.7;
	color = mix( vec3( dot( color, vec3( 0.2126, 0.7152, 0.0722 ) ) ), color, 0.9 );`);
const canvas = $('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: !PHONE || devicePixelRatio < 2, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, PHONE ? 1.5 : 2));
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 2 ** -0.12;   // city.py exposure -0.12
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = { pcf: THREE.PCFShadowMap, soft: THREE.PCFSoftShadowMap, vsm: THREE.VSMShadowMap }[(location.search.match(/[?&]sh=(\w+)/) || [])[1]] ?? THREE.PCFShadowMap;   // r4: soft shadows like Cycles' 18 deg sun disc (penumbra ~0.3 x caster height); PCF read as hard black blobs
const scene = new THREE.Scene();
scene.background = new THREE.Color('#e9ddd0');
scene.fog = new THREE.Fog('#e9ddd0', 260, 520);
const camera = new THREE.PerspectiveCamera(28, innerWidth / innerHeight, 1, 900);
const SUN_DIR = new THREE.Vector3(-9.03, 9.65, 8.42).normalize();   // Blender (-9.03, -8.42, 9.65) -> Y-up
const SUN_E = 7.3, SUN_C = new THREE.Color(1.343, 0.938, 0.606);   // city.py SUN 7.3 at 4300 K (Blender's linear colour for 4300 K)
const sun = new THREE.DirectionalLight(SUN_C, SUN_E);
sun.castShadow = true;
const SH = PHONE ? 1024 : 2048, SR = 60;   // shadow box follows the view: 120 m square
sun.shadow.mapSize.set(SH, SH);
Object.assign(sun.shadow.camera, { left: -SR, right: SR, top: SR, bottom: -SR, near: 1, far: 400 });
sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.03;
sun.shadow.radius = PHONE ? 5 : 10; sun.shadow.blurSamples = PHONE ? 8 : 16;   // ~1.2 m blur at 5.9 cm (desktop) / 11.7 cm (phone) texels
scene.add(sun, sun.target);
const FILL_C = new THREE.Color(1, 0.89, 0.75), FILL_E = 1.3 * 1.045;   // city.py FILL sun, 60 deg wide: no shadow
const fill = new THREE.DirectionalLight(FILL_C, FILL_E);
fill.position.set(1.5, 7.1, 1.5); scene.add(fill);   // Blender (1.5, -1.5, 7.5) aimed at (0, 0, 0.4)
// sky: world #D8DADF x 0.13 (linear 0.0893, 0.0911, 0.0959) as irradiance pi*L. Ground: one bounce off the lit ground,
// GROUND_RHO = area-weighted mean linear albedo of the up-facing ground (measured in the page), E = sun (80% lit) + fill + sky.
const SKY = new THREE.Color(0.0893, 0.0911, 0.0959).multiplyScalar(Math.PI), GROUND_RHO = new THREE.Color(0.50, 0.42, 0.34);
const eGround = SUN_C.clone().multiplyScalar(SUN_E * Math.sin(THREE.MathUtils.degToRad(38)) * 0.8).add(FILL_C.clone().multiplyScalar(FILL_E * 0.958)).add(SKY);
const hemi = new THREE.HemisphereLight(SKY, eGround.multiply(GROUND_RHO), 1);
scene.add(hemi);

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.dampingFactor = 0.08;
controls.enablePan = false;
controls.minDistance = 14; controls.maxDistance = 260;
controls.minPolarAngle = THREE.MathUtils.degToRad(28); controls.maxPolarAngle = THREE.MathUtils.degToRad(70);
const EL = THREE.MathUtils.degToRad(35), AZ = THREE.MathUtils.degToRad(-45);   // overview camera: from the south-east, el 35
function setView(target, distance) {
  controls.target.copy(target);
  const off = new THREE.Vector3(Math.cos(EL) * Math.sin(-AZ), Math.sin(EL), Math.cos(EL) * Math.cos(AZ)).multiplyScalar(distance);
  camera.position.copy(target).add(off);
}

// ---------------------------------------------------------------- materials by look (rt_export joins meshes per look)
const uTime = { value: 0 };
function sway(m, amp) {   // tree canopies: slow sway by world position (no loop pulse; wind is always moving)
  m.onBeforeCompile = s => {
    s.uniforms.uTime = uTime;
    s.vertexShader = 'uniform float uTime;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      float ph = position.x * 0.35 + position.z * 0.27;
      float h = max(position.y - 1.5, 0.0);
      transformed.x += sin(uTime * 1.1 + ph) * ${amp.toFixed(3)} * h;
      transformed.z += cos(uTime * 0.9 + ph * 1.3) * ${(amp * 0.7).toFixed(3)} * h;`);
  };
  return m;
}
const NOISE = `
  float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
`;
const WORLD_V = s => { s.vertexShader = 'varying vec3 vW;\nvarying vec3 vWN;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vW = (modelMatrix * vec4(position, 1.0)).xyz; vWN = normalize(mat3(modelMatrix) * objectNormal);`); };
// sea = street_mats._sea (Cycles, water r4) ported: depth bands by metres offshore (SEA_BANDS over 90 m, +-8 m sandbar jitter),
// tone patches, glassy Fresnel (IOR 1.33, flat sky env = the Cycles world), 3 wave-normal scales (swell 4x stretched along the
// shore, 2.5 m chop, 0.5 m ripples, bump 0.7 x 0.25 m), broken shore foam + swash line, boat wakes, crest lightening + sparse sparkle.
// Blender noise -> value noise with analytic gradient, contrast 0.75 (Blender's Fac sits mostly in 0.3-0.7).
// Planar reflection (three Water/Water2) skipped: the stills reflect a flat sky, and a 2nd scene pass would double the phone's draws.
const SEA_GLSL = `
  vec3 vnd(vec2 p) { vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f), du = 6.0 * f * (1.0 - f);
    float a = h21(i), b = h21(i + vec2(1, 0)), c = h21(i + vec2(0, 1)), d = h21(i + vec2(1, 1));
    return vec3(a + (b - a) * u.x + (c - a) * u.y + (a - b - c + d) * u.x * u.y,
      du * (vec2(b - a, c - a) + (a - b - c + d) * u.yx)); }
  float bn(vec2 p) { return 0.5 + (vn(p) * 0.67 + vn(p * 2.03 + 7.1) * 0.33 - 0.5) * 0.75; }
  float mr(float x, float f0, float f1, float t0, float t1) { return mix(t0, t1, smoothstep(f0, f1, x)); }
  const float SHORE = 75.5;
  const vec3 BOATS[3] = vec3[3](vec3(-52.0, 92.0, 15.0), vec3(-14.0, 108.0, -160.0), vec3(22.0, 95.0, 200.0));
`;
const SEA_K = { value: new THREE.Vector2(1, 1) };   // x normal strength, y sub-pixel roughness (tuned against the stills' glint share)
function sea(m) {
  m.onBeforeCompile = s => {
    s.uniforms.uTime = uTime; s.uniforms.uSeaK = SEA_K; WORLD_V(s);
    s.fragmentShader = 'uniform float uTime;\nuniform vec2 uSeaK;\nvarying vec3 vW;\nvarying vec3 vWN;\n' + NOISE + SEA_GLSL + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
      vec2 sp = vec2(vW.x, -vW.z);   // city metres (x east, y north)
      float dOff = sp.y - SHORE;
      float dj = dOff + (bn(sp * 0.025) - 0.5) * 16.0;
      float r = clamp(dj / 90.0, 0.0, 1.0);
      vec3 seaC = mix(vec3(0.13, 0.50, 0.40), vec3(0.05, 0.38, 0.40), smoothstep(0.0, 0.10, r));
      seaC = mix(seaC, vec3(0.012, 0.12, 0.25), smoothstep(0.10, 0.32, r));
      seaC = mix(seaC, vec3(0.012, 0.055, 0.17), smoothstep(0.32, 0.85, r));
      seaC *= bn(sp * 0.04) * 0.34 + 0.82;
      float nz = bn(sp * 1.6 + vec2(0.0, uTime * 0.05));
      float jit = dOff + nz * 0.6;
      float f1 = mr(jit, 0.7, 1.4, 1.0, 0.0) * mr(bn(sp * 0.35), 0.32, 0.55, 0.35, 1.0);
      float f2 = mr(abs(jit - 2.6), 0.06, 0.22, 0.3, 0.0) * mr(nz, 0.35, 0.7, 0.0, 1.0);   // faint swash: Blender's narrower noise gates it rarer than this value noise
      float foam = max(f1, f2);
      for (int i = 0; i < 3; i++) {   // wakes: V arms |v| = 0.32 u + 0.5 and a churn strip, 2-16 m behind the bow centre
        vec3 bt = BOATS[i]; float c = cos(radians(bt.z)), sn = sin(radians(bt.z));
        vec2 rr = sp - bt.xy; float u = -(rr.x * c + rr.y * sn), v = abs(-rr.x * sn + rr.y * c);
        if (u < 1.5 || u > 17.0 || v > 6.0) continue;
        float fade = mr(u, 2.0, 3.0, 0.0, 1.0) * mr(u, 4.0, 16.0, 1.0, 0.0);
        float arm = mr(abs(v - (u * 0.32 + 0.5)), 0.08, 0.35, 0.75, 0.0), mid = mr(v, 0.3, 0.75, 0.6, 0.0);
        foam = max(foam, max(arm, mid) * fade * mr(nz, 0.35, 0.6, 0.3, 1.0));
      }
      vec2 swP = sp * vec2(0.25, 1.0) * 0.25 + vec2(0.0, uTime * 0.03);
      float sw = bn(swP);
      float glintP = mr(dOff, 8.0, 30.0, 0.0, 1.0) * mr(bn(sp * 0.02), 0.5, 0.62, 0.0, 1.0);
      float fwS = fwidth(sp.x) + fwidth(sp.y);
      float crest = mr(sw, 0.66, 0.80, 0.0, 0.07) + mr(bn(sp * 3.0 + uTime * 0.12), 0.74, 0.78, 0.0, 0.4) * glintP * (1.0 - smoothstep(0.08, 0.3, fwS));
      vec3 waterC = mix(mix(seaC, vec3(0.80, 0.84, 0.83), foam), vec3(0.55, 0.80, 0.78), crest);
      diffuseColor.rgb = waterC;`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      // sub-pixel chop/ripples fade out of the normal below; their slope spread goes into roughness instead (Toksvig-style),
      // or the smooth swell alone throws broad sun streaks at the overview (Cycles keeps the ripples and blurs the glint)
      float lostR = (smoothstep(0.25, 0.7, fwS * 2.0) * 0.22 + smoothstep(0.5, 1.2, fwS * 0.4) * 0.1) * uSeaK.y;
      roughnessFactor = max(max(mr(bn(sp * 0.03), 0.4, 0.6, 0.05, 0.14), lostR), foam * 0.75);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if (vWN.y > 0.5) {   // bump: h = 0.6 swell + 0.35 chop + 0.15 ripples; slope = 0.7 x 0.25 m x grad h; scales fade out under ~2 px
        float fw = fwS;
        vec3 a = vnd(swP), a2 = vnd(swP * 2.03 + 7.1); vec2 g = (a.yz * 0.67 + a2.yz * 0.33 * 2.03) * vec2(0.25, 1.0) * 0.25 * 0.6;   // swell detail 2, as Blender's
        vec3 b = vnd(sp * 0.4 + vec2(uTime * 0.06, -uTime * 0.09)); g += b.yz * 0.4 * 0.35 * (1.0 - smoothstep(0.5, 1.2, fw * 0.4));
        vec3 q = vnd(sp * 2.0 + vec2(-uTime * 0.25, uTime * 0.2)); g += q.yz * 2.0 * 0.15 * (1.0 - smoothstep(0.25, 0.7, fw * 2.0));
        g *= 0.7 * 0.25 * 0.75 * uSeaK.x;
        vec3 nw = normalize(vec3(-g.x, 1.0, g.y));   // city (x, y) -> three (x, -z)
        normal = normalize((viewMatrix * vec4(nw, 0.0)).xyz);
      }`);
  };
  return m;
}
// flat sky env = city.py world #D8DADF x 0.13 (linear radiance): the water's Fresnel reflection, as in Cycles
function skyEnv() {
  const pm = new THREE.PMREMGenerator(renderer), sc = new THREE.Scene();
  sc.background = new THREE.Color(0.0893, 0.0911, 0.0959);
  const t = pm.fromScene(sc, 0).texture; pm.dispose(); return t;
}
// paving flags = street_mats.flags ported (the bake flattens the kit's flag tops): ground.FLAG 0.45 x 0.30 m half-bond,
// per-flag tone +-17 %, 0.6-2 cm darker joints (x 0.54), on level surfaces at paving height (baked flag tops sit 0.10-0.12 m) that are not lawn green.
// Joints fade to their mean darkening where a flag gets under ~8 px (no shimmer at the overview).
function pave(m) {
  m.onBeforeCompile = s => {
    WORLD_V(s);
    s.fragmentShader = 'varying vec3 vW;\nvarying vec3 vWN;\n' + NOISE + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      if (vWN.y > 0.9 && vW.y > 0.08 && vW.y < 0.2 && !(diffuseColor.g > diffuseColor.r * 1.08 && diffuseColor.g > diffuseColor.b * 1.08)) {
        vec2 p = vec2(vW.x, -vW.z);
        float v = p.y / 0.30, row = floor(v), u = p.x / 0.45 - mod(row, 2.0) * 0.5;
        vec2 cell = vec2(floor(u), row);
        float dj = min((0.5 - abs(fract(u) - 0.5)) * 0.45, (0.5 - abs(fract(v) - 0.5)) * 0.30);
        float fw = fwidth(p.x) + fwidth(p.y);
        float joint = 1.0 - smoothstep(0.006, 0.02 + fw, dj);
        joint = mix(joint, 0.08, smoothstep(0.02, 0.06, fw));
        float tone = 1.0 + (h21(cell) * 2.0 - 1.0) * 0.17 * (1.0 - smoothstep(0.03, 0.08, fw) * 0.6);
        diffuseColor.rgb *= tone * (1.0 - 0.46 * joint);
      }
      // wet sand (street_mats._sand, water r2): x (0.60, 0.62, 0.70) from SHORE-2.4 m (dry) to SHORE-0.6 m, edge jittered by a 0.6/m noise
      float wetF = 0.0;
      if (vWN.y > 0.85 && vW.y < 0.05 && -vW.z > 70.0 && -vW.z < 76.0) {   // beach: sand tops sit at -0.07..0.01 m, the promenade at 0.09+
        vec2 p = vec2(vW.x, -vW.z);
        wetF = smoothstep(72.1, 74.9, p.y + (vn(p * 0.6) * 0.75 + 0.125) * 1.2);
        // sand lumps + grain (_sand: SAND_LO..SAND_HI ramp over ~5 m soft cells, 12 cm grain); the export colour is the ramp mean
        float sl = vn(p * 0.19) * 0.7 + vn(p * 0.5 + 3.3) * 0.3, sfw = fwidth(p.x) + fwidth(p.y);
        diffuseColor.rgb *= mix(vec3(0.84, 0.78, 0.70), vec3(1.14, 1.2, 1.28), smoothstep(0.2, 0.8, sl)) * (1.0 + (vn(p * 8.5) - 0.5) * 0.12 * (1.0 - smoothstep(0.05, 0.15, sfw)));
        diffuseColor.rgb *= mix(vec3(1.0), vec3(0.60, 0.62, 0.70), wetF);
      }`).replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      roughnessFactor = mix(roughnessFactor, 0.35, wetF);`);
  };
  return m;
}
const MAT = {
  solid: pave(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.86, metalness: 0 })),
  leaf: sway(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, metalness: 0 }), RM.matches ? 0 : 0.012),
  leafCore: sway(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, metalness: 0, color: new THREE.Color(0.45, 0.45, 0.45) }), RM.matches ? 0 : 0.012),   // inner crown shade under the cards
  glow: new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: true }),
  glass: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.08, metalness: 0, transparent: true, opacity: 0.42, depthWrite: false }),
  water: sea(new THREE.MeshPhysicalMaterial({ roughness: 0.1, metalness: 0, ior: 1.33, specularIntensity: 1, envMap: skyEnv(), envMapIntensity: 1 })),
  pin: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0, emissive: new THREE.Color('#3a1810') }),
};

// ---------------------------------------------------------------- leafy crowns: alpha-tested leaf cards over the canopy clumps
// The export's clumps (icospheres over binned leaf vertices) read as cubes; they stay as the shaded core and shadow caster,
// and a few leaf cards per m2 sit on them, facing out (card normal = clump normal, so the crown shades as one round mass).
function leafTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const x = c.getContext('2d'); let s = 11;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 26; i++) {   // overlapping leaves, each with its own grey (shade inside the card)
    const px = 14 + rnd() * 100, py = 14 + rnd() * 100, a = rnd() * Math.PI, l = 13 + rnd() * 11, g = 150 + rnd() * 105 | 0;
    x.save(); x.translate(px, py); x.rotate(a); x.fillStyle = `rgb(${g},${g},${g})`;
    x.beginPath(); x.ellipse(0, 0, l, l * 0.42, 0, 0, Math.PI * 2); x.fill(); x.restore();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
const LEAF_TEX = leafTexture();
const CORE_SHADOW = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });   // drawn only into the shadow map
const cardMat = (() => {
  const m = new THREE.MeshStandardMaterial({ map: LEAF_TEX, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.85, metalness: 0 });
  if (!RM.matches) m.onBeforeCompile = s => {   // same wind as the clumps, by the card's world position
    s.uniforms.uTime = uTime;
    s.vertexShader = 'uniform float uTime;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec3 ip = instanceMatrix[3].xyz; float ph = ip.x * 0.35 + ip.z * 0.27, hh = max(ip.y - 1.5, 0.0);
      transformed.x += sin(uTime * 1.1 + ph) * 0.012 * hh; transformed.z += cos(uTime * 0.9 + ph * 1.3) * 0.0084 * hh;`);
  };
  return m;
})();
const CARD = (() => {   // two crossed quads, 1 m, normals all +z (outward after the instance turn)
  const g = new THREE.BufferGeometry(), P = [], N = [], U = [], I = [];
  [[1, 0], [0.5, 0.866]].forEach(([cx, cz], k) => {
    const b = k * 4; P.push(-0.5 * cx, -0.5, -0.5 * cz * 0.6, 0.5 * cx, -0.5, 0.5 * cz * 0.6, 0.5 * cx, 0.5, 0.5 * cz * 0.6, -0.5 * cx, 0.5, -0.5 * cz * 0.6);
    for (let i = 0; i < 4; i++) N.push(0, 0, 1);
    U.push(0, 0, 1, 0, 1, 1, 0, 1); I.push(b, b + 1, b + 2, b, b + 2, b + 3);
  });
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); return g;
})();
const LEAF_DENS = PHONE ? 1.6 : 4.5, LEAF_CAP = PHONE ? 90000 : 200000;   // cards per m2 of clump surface (22k m2 city-wide); cap leaves room for the instanced trees
let leafCount = 0;
const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _m = new THREE.Matrix4(), _s = new THREE.Vector3(), _z = new THREE.Vector3(0, 0, 1);
function cardsFrom(pts, sc = 1) {   // pts: [{p: Vector3 (world, three), n: Vector3, c: Color}]
  const n = Math.min(pts.length, LEAF_CAP - leafCount); if (n <= 0) return null;
  const im = new THREE.InstancedMesh(CARD, cardMat, n);
  for (let i = 0; i < n; i++) {
    const { p, n: nn, c } = pts[i];
    _q.setFromUnitVectors(_z, nn); _q2.setFromAxisAngle(_z, Math.random() * 6.283); _q.multiply(_q2);
    const k = (0.55 + Math.random() * 0.35) * sc; _s.set(k, k, k);
    _m.compose(p.clone().addScaledVector(nn, 0.06), _q, _s); im.setMatrixAt(i, _m);
    im.setColorAt(i, c.clone().multiplyScalar(0.85 + Math.random() * 0.3));
  }
  leafCount += n; im.castShadow = !PHONE; im.receiveShadow = true; im.computeBoundingSphere();   // desktop: dappled card shadows (alpha-tested), the core stops casting
  return im;
}
function leafCards(mesh) {   // area-weighted points on a clump mesh
  const g = mesh.geometry, pos = g.attributes.position, col = g.attributes.color, idx = g.index;
  const nt = (idx ? idx.count : pos.count) / 3, acc = new Float32Array(nt), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const vi = (t, k) => idx ? idx.getX(t * 3 + k) : t * 3 + k;
  let s = 0;
  for (let t = 0; t < nt; t++) { a.fromBufferAttribute(pos, vi(t, 0)); b.fromBufferAttribute(pos, vi(t, 1)); c.fromBufferAttribute(pos, vi(t, 2)); s += b.sub(a).cross(c.sub(a)).length() / 2; acc[t] = s; }
  const N = Math.round(s * LEAF_DENS), pts = [], mw = mesh.matrixWorld, nm = new THREE.Matrix3().getNormalMatrix(mw);
  for (let i = 0; i < N; i++) {
    const u = Math.random() * s; let lo = 0, hi = nt - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (acc[m] < u) lo = m + 1; else hi = m; }
    const i0 = vi(lo, 0); a.fromBufferAttribute(pos, i0); b.fromBufferAttribute(pos, vi(lo, 1)); c.fromBufferAttribute(pos, vi(lo, 2));
    let r1 = Math.random(), r2 = Math.random(); if (r1 + r2 > 1) { r1 = 1 - r1; r2 = 1 - r2; }
    const p = a.clone().addScaledVector(b.clone().sub(a), r1).addScaledVector(c.clone().sub(a), r2).applyMatrix4(mw);
    const n = b.clone().sub(a).cross(c.clone().sub(a)).applyMatrix3(nm).normalize();
    pts.push({ p, n, c: col ? new THREE.Color().fromBufferAttribute(col, i0) : new THREE.Color(0.2, 0.35, 0.12) });
  }
  return pts;
}

// ---------------------------------------------------------------- load (ground first, then the places nearest the start)
const draco = new DRACOLoader().setDecoderPath('/node_modules/three/examples/jsm/libs/draco/');
const loader = new GLTFLoader().setDRACOLoader(draco);
const ADIR = /[?&]src\b/.test(location.search) ? 'assets/src/' : 'assets/';   // ?src = rt_export.py output before rt_bake.py (A/B)
const KEYS = ['ground', 'my_studio', 'nike', 'starbucks', 'my_work', 'mcdonalds', 'travel', 'say_hello', ...(ADIR === 'assets/' ? ['ground_far'] : [])];
const NEW_PLACES = ['home', 'how_i_work', 'arcade', 'mimis_poha'];   // places r1: loaded when rt_export/rt_bake wrote them (manifest.json)   // ground_far: rt_bake.py tiles past 95 m from the start
const pins = {};       // place id -> { mesh, base }
const pickables = [];  // ground + places, for tap-to-walk
const leafs = [];
const props = [], PROP_FAR = PHONE ? 75 : 130;   // small loose parts (rt_bake.py): hidden past this camera distance
const stats = { bytes: 0, loadMs: 0, loaded: 0, failed: [] };
const placeIds = new Set();
function adopt(key, gltf) {
  placeIds.add(key.replace(/_/g, '-'));
  gltf.scene.traverse(o => {
    if (!o.isMesh) return;
    const look = (o.name.split('|')[1] || o.material.name.replace('rt_', '')).replace(/^pin_.*/, 'pin');
    o.material = MAT[look] || MAT.solid;
    o.castShadow = look === 'solid' || (look === 'leaf' && PHONE) || look === 'pin' || (look === 'prop' && !PHONE);   // desktop: leaf cards cast the crown shadow
    if (look === 'prop') { o.geometry.computeBoundingSphere(); props.push(o); }
    o.receiveShadow = look !== 'glow' && look !== 'pin';
    o.matrixAutoUpdate = false; o.updateMatrix();
    if (look === 'pin') {
      const id = key.replace(/_/g, '-');
      o.matrixAutoUpdate = true; o.userData.place = id;
      pins[id] = { mesh: o, base: o.position.y };
    } else pickables.push(o);
    if (look === 'leaf') leafs.push(o);
  });
  scene.add(gltf.scene);
  gltf.scene.updateMatrixWorld(true);
  if (PHONE && key.startsWith('ground')) mergeCells(key, gltf.scene);
  const cell = {};   // cards bucketed per 80 m cell: one draw per cell, not per clump mesh (49 -> ~15 draws), still frustum-culled
  for (const o of leafs.splice(0)) { for (const q of leafCards(o)) { const k = Math.floor(q.p.x / 80) + ',' + Math.floor(q.p.z / 80); (cell[k] = cell[k] || []).push(q); } o.material = MAT.leafCore; }
  for (const k in cell) { const im = cardsFrom(cell[k]); if (im) scene.add(im); }
}
// phone: the ground's 40 m tiles x looks are ~120 meshes (x2 with the shadow pass); join them per look into 80 m cells (draws / ~3.5)
function mergeCells(key, root) {
  const groups = {};
  root.traverse(o => {
    if (!o.isMesh || o.userData.place) return;
    const look = o.name.split('|')[1] || 'solid'; if (look === 'prop' || look.startsWith('pin')) return;
    o.geometry.computeBoundingSphere(); const c = o.geometry.boundingSphere.center.clone().applyMatrix4(o.matrixWorld);
    const k = look + '|' + Math.floor(c.x / 80) + '_' + Math.floor(c.z / 80); (groups[k] = groups[k] || []).push(o);
  });
  for (const [k, os] of Object.entries(groups)) {
    if (os.length < 2) continue;
    const gs = os.map(o => { const g = o.geometry.clone().applyMatrix4(o.matrixWorld); for (const a of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(a)) g.deleteAttribute(a); return g.index ? g : g.setIndex([...Array(g.attributes.position.count).keys()]); });
    const geo = mergeGeometries(gs, false); if (!geo) continue;   // attribute layouts differ: keep the tiles
    const m = new THREE.Mesh(geo, os[0].material); m.name = `${key}|${k.split('|')[0]}|m${k.split('|')[1]}`;
    m.castShadow = os[0].castShadow; m.receiveShadow = os[0].receiveShadow; m.matrixAutoUpdate = false;
    for (const o of os) { o.parent.remove(o); o.geometry.dispose(); const i = pickables.indexOf(o); if (i >= 0) pickables.splice(i, 1); const j = leafs.indexOf(o); if (j >= 0) leafs[j] = m; }
    root.add(m); pickables.push(m);
  }
  for (let i = leafs.length - 1; i > 0; i--) if (leafs.indexOf(leafs[i]) < i) leafs.splice(i, 1);   // merged leaf tiles appear once
}
async function loadAll() {
  await Promise.all(NEW_PLACES.map(async k => {   // the dev server answers a missing file with the app page (200, text/html): check the type
    try { const r = await fetch(`${ADIR}${k}.glb`, { method: 'HEAD' }); if (r.ok && !/html/.test(r.headers.get('content-type') || '')) KEYS.push(k); } catch (e) { /* not exported yet */ }
  }));
  for (const key of KEYS) {
    const url = `${ADIR}${key}.glb`;
    try {
      const res = await fetch(url);
      if (!res.ok) throw new Error(res.status);
      const buf = await res.arrayBuffer();
      stats.bytes += buf.byteLength;
      adopt(key, await loader.parseAsync(buf, ''));
      stats.loaded++;
      if (key === 'ground') { $('loading').hidden = true; stats.groundMs = Math.round(performance.now() - t0); }
    } catch (e) { stats.failed.push(key); console.warn('city asset', key, e.message); }
  }
  await loadInstances();
  stats.loadMs = Math.round(performance.now() - t0);
  if (!stats.loaded) $('loading').textContent = "The city didn't load. Try a refresh.";
}

// ---------------------------------------------------------------- the city's collection instances (rt_instances.py): people, lamps, benches, pits,
// parked cars/scooters/cycles, signals, stalls, carts, boats, instanced trees. One InstancedMesh per template + look.
const C2T = new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1), T2C = C2T.clone().invert();   // city Z-up -> three Y-up
async function loadInstances() {
  try {
    const [res, js] = await Promise.all([fetch(`assets/instances.glb`), fetch(`assets/instances.json`).then(r => r.ok ? r.json() : null)]);
    if (!res.ok || !js) return;
    const buf = await res.arrayBuffer(); stats.bytes += buf.byteLength;
    const g = await loader.parseAsync(buf, '');
    const M = {};
    for (const [k, t] of Object.entries(js)) M[k] = t.m.map(a => C2T.clone().multiply(new THREE.Matrix4().fromArray(a)).multiply(T2C));
    if (M.TPL_lamp) lampGlow(M.TPL_lamp);
    const meshes = []; g.scene.traverse(o => { if (o.isMesh) meshes.push(o); });
    const singles = {};   // one-off instancers (geometry-node trees, branches): merged per look into plain meshes, not 1-instance draws
    for (const o of meshes) {
      const [, look, key] = o.name.split('|'); const ms = M[key]; if (!ms) continue;
      if (ms.length === 1) { const gg = o.geometry.clone().applyMatrix4(ms[0]); for (const k of Object.keys(gg.attributes)) if (!['position', 'normal', 'color'].includes(k)) gg.deleteAttribute(k); if (!gg.attributes.color) gg.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(gg.attributes.position.count * 3).fill(0.6), 3));
        if (!gg.index) gg.setIndex([...Array(gg.attributes.position.count).keys()]);
        for (const k of ['color', 'normal']) if (gg.attributes[k] && gg.attributes[k].normalized) { const a = gg.attributes[k], f = new Float32Array(a.count * a.itemSize); for (let i = 0; i < a.count; i++) for (let j = 0; j < a.itemSize; j++) f[i * a.itemSize + j] = a.getComponent(i, j); gg.setAttribute(k, new THREE.BufferAttribute(f, a.itemSize)); }
        if (gg.attributes.color.itemSize === 4) { const a = gg.attributes.color, f = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) { f[i * 3] = a.getX(i); f[i * 3 + 1] = a.getY(i); f[i * 3 + 2] = a.getZ(i); } gg.setAttribute('color', new THREE.BufferAttribute(f, 3)); }
        (singles[look] = singles[look] || []).push(gg); continue; }
      const im = new THREE.InstancedMesh(o.geometry, look === 'leaf' ? CORE_SHADOW : (MAT[look] || MAT.solid), ms.length);   // instanced crowns: the clump core only casts the shadow, cards are the look
      ms.forEach((m, i) => im.setMatrixAt(i, m));
      im.name = 'inst:' + key; im.castShadow = !PHONE && look === 'solid'; im.receiveShadow = look !== 'glow';
      im.computeBoundingSphere(); scene.add(im); stats.inst = (stats.inst || 0) + ms.length;
    }
    for (const [look, gs] of Object.entries(singles)) {
      const geo = mergeGeometries(gs, false); if (!geo) continue;
      const m = new THREE.Mesh(geo, look === 'leaf' ? MAT.leafCore : (MAT[look] || MAT.solid));
      m.name = 'inst:singles:' + look; m.castShadow = look === 'solid' || (look === 'leaf' && PHONE); m.receiveShadow = look !== 'glow';
      m.matrixAutoUpdate = false; scene.add(m);
    }
    const keep = Math.min(1, LEAF_DENS / 2.5), pts = [], p = new THREE.Vector3(), n = new THREE.Vector3(), nm = new THREE.Matrix3();   // export: 5 points per m2
    for (const [k, t] of Object.entries(js)) {
      if (!t.leaf.length) continue;
      const cen = t.leaf.reduce((a, q) => a.add(new THREE.Vector3(q[0], q[2], -q[1])), new THREE.Vector3()).divideScalar(t.leaf.length);
      for (const m of M[k]) {
      nm.getNormalMatrix(m);
      for (const q of t.leaf) {
        if (Math.random() > keep) continue;
        p.set(q[0], q[2], -q[1]); n.copy(p).sub(cen).normalize().applyMatrix3(nm).normalize();   // outward from the crown centre: one round mass
        p.applyMatrix4(m);
        for (let r = 0; r < (PHONE ? 2 : 3); r++)   // export points are sparse (<= 420 per crown): jittered cards per point
          pts.push({ p: p.clone().add(new THREE.Vector3(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).multiplyScalar(r * 0.45)), n: n.clone(), c: new THREE.Color(q[6], q[7], q[8]) });
      }
      }
    }
    const im = cardsFrom(pts, 1.35); if (im) scene.add(im);
  } catch (e) { stats.failed.push('instances'); console.warn('city instances', e.message); }
}

// ---------------------------------------------------------------- dusk: one state value (0 day .. 1 dusk) drives sun, sky, fog, glow, lamp pools + halos
// No bloom pass (a phone can't spare the fill): lamps get a warm additive pool on the paving and a soft halo point at the head.
const DAY = { sun: SUN_E, sunC: SUN_C.clone(), fill: FILL_E, sky: hemi.color.clone(), gnd: hemi.groundColor.clone(), bg: new THREE.Color('#e9ddd0'), exp: 2 ** -0.12, dir: SUN_DIR.clone() };
const DUSK_P = { sun: 3.4, sunC: new THREE.Color(1.6, 0.66, 0.34), fill: 0.35, sky: new THREE.Color(0.085, 0.09, 0.16).multiplyScalar(Math.PI), bg: new THREE.Color('#d2aea2'), exp: 2 ** 0.35,
  dir: new THREE.Vector3(-9.03, 3.0, 8.42).normalize() };
const dusk = { v: 0, from: 0, to: 0, t0: 0, ms: 0 }; dusk.v = dusk.to = /[?&]dusk/.test(location.search) ? 1 : 0;
const glowBase = MAT.glow.color.clone();
const lampFx = { pools: null, halos: null };
function glowTex(soft) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(soft ? 0.35 : 0.15, `rgba(255,255,255,${soft ? 0.55 : 0.6})`); g.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function lampGlow(ms) {   // ms: TPL_lamp instance matrices (three space); lamp head at local y 2.47-3.34
  const add = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false };
  const pool = new THREE.InstancedMesh(new THREE.PlaneGeometry(7, 7).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: glowTex(true), color: new THREE.Color(1, 0.48, 0.16), opacity: 0, ...add }), ms.length);
  const pos = new Float32Array(ms.length * 3), p = new THREE.Vector3();
  ms.forEach((m, i) => {
    p.set(0, 0, 0).applyMatrix4(m); pool.setMatrixAt(i, new THREE.Matrix4().makeTranslation(p.x, p.y + PAVE + 0.02, p.z));
    p.set(0, 2.95, 0).applyMatrix4(m); pos.set([p.x, p.y, p.z], i * 3);
  });
  pool.renderOrder = 2; pool.computeBoundingSphere();
  const hg = new THREE.BufferGeometry(); hg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const halos = new THREE.Points(hg, new THREE.PointsMaterial({ map: glowTex(false), color: new THREE.Color(1, 0.75, 0.45), size: 2.6, sizeAttenuation: true, opacity: 0, ...add }));
  halos.renderOrder = 3;
  pool.visible = halos.visible = false; scene.add(pool, halos);
  Object.assign(lampFx, { pools: pool, halos });
  applyDusk(dusk.v);
}
function applyDusk(v) {
  const k = THREE.MathUtils.smoothstep(v, 0, 1);
  sun.intensity = THREE.MathUtils.lerp(DAY.sun, DUSK_P.sun, k); sun.color.copy(DAY.sunC).lerp(DUSK_P.sunC, k);
  SUN_DIR.copy(DAY.dir).lerp(DUSK_P.dir, k).normalize();
  fill.intensity = THREE.MathUtils.lerp(DAY.fill, DUSK_P.fill, k);
  hemi.color.copy(DAY.sky).lerp(DUSK_P.sky, k);
  hemi.groundColor.copy(DAY.gnd).multiplyScalar(THREE.MathUtils.lerp(1, 0.25, k));   // the ground bounce follows the sun down
  scene.background.copy(DAY.bg).lerp(DUSK_P.bg, k); scene.fog.color.copy(scene.background);
  renderer.toneMappingExposure = THREE.MathUtils.lerp(DAY.exp, DUSK_P.exp, k);
  MAT.glow.color.copy(glowBase).multiplyScalar(1 + 2.2 * k);   // windows, signs, lamp heads
  MAT.water.envMapIntensity = 1 - 0.6 * k;   // the flat day sky it reflects is darker at dusk
  const lit = THREE.MathUtils.smoothstep(v, 0.35, 0.9);   // lamps switch on once the light has dropped
  if (lampFx.pools) { lampFx.pools.material.opacity = 0.55 * lit; lampFx.halos.material.opacity = 0.9 * lit; lampFx.pools.visible = lampFx.halos.visible = lit > 0.001; }
}
function setDusk(v, ms = 1600) { Object.assign(dusk, { from: dusk.v, to: clamp(v, 0, 1), t0: performance.now(), ms: RM.matches ? 0 : ms }); if (!dusk.ms) { dusk.v = dusk.to; applyDusk(dusk.v); } }
function duskStep(now) {   // state-tied: moves only while a change is under way
  if (dusk.v === dusk.to) return;
  const k = Math.min(1, (now - dusk.t0) / dusk.ms); dusk.v = dusk.from + (dusk.to - dusk.from) * ease(k); applyDusk(dusk.v);
  if (k >= 1) dusk.v = dusk.to;
}
applyDusk(dusk.v);

// ---------------------------------------------------------------- walkable: city land, the pier, and not inside a building
const FOOT = { 'starbucks': [7.6, 5.2], 'my-studio': [7.0, 5.5], 'nike': [6.1, 5.9], 'my-work': [6.0, 4.4], 'mcdonalds': [7.6, 5.4], 'travel': [6.0, 4.4], 'say-hello': [6.0, 4.6], 'home': [6.0, 5.0], 'how-i-work': [6.5, 5.0], 'arcade': [7.0, 5.0], 'mimis-poha': [4.0, 3.0] };   // layout_plan PLACES footprints
function walkable(x, y) {
  if (x < -165 || x > 115 || y < -95) return false;
  const [a, b, c, d] = C.pier;
  if (x >= a && x <= c && y >= b && y <= d) return true;
  if (y > C.seaY) return false;
  for (const p of C.places) {
    const f = FOOT[p.id]; if (!f || !placeIds.has(p.id)) continue;   // only buildings that are in the page
    if (Math.abs(x - p.xy[0]) < f[0] / 2 + 0.35 && Math.abs(y - p.xy[1]) < f[1] / 2 + 0.35) return false;
  }
  return true;
}

// ---------------------------------------------------------------- hero, scooter, dog: rigged glTF from rt/rig_export.py
// Clips: hero walk/idle/ride, dog walk/idle/wag. Walk clips are in place: timeScale = ground speed / the rig's no-slide speed
// (rig_report.json walk.v_mps = stride / cycle), so planted feet stay planted. Natural walking pace 1.4 m/s (timeScale 1.22, ~114 steps/min);
// long tap-to-walk trips (> C.rideAfter) go by scooter instead of a faster walk.
const RIG_V = { hero: 1.1494, dog: 1.199 }, WALK_V = 1.4, DOG_MAX = 3.0;
const hero = { x: C.heroStart[0], y: C.heroStart[1], target: null, riding: false, forceRide: false, moving: false, phase: 0, yaw: 0, v: 0 };
const heroG = new THREE.Group(), scootG = new THREE.Group(), dog = new THREE.Group();
scootG.visible = false; heroG.add(scootG); heroG.userData = { scoot: scootG };
scene.add(heroG, dog);
const rig = {};   // name -> { mixer, act: { clip: action }, cur }
const rigSrc = {};   // name -> loaded glTF (street-life clones)
function play(r, name, scale = 1, fade = 0.22) {
  if (!r || !r.act[name]) return;
  r.act[name].timeScale = scale;
  if (r.cur === name) return;
  r.act[name].reset().fadeIn(fade).play();
  if (r.cur) r.act[r.cur].fadeOut(fade);
  r.cur = name;
}
// Rigs have no baked AO; the warm ground bounce (hemisphere) would light their undersides flat. Cycles' occlusion under the
// dog's chest and belly reads as a crease where the belly tucks up: darken down-facing vertices above the paws to match.
function underShade(geo, k, minY) {
  const n = geo.attributes.normal, p = geo.attributes.position, c = geo.attributes.color; if (!c || !n) return;
  for (let i = 0; i < c.count; i++) {
    if (p.getY(i) < minY) continue;
    const f = 1 - (1 - k) * THREE.MathUtils.smoothstep(-n.getY(i), 0.15, 0.75);
    c.setXYZ(i, c.getX(i) * f, c.getY(i) * f, c.getZ(i) * f);
  }
  c.needsUpdate = true;
}
async function loadRig(name, group) {
  const g = await loader.loadAsync(`assets/${name}.glb`);
  g.scene.traverse(o => {
    if (!o.isMesh) return;
    o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false;
    if (name === 'dog') underShade(o.geometry, 0.62, 0.12);
  });
  rigSrc[name] = { scene: g.scene.clone ? skClone(g.scene) : g.scene, animations: g.animations };   // pristine copy before the hero's own tweaks
  group.add(g.scene);
  if (g.animations.length) {
    const m = new THREE.AnimationMixer(g.scene);
    rig[name] = { mixer: m, act: Object.fromEntries(g.animations.map(c => [c.name, m.clipAction(c)])), cur: null };
    play(rig[name], 'idle', RM.matches ? 0 : 1, 0);
  }
}
const rigsReady = Promise.all([loadRig('hero', heroG), loadRig('scooter', scootG), loadRig('dog', dog)]).catch(e => console.warn('city rig', e.message));

// ---------------------------------------------------------------- toast, sound
let toastT = 0;
function toast(msg, ms = 2600) { const t = $('toast'); t.textContent = msg; t.classList.add('is-on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('is-on'), ms); }
const soundBtn = $('soundBtn');
function setSound(on, user) {
  A.setOn(on); soundBtn.setAttribute('aria-pressed', String(on));
  soundBtn.setAttribute('aria-label', on ? 'Mute sound' : 'Turn sound on'); soundBtn.innerHTML = icon(on ? 'soundOn' : 'soundOff');
  if (user) { st.sound = on; save(); }
}
let unlocked = false;
function unlockSound() { if (unlocked) return; unlocked = true; A.unlock(); if (st.sound === true) setSound(true); }   // sound stays off until the visitor turns it on
soundBtn.addEventListener('click', () => { unlocked = true; setSound(!A.on, true); vib(10); A.play('tap'); });
addEventListener('pointerdown', unlockSound, { once: true, capture: true });
addEventListener('keydown', unlockSound, { once: true, capture: true });

// ---------------------------------------------------------------- pin hotspots (option A .hotspot buttons, placed over the 3D pins)
const overlay = $('overlay');
const spots = PLACES.map(p => {
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'hotspot'; b.dataset.id = p.id; b.setAttribute('aria-label', `${p.name}: open`);
  b.innerHTML = `<span class="hotspot__label">${p.name}</span>`;
  b.addEventListener('click', () => { unlockSound(); vib(12); A.play('tap'); openPlace(p.id, { walk: true }); });
  b.addEventListener('pointerenter', () => { hoverPin = p.id; });
  b.addEventListener('pointerleave', () => { hoverPin = null; });
  overlay.appendChild(b);
  return { p, b, at: T(p.xy[0], p.xy[1], C.pinZ) };
});
let hoverPin = null;

// ---------------------------------------------------------------- passport (option A logic)
const progressNow = () => K.progress(st);
function renderPassport() {
  const pr = progressNow();
  $('passportCount').textContent = `${pr.done}/${pr.total}`;
  $('passportBtn').setAttribute('aria-label', `Passport, ${pr.done} of ${pr.total} done`);
  $('stampGrid').innerHTML = C.places.map(p => p.built
    ? `<li class="stamp ${st.stamps[p.id] ? 'is-stamped' : ''}"><button type="button" data-go="${p.id}" aria-label="${p.name}${st.stamps[p.id] ? ', stamped' : ', not visited yet'}"><span class="stamp__mark">${icon('check')}</span><span>${p.name}</span></button></li>`
    : `<li class="stamp is-soon"><span class="stamp__mark"></span><span>${p.name}</span><span class="stamp__soon">Coming soon</span></li>`).join('');
  $('taskList').innerHTML = C.tasks.map(t =>
    `<li class="task ${st.tasks[t.id] ? 'is-done' : ''}"><span class="task__box">${icon('check')}</span><span class="task__label">${t.label}</span><span class="sr-only">${st.tasks[t.id] ? '(done)' : ''}</span></li>`).join('');
  $('passportDone').hidden = !pr.complete;
  spots.forEach(s => s.b.classList.toggle('is-stamped', !!st.stamps[s.p.id]));
}
$('stampGrid').addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) { closePassport(); openPlace(b.dataset.go, { walk: true }); } });
$('helpText').textContent = COARSE.matches
  ? 'Tap anywhere to walk. Long trips go by scooter. Drag to turn the city, pinch to zoom. Use the stick to steer and Ride to hop on the scooter.'
  : 'Click anywhere to walk, or use WASD / arrow keys. Long trips go by scooter, or press R to ride. E to interact. Drag to turn the city, scroll to zoom.';
function bump() { const c = $('passportCount'); c.classList.add('is-bump'); setTimeout(() => c.classList.remove('is-bump'), 280); }
function award(kind, id, label) {
  const bag = kind === 'stamp' ? st.stamps : st.tasks;
  if (bag[id]) return;
  bag[id] = Date.now(); save(); renderPassport(); bump(); A.play('stamp'); vib([12, 40, 12]);
  const pr = progressNow();
  toast(`${kind === 'stamp' ? 'Stamped' : 'Done'}: ${label} · ${pr.done}/${pr.total}`);
  if (pr.complete && !st.completeSeen) { st.completeSeen = true; save(); setTimeout(() => openPassport(), 1400); }
}
const task = id => { const t = C.tasks.find(t => t.id === id); if (t) award('task', id, t.label); };
let lastFocus = null;
function openPassport() { lastFocus = document.activeElement; renderPassport(); $('passport').hidden = $('passportScrim').hidden = false; document.body.classList.add('sheet-open'); $('passportTitle').focus(); }
function closePassport() {
  if ($('passport').hidden) return;
  $('passport').hidden = $('passportScrim').hidden = true; document.body.classList.remove('sheet-open');
  if (lastFocus && lastFocus.focus) lastFocus.focus();
}
$('passportBtn').addEventListener('click', () => { vib(10); A.play('tap'); openPassport(); });
$('passportClose').addEventListener('click', closePassport);
$('passportScrim').addEventListener('click', closePassport);
$('doneHello').addEventListener('click', () => { closePassport(); openPlace('say-hello', { walk: true }); });

// ---------------------------------------------------------------- shared content (one source for City + Classic: src/content/site-content.json)
let CONTENT = null;
const contentReady = fetch('/src/content/site-content.json').then(r => r.ok ? r.json() : null).then(j => { CONTENT = j; }).catch(() => {});
const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const abs = href => new URL(href, C.portfolio).href;
function cardHtml(id) {
  const pl = CONTENT && CONTENT.places[id]; if (!pl) return '';
  return pl.sections.map(k => {
    const s = CONTENT.sections[k]; let h = `<section class="pc-sec"><h3>${esc(s.title)}</h3>`;
    if (s.body) h += `<p>${esc(s.body)}</p>`;
    if (s.lines) h += s.lines.map(l => `<p>${esc(l)}</p>`).join('');
    if (k === 'plans') h += `<ul class="pc-list">${s.items.map(i => `<li class="pc-item"><b>${esc(i.name)}</b><span>${esc(i.sub)}</span><div class="pc-price">${esc(i.price)} <small>${esc(i.unit)}</small></div><ul class="pc-feats">${i.feats.map(f => `<li>${esc(f)}</li>`).join('')}</ul></li>`).join('')}</ul>`;
    else if (s.items) h += `<ul class="pc-list">${s.items.map(i => `<li class="pc-item"><b>${i.link ? `<a href="${esc(abs(i.link))}" target="_blank" rel="noopener">${esc(i.name)}</a>` : esc(i.name)}</b><span>${esc(i.desc)}</span></li>`).join('')}</ul>`;
    if (s.cta) h += `<p><a class="btn-primary" href="${esc(CONTENT.booking)}" target="_blank" rel="noopener">${esc(s.cta)}</a></p>`;
    return h + '</section>';
  }).join('');
}
// City | Classic: the two views of one agency site. Classic opens the studio view at the section that matches the open card (position kept both ways: Classic -> City uses #<place-id>)
function classicUrl() {
  const route = (CONTENT && CONTENT.classicRoute) || '#/studio';
  const at = current && CONTENT && CONTENT.places[current.id] && CONTENT.places[current.id].classic;
  return new URL(route + (at ? '?at=' + encodeURIComponent(at) : ''), (CONTENT && CONTENT.classicBase) || location.origin + '/').href;   // same agency site, other view
}
$('modeClassic').addEventListener('click', e => { e.preventDefault(); A.play('tap'); location.href = classicUrl(); });   // href /#/studio stays the no-JS fallback

// ---------------------------------------------------------------- place panel (option A logic; camera glides to the place)
const panel = $('panel');
let current = null, panelFocusBack = null;
const panelOpen = () => !panel.hidden;
const dist = (a, b) => Math.hypot(a.x - (b.x != null ? b.x : b[0]), a.y - (b.y != null ? b.y : b[1]));
function openPlace(id, o = {}) {
  const p = PLACES.find(p => p.id === id); if (!p) return;
  const i = PLACES.indexOf(p);
  if (!panelOpen()) panelFocusBack = document.activeElement;
  current = p;
  $('panelKind').textContent = p.kind; $('panelTitle').textContent = p.name; $('panelStory').textContent = p.story;
  const link = $('panelLink');
  link.hidden = !p.link; $('panelSoon').hidden = !!p.link;
  if (p.link) { link.href = new URL(p.link, C.portfolio).href; $('panelLinkLabel').textContent = p.linkLabel || 'View case study'; }
  $('panelStep').textContent = `${i + 1} of ${PLACES.length}`;
  $('panelContent').innerHTML = cardHtml(p.id);
  if (panel.hidden) { panel.hidden = false; panel.classList.add('is-entering'); requestAnimationFrame(() => requestAnimationFrame(() => panel.classList.remove('is-entering'))); }
  if (innerWidth <= 640) document.body.classList.add('sheet-open');
  history.replaceState(null, '', '#' + p.id);
  glide(T(p.xy[0], p.xy[1], 2), Math.min(camera.position.distanceTo(controls.target), 48), o.instant ? 0 : 1000);
  award('stamp', p.id, p.name);
  if (o.walk && dist(hero, K.door(p)) > 4) goTo(...K.door(p), { keepCam: true });
  $('panelTitle').focus({ preventScroll: true });
}
function closePanel() {
  if (!panelOpen()) return;
  panel.hidden = true; current = null; document.body.classList.remove('sheet-open');
  history.replaceState(null, '', location.pathname + location.search);
  if (panelFocusBack && panelFocusBack.focus && document.contains(panelFocusBack)) panelFocusBack.focus();
}
$('panelClose').addEventListener('click', closePanel);
const step = d => { const i = PLACES.indexOf(current); openPlace(PLACES[(i + d + PLACES.length) % PLACES.length].id, { walk: true }); A.play('tap'); vib(8); };
$('prevBtn').addEventListener('click', () => step(-1));
$('nextBtn').addEventListener('click', () => step(1));
addEventListener('hashchange', () => { const id = location.hash.slice(1); if (PLACES.some(p => p.id === id)) openPlace(id); });

// ---------------------------------------------------------------- camera glide + follow
let tween = null, follow = true;
const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
function glide(target, distance, ms = 900) {
  const dir = camera.position.clone().sub(controls.target).normalize();
  const to = { t: target.clone(), c: target.clone().add(dir.multiplyScalar(distance)) };
  if (!ms || RM.matches) { controls.target.copy(to.t); camera.position.copy(to.c); tween = null; return; }
  tween = { t0: performance.now(), ms, ft: controls.target.clone(), fc: camera.position.clone(), to };
}

// ---------------------------------------------------------------- ride, walk-to
function setRide(on) {
  hero.riding = on;
  const b = $('rideBtn'); b.setAttribute('aria-pressed', String(on));
  b.querySelector('.ride-btn__label').textContent = on ? 'Walk' : 'Ride';
  b.querySelector('.ride-btn__icon').innerHTML = icon(on ? 'walk' : 'scooter');
  b.setAttribute('aria-label', on ? 'Get off the scooter and walk' : 'Ride the scooter');
  heroG.userData.scoot.visible = on;
}
function toggleRide() { unlockSound(); hero.forceRide = !hero.riding; setRide(hero.forceRide); vib(10); A.play('tap'); }
$('rideBtn').addEventListener('click', toggleRide);
function goTo(x, y, o = {}) { hero.target = [x, y]; hero.keepCam = !!o.keepCam; follow = true; if (!hero.forceRide) setRide(dist(hero, hero.target) > C.rideAfter); }

// ---------------------------------------------------------------- input: tap/click (pins, ground), keys, joystick
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
let down = null;
canvas.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
canvas.addEventListener('pointerup', e => {
  if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 8 || performance.now() - down.t > 600) { down = null; return; }
  down = null;
  ndc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const pinHit = ray.intersectObjects(Object.values(pins).map(p => p.mesh), false)[0];
  if (pinHit) { A.play('tap'); openPlace(pinHit.object.userData.place, { walk: true }); return; }
  const hit = ray.intersectObjects(pickables, false)[0];
  if (!hit) return;
  const x = hit.point.x, y = -hit.point.z;
  if (hit.object.name.includes('|water|') || y > C.seaY && !walkable(x, y)) { toast("That's the sea. The pier goes out to the lighthouse."); return; }
  if (!walkable(x, y)) { toast("Can't walk in there. Try the door."); return; }
  goTo(x, y);
});
const keys = new Set(), joy = { x: 0, y: 0 };
const KEYMAP = { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (!$('welcome').hidden) closeWelcome(); else if (!$('passport').hidden) closePassport(); else closePanel(); return; }
  if (e.target.closest && e.target.closest('input, textarea')) return;
  if (!$('welcome').hidden) { if (e.key === 'Enter' && e.target === document.body) { e.preventDefault(); $('welcomeWork').click(); } return; }
  if (KEYMAP[e.code]) { keys.add(e.code); e.preventDefault(); hero.target = null; follow = true; }
  else if (e.code === 'KeyE' && !e.repeat) interact();
  else if (e.code === 'KeyR' && !e.repeat) toggleRide();
  else if (e.code === 'Backquote') $('stats').classList.toggle('is-on');
}, true);   // capture: OrbitControls' own arrow-key pan never sees the keys
addEventListener('keyup', e => keys.delete(e.code));
addEventListener('blur', () => keys.clear());
const joyEl = $('joystick'), knob = $('knob');
let joyId = null;
function joyMove(e) {
  const r = joyEl.getBoundingClientRect(), R = r.width / 2;
  let dx = e.clientX - (r.left + R), dy = e.clientY - (r.top + R);
  const m = Math.hypot(dx, dy), lim = R - 12;
  if (m > lim) { dx *= lim / m; dy *= lim / m; }
  knob.style.transform = `translate(${dx}px,${dy}px)`; joy.x = dx / lim; joy.y = dy / lim;
}
joyEl.addEventListener('pointerdown', e => { unlockSound(); joyId = e.pointerId; joyEl.setPointerCapture(e.pointerId); hero.target = null; follow = true; joyMove(e); vib(8); });
joyEl.addEventListener('pointermove', e => { if (e.pointerId === joyId) joyMove(e); });
const joyEnd = e => { if (e.pointerId !== joyId) return; joyId = null; joy.x = joy.y = 0; knob.style.transform = ''; };
joyEl.addEventListener('pointerup', joyEnd); joyEl.addEventListener('pointercancel', joyEnd);

// ---------------------------------------------------------------- proximity pill + dog + birds
const pill = document.createElement('button');
pill.type = 'button'; pill.className = 'prox-pill'; pill.hidden = true; pill.style.pointerEvents = 'auto';
pill.innerHTML = '<kbd>E</kbd><span></span>';
overlay.appendChild(pill);
let near = null;
pill.addEventListener('click', () => { unlockSound(); interact(); });
function interact() { if (!near) return; vib(10); near.act(); }
function findNear() {
  let best = null, bd = 1e9;
  PLACES.forEach(p => { const d = dist(hero, K.door(p)); if (d < 6.5 && d < bd) { bd = d; best = { label: `Open ${p.name}`, act: () => openPlace(p.id) }; } });
  const dd = dist(hero, [dogS.x, dogS.y]);
  if (dd < 4.5 && dd < bd) best = { label: 'Pet the dog', act: () => dogPet() };
  return best;
}
const bubbles = [];
function bubble(text, gx, gy, z) {
  const b = document.createElement('div'); b.className = 'bubble'; b.textContent = text; overlay.appendChild(b);
  const f = { b, at: T(gx, gy, z) }; bubbles.push(f);
  setTimeout(() => { b.style.opacity = '0'; setTimeout(() => { b.remove(); bubbles.splice(bubbles.indexOf(f), 1); }, 300); }, 1600);
}
// dog: waits at C.dog.xy; trots along when the hero comes near (state-tied), wags only while petted
const dogS = { x: C.dog.xy[0], y: C.dog.xy[1], yaw: 0.8, v: 0 };
dog.position.copy(T(dogS.x, dogS.y, PAVE)); dog.rotation.y = dogS.yaw;
let wagUntil = 0;
function dogPet() { A.play('whine', { gap: 0.8 }); bubble('Happy tail', dogS.x, dogS.y, 1.4); wagUntil = performance.now() + 1600; task('dog'); }
const birdMat = { koel: '#2f3a44', crow: '#3a3633', myna: '#6b4a35' };
// birds: 2 draws for the flock (body + head + tail merged; wings as instances hinged at the shoulder), local +x = beak
const BIRD_BODY = mergeGeometries([new THREE.SphereGeometry(0.12, 10, 7).scale(1.5, 0.85, 0.85),
  new THREE.SphereGeometry(0.075, 8, 6).translate(0.17, 0.07, 0), new THREE.ConeGeometry(0.025, 0.07, 6).rotateZ(-Math.PI / 2).translate(0.27, 0.06, 0),
  new THREE.BoxGeometry(0.16, 0.02, 0.09).translate(-0.24, 0.02, 0)].map(g => g.toNonIndexed()));
const BIRD_WING = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0.07, 0, 0), new THREE.Vector3(-0.09, 0, 0), new THREE.Vector3(-0.05, 0, 0.24),
  new THREE.Vector3(0.07, 0, 0), new THREE.Vector3(-0.05, 0, 0.24), new THREE.Vector3(0.02, 0, 0.2)]);
BIRD_WING.computeVertexNormals();
const birdM = new THREE.MeshStandardMaterial({ roughness: 0.8 }), wingM = new THREE.MeshStandardMaterial({ roughness: 0.8, side: THREE.DoubleSide });
const birdIM = new THREE.InstancedMesh(BIRD_BODY, birdM, C.birds.length), wingIM = new THREE.InstancedMesh(BIRD_WING, wingM, C.birds.length * 2);
birdIM.castShadow = wingIM.castShadow = true; birdIM.frustumCulled = wingIM.frustumCulled = false;   // they fly far from their home bounds
scene.add(birdIM, wingIM);
const _bm = new THREE.Matrix4(), _bw = new THREE.Matrix4(), _bq = new THREE.Quaternion(), _bs = new THREE.Vector3(1, 1, 1), _bx = new THREE.Vector3(1, 0, 0), _by = new THREE.Vector3(0, 1, 0);
const birds = C.birds.map((b, i) => {
  const home = T(b.xy[0], b.xy[1], PAVE + 0.12), c = new THREE.Color(birdMat[b.kind]);
  birdIM.setColorAt(i, c); wingIM.setColorAt(i * 2, c); wingIM.setColorAt(i * 2 + 1, c);
  const g = { position: home.clone(), rotation: { y: Math.random() * 6 } };   // plain state; drawn by birdPose()
  return { ...b, i, g, flap: 0, home, away: 0, vel: new THREE.Vector3(), cool: 0 };
});
function birdPose(b) {
  _bq.setFromAxisAngle(_by, b.g.rotation.y); _bm.compose(b.g.position, _bq, _bs); birdIM.setMatrixAt(b.i, _bm);
  for (const sd of [1, -1]) {
    _bw.makeRotationX(sd * b.flap).premultiply(new THREE.Matrix4().makeTranslation(0, 0.07, sd * 0.05));
    if (sd < 0) _bw.multiply(new THREE.Matrix4().makeScale(1, 1, -1));
    wingIM.setMatrixAt(b.i * 2 + (sd < 0), _bw.premultiply(_bm));
  }
  birdIM.instanceMatrix.needsUpdate = wingIM.instanceMatrix.needsUpdate = true;
}
birds.forEach(b => { b.flap = -0.15; birdPose(b); });   // folded wings at rest
let lastFlap = 0;
function startle(b, now) {
  b.away = now; const out = T(b.xy[0] - hero.x, b.xy[1] - hero.y, 0).setY(0).normalize();
  b.vel.set(out.x * 6, 4.5, out.z * 6); b.g.rotation.y = Math.atan2(-out.z, out.x);
  if (now - lastFlap > 1200) { lastFlap = now; A.play('flap', { vol: 0.6 }); setTimeout(() => { if (A.play(b.kind, { vol: 0.7, gap: 1.2 }) && b.kind === 'koel') task('koel'); }, 180); }
  task('birds');
}

// ---------------------------------------------------------------- street life: walkers on pavements, rickshaw + scooters on roads (option A paths)
// Walkers and riders are clones of the hero rig (SkeletonUtils) in their own clothes (vertex colours swapped per body part),
// walking with the same no-slide timeScale; scooters are the rigged scooter + a rider in the ride pose; the auto-rickshaw is built here.
const WALK = [[-35, 5, -5, 5], [8, 5, 35, 5], [-30, -5, -8, -5], [10, -5, 38, -5], [-30, 50, 10, 50], [15, 42, 55, 42], [-36, -55, -36, -12], [44, -55, 44, -10], [-30, -36, 30, -36], [48, 5, 85, 5]];
const CARS = [{ k: 'auto', a: [-95, 1.75], b: [75, 1.75], v: 6.5 }, { k: 'scoot', a: [75, -1.75], b: [-95, -1.75], v: 8.5 },
  { k: 'scoot', a: [-95, 47.4], b: [75, 47.4], v: 8 }, { k: 'auto', a: [-38.6, -60], b: [-38.6, 40], v: 6 }, { k: 'scoot', a: [-41.4, 40], b: [-41.4, -60], v: 7.5 }];
const OUTFIT = [   // [top (jacket), tee, bottom] sRGB
  ['#8fa58b', '#e8e2d8', '#3b4250'], ['#d89282', '#f1e9dc', '#4a4038'], ['#c9b27a', '#7d8fa3', '#2f3a44'], ['#7d8fa3', '#e8e2d8', '#5b4a3c'],
  ['#b98aa0', '#f1e9dc', '#34393f'], ['#e8e2d8', '#8fa58b', '#4f5a6b'], ['#6f7a42', '#d8c9a8', '#3a3633'], ['#a8473e', '#e8e2d8', '#2c2825']];
const SKINS = ['#c98f73', '#a8704f', '#8a5a44', '#d9a98d'];
const outfitGeo = {};
function outfit(geo, i) {   // hero colours: hair/shoes black, skin (0.45,0.2,0.1), jacket + trousers near-black teal/green, tee sage (0.3,0.4,0.35)
  if (outfitGeo[i]) return outfitGeo[i];
  const g = geo.clone(), c = g.attributes.color.clone(), p = g.attributes.position, [top, tee, bot] = OUTFIT[i % OUTFIT.length].map(h => new THREE.Color(h));
  const skin = new THREE.Color(SKINS[i % SKINS.length]), q = new THREE.Color();
  for (let k = 0; k < c.count; k++) {
    const r = c.getX(k), gg = c.getY(k), b = c.getZ(k), y = p.getY(k), mx = Math.max(r, gg, b);
    if (r > 0.3 && r > gg * 1.7 && r > b * 2.5 && mx < 0.6) q.copy(skin).multiplyScalar(r / 0.45);   // skin, keeps its shading
    else if (Math.abs(r - 0.3) < 0.08 && Math.abs(gg - 0.4) < 0.08 && Math.abs(b - 0.35) < 0.08) q.copy(tee).multiplyScalar(gg / 0.4);
    else if (mx < 0.09 && y > 0.12 && y < 0.95 && gg >= r) q.copy(bot).multiplyScalar(0.6 + mx * 5);
    else if (mx < 0.09 && y >= 0.95 && y < 1.5 && gg >= r && b >= r) q.copy(top).multiplyScalar(0.55 + mx * 5);
    else continue;
    c.setXYZ(k, q.r, q.g, q.b);
  }
  g.setAttribute('color', c); return (outfitGeo[i] = g);
}
function person(i, clip) {   // clone of the hero rig in outfit i, playing clip
  const src = rigSrc.hero; if (!src) return null;
  const s = skClone(src.scene);
  s.traverse(o => { if (o.isSkinnedMesh) { o.geometry = outfit(o.geometry, i); o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; } });
  const mixer = new THREE.AnimationMixer(s), a = mixer.clipAction(src.animations.find(c => c.name === clip));
  a.play(); a.time = Math.random() * a.getClip().duration;
  return { s, mixer, a };
}
function autoRickshaw() {   // local +z forward (as the rigs): black chassis, green body, yellow canopy, 3 wheels, a driver in the ride pose
  const g = new THREE.Group(), parts = { dk: [], gr: [], ye: [], gl: [] };
  const box = (k, w, h, d, x, y, z) => parts[k].push(new THREE.BoxGeometry(w, h, d).translate(x, y, z));
  box('dk', 1.24, 0.12, 2.55, 0, 0.36, -0.05);                     // floor pan
  box('gr', 1.26, 0.42, 1.25, 0, 0.63, -0.62);                     // rear tub
  box('gr', 0.92, 0.62, 0.42, 0, 0.72, 1.02);                      // nose
  box('dk', 1.30, 0.05, 1.3, 0, 0.86, -0.62);                      // seat rail
  for (const [x, z] of [[-0.6, 1.0], [0.6, 1.0], [-0.6, -1.22], [0.6, -1.22]]) box('dk', 0.05, 0.95, 0.05, x, 1.3, z);   // canopy posts
  parts.ye.push(new THREE.CylinderGeometry(0.66, 0.66, 2.35, 18, 1, false, Math.PI / 2, Math.PI).rotateX(Math.PI / 2).scale(1, 0.42, 1).translate(0, 1.75, -0.1));   // curved top
  box('ye', 1.3, 0.75, 0.05, 0, 1.4, -1.26);                       // back panel
  box('gl', 1.0, 0.5, 0.03, 0, 1.35, 1.1);                         // windscreen
  const wheel = new THREE.CylinderGeometry(0.24, 0.24, 0.14, 16).rotateZ(Math.PI / 2);
  for (const [x, z] of [[0, 1.05], [-0.66, -0.75], [0.66, -0.75]]) parts.dk.push(wheel.clone().translate(x, 0.24, z));
  const M = { dk: new THREE.MeshStandardMaterial({ color: '#2a2725', roughness: 0.75 }), gr: new THREE.MeshStandardMaterial({ color: '#2f6b4f', roughness: 0.5 }),
    ye: new THREE.MeshStandardMaterial({ color: '#e2b437', roughness: 0.55 }), gl: MAT.glass };
  for (const k in parts) { const m = new THREE.Mesh(mergeGeometries(parts[k].map(x => x.index ? x.toNonIndexed() : x)), M[k]); m.castShadow = k !== 'gl'; m.receiveShadow = true; g.add(m); }
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.08, 10, 8), MAT.glow); lamp.position.set(0, 0.95, 1.24); g.add(lamp);
  return g;
}
const walkers = [], cars = [];
const NWALK = PHONE ? 6 : WALK.length;
rigsReady.then(() => {
  WALK.slice(0, NWALK).forEach((s, i) => {
    const p = person(i, 'walk'); if (!p) return;
    const v = 1.15 + (i % 4) * 0.12; p.a.timeScale = v / RIG_V.hero; scene.add(p.s);
    walkers.push({ ...p, g: p.s, s, t: (i * 0.37) % 1, v, len: Math.hypot(s[2] - s[0], s[3] - s[1]), dir: i % 2 ? -1 : 1, yaw: 0 });
  });
  CARS.forEach((c, i) => {
    const g = new THREE.Group();
    let rider = null;
    if (c.k === 'auto') { g.add(autoRickshaw()); rider = person(3 + i, 'ride'); if (rider) rider.s.position.set(0, 0.05, 0.55); }
    else {
      if (rigSrc.scooter) { const sc = rigSrc.scooter.scene.clone(); sc.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); g.add(sc); }
      rider = person(5 + i, 'ride');
    }
    if (rider) g.add(rider.s);
    scene.add(g);
    cars.push({ g, c, rider, t: Math.random(), len: Math.hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]), yaw: Math.atan2(c.b[0] - c.a[0], -(c.b[1] - c.a[1])) });
  });
});

// ---------------------------------------------------------------- welcome + top controls
function showWelcome() { $('welcome').hidden = $('welcomeScrim').hidden = false; document.body.classList.add('sheet-open'); $('welcomeWork').focus(); }
function closeWelcome() { $('welcome').hidden = $('welcomeScrim').hidden = true; document.body.classList.remove('sheet-open'); if (!st.welcomed) { st.welcomed = true; save(); } }
$('welcomeWork').addEventListener('click', () => { unlockSound(); vib(12); closeWelcome(); openPlace(C.welcomeTarget, { walk: true }); });
$('welcomeLook').addEventListener('click', () => {
  unlockSound(); vib(10); closeWelcome();
  toast(COARSE.matches ? 'Tap anywhere to walk. Drag to turn, pinch to zoom.' : 'Click to walk or use WASD. E to interact, R to ride.', 4200);
});
const OVER = T(-27, 30, 0);
$('overviewBtn').addEventListener('click', () => { vib(8); A.play('tap'); follow = false; glide(OVER, 230, 1000); });
$('meBtn').addEventListener('click', () => { vib(8); A.play('tap'); follow = true; glide(T(hero.x, hero.y, 1), 34, 700); });

// ---------------------------------------------------------------- frame loop
const v3 = new THREE.Vector3();
const fpsS = []; let fps = 0, prev = performance.now(), proxT = 0, statT = 0;
function screen(p) { v3.copy(p).project(camera); return [(v3.x + 1) / 2 * innerWidth, (1 - v3.y) / 2 * innerHeight, v3.z < 1]; }
function frame(now) {
  const dt = Math.min(0.05, (now - prev) / 1000); prev = now;
  fpsS.push(now); while (fpsS[0] < now - 1000) fpsS.shift(); fps = fpsS.length;
  uTime.value = now / 1000;
  duskStep(now);

  // hero movement: keys / stick move relative to the camera; or toward a tapped target
  let ix = joy.x, iy = joy.y;
  keys.forEach(c => { ix += KEYMAP[c][0]; iy += KEYMAP[c][1]; });
  const im = Math.min(1, Math.hypot(ix, iy)), speed = hero.riding ? C.rideSpeed : WALK_V;
  let mx = 0, my = 0, moving = false;
  if (im > 0.12) {
    camera.getWorldDirection(v3); const fx = v3.x, fy = -v3.z, fl = Math.hypot(fx, fy) || 1;   // camera forward on the ground
    const fwd = [fx / fl, fy / fl], right = [fwd[1], -fwd[0]], n = Math.hypot(ix, iy) || 1;
    mx = (right[0] * ix / n - fwd[0] * iy / n) * speed * im * dt; my = (right[1] * ix / n - fwd[1] * iy / n) * speed * im * dt;
    moving = true;
  } else if (hero.target) {
    const dx = hero.target[0] - hero.x, dy = hero.target[1] - hero.y, d = Math.hypot(dx, dy), s = speed * dt;
    if (d <= s) { mx = dx; my = dy; hero.target = null; if (!hero.forceRide && hero.riding) setRide(false); }
    else { mx = dx / d * s; my = dy / d * s; }
    moving = true;
  }
  if (moving && (mx || my)) {
    const ox = hero.x, oy = hero.y;
    if (walkable(hero.x + mx, hero.y + my)) { hero.x += mx; hero.y += my; }
    else if (walkable(hero.x + mx, hero.y)) hero.x += mx;
    else if (walkable(hero.x, hero.y + my)) hero.y += my;
    else { hero.target = null; moving = false; }
    if (hero.x !== ox || hero.y !== oy) hero.yaw = Math.atan2(hero.x - ox, -(hero.y - oy));   // local +z (shirt side) faces the move
    if (hero.riding) task('ride');
  }
  hero.moving = moving;
  if (moving) hero.phase += dt * (hero.riding ? 1.2 : 1.9);
  A.humSet(moving && hero.riding ? (im > 0.12 ? im : 1) : 0);
  const prevHero = heroG.position.clone();
  hero.v += ((dt ? Math.hypot(heroG.position.x - T(hero.x, hero.y).x, heroG.position.z - T(hero.x, hero.y).z) / dt : 0) - hero.v) * Math.min(1, dt * 12);
  heroG.position.copy(T(hero.x, hero.y, PAVE));
  if (hero.riding) play(rig.hero, 'ride'); else if (moving && hero.v > 0.15) play(rig.hero, 'walk', hero.v / RIG_V.hero); else play(rig.hero, 'idle', RM.matches ? 0 : 1);
  const dy = hero.yaw - heroG.rotation.y;   // turn the shortest way
  heroG.rotation.y += Math.atan2(Math.sin(dy), Math.cos(dy)) * Math.min(1, dt * 10);

  // camera: glide tween, else follow the hero by moving target + camera together
  if (tween) {
    const k = Math.min(1, (now - tween.t0) / tween.ms), e = ease(k);
    controls.target.lerpVectors(tween.ft, tween.to.t, e); camera.position.lerpVectors(tween.fc, tween.to.c, e);
    if (k >= 1) tween = null;
  } else if (follow && !hero.keepCam && moving) {
    v3.copy(heroG.position).setY(1).sub(controls.target).multiplyScalar(RM.matches ? 1 : Math.min(1, dt * 3));
    controls.target.add(v3); camera.position.add(v3);
  }
  controls.update();
  // shadow box follows the view target
  sun.target.position.copy(controls.target); sun.position.copy(controls.target).addScaledVector(SUN_DIR, 150);
  for (const o of props) o.visible = o.geometry.boundingSphere.center.distanceTo(camera.position) - o.geometry.boundingSphere.radius < PROP_FAR;

  // pins: lift a little while hovered (state-tied, no idle loop)
  for (const id in pins) { const p = pins[id], up = hoverPin === id ? 0.35 : 0; p.mesh.position.y += (p.base + up - p.mesh.position.y) * Math.min(1, dt * 8); }

  // dog tail wag only while petted
  {
    const home = C.dog.xy, near9 = dist(hero, home) < 10 && !hero.riding;
    const sy = Math.sin(hero.yaw), cy = Math.cos(hero.yaw);   // hero forward (sy, -cy), right (-cy, -sy): the dog keeps behind-right
    const off = near9 ? [hero.x - sy * 1.3 - cy * 0.9, hero.y + cy * 1.3 - sy * 0.9] : home;
    const dx = off[0] - dogS.x, dy = off[1] - dogS.y, d = Math.hypot(dx, dy);
    const want = d > 0.5 ? Math.min(DOG_MAX, d * 1.6) : 0;
    dogS.v += (want - dogS.v) * Math.min(1, dt * 6);
    if (dogS.v > 0.05 && d > 0.05) {
      const s = Math.min(d, dogS.v * dt), nx = dogS.x + dx / d * s, ny = dogS.y + dy / d * s;
      if (walkable(nx, ny)) { dogS.x = nx; dogS.y = ny; dogS.yaw = Math.atan2(dx, -dy); } else dogS.v = 0;
    }
    dog.position.copy(T(dogS.x, dogS.y, PAVE));
    const dr = dogS.yaw - dog.rotation.y; dog.rotation.y += Math.atan2(Math.sin(dr), Math.cos(dr)) * Math.min(1, dt * 8);
    if (dogS.v > 0.12) play(rig.dog, 'walk', dogS.v / RIG_V.dog);
    else play(rig.dog, now < wagUntil ? 'wag' : 'idle', RM.matches && now >= wagUntil ? 0 : 1);
    for (const k in rig) rig[k].mixer.update(dt);
  }

  // birds
  birds.forEach(b => {
    if (!b.away) { if (moving && now > b.cool && dist(hero, b.xy) < 7) startle(b, now); return; }
    const t = (now - b.away) / 1000;
    if (t < 9) { b.g.position.addScaledVector(b.vel, dt); b.flap = Math.sin(now / 45 + b.i) * 0.9; birdPose(b); }   // wings beat only while flying away
    else if (t > 24) { b.g.position.copy(b.home); b.flap = -0.15; b.away = 0; b.cool = now + 4000; birdPose(b); }
  });

  // street life
  if (!RM.matches) {
    walkers.forEach(w => {
      w.t += w.v * dt / w.len; if (w.t > 1) { w.t = 0; w.dir *= -1; }
      const s = w.s, f = w.dir > 0 ? w.t : 1 - w.t;
      w.g.position.copy(T(s[0] + (s[2] - s[0]) * f, s[1] + (s[3] - s[1]) * f, PAVE));
      const want = Math.atan2((s[2] - s[0]) * w.dir, -(s[3] - s[1]) * w.dir), d = want - w.g.rotation.y;   // turn round at the path end, not snap
      w.g.rotation.y += Math.atan2(Math.sin(d), Math.cos(d)) * Math.min(1, dt * 6);
      w.mixer.update(dt);
    });
    cars.forEach(it => {
      const c = it.c; it.t += c.v * dt / it.len; if (it.t > 1) it.t -= 1;
      it.g.position.copy(T(c.a[0] + (c.b[0] - c.a[0]) * it.t, c.a[1] + (c.b[1] - c.a[1]) * it.t, 0.04));
      it.g.rotation.y = it.yaw;
      if (it.rider) it.rider.mixer.update(dt);
    });
  }

  // pier end
  if (moving && dist(hero, C.pierEnd) < 3) { if (!st.tasks.pier) toast('End of the pier. A lighthouse goes up here soon.'); task('pier'); }

  // proximity pill
  if (now - proxT > 120) {
    proxT = now;
    const n = findNear();
    if ((n && n.label) !== (near && near.label)) { pill.hidden = !n; if (n) pill.querySelector('span').textContent = n.label; }
    near = n;
  }
  renderer.render(scene, camera);

  // DOM overlays after the camera moved
  if (near) { const [sx, sy] = screen(v3.copy(heroG.position).setY(2.3)); pill.style.transform = `translate(${sx}px,${sy}px) translate(-50%,-100%)`; }
  spots.forEach(s => { const [sx, sy, ok] = screen(s.at); s.b.style.transform = `translate(${sx}px,${sy}px)`; s.b.style.visibility = ok ? '' : 'hidden'; });
  bubbles.forEach(f => { const [sx, sy] = screen(f.at); f.b.style.transform = `translate(${sx}px,${sy}px) translate(-50%,-100%)`; });

  if (now - statT > 500) {
    statT = now;
    const i = renderer.info.render;
    Object.assign(window.__rt.stats, { fps, calls: i.calls, tris: i.triangles });
    $('stats').textContent = `${fps} fps · ${i.calls} draws · ${(i.triangles / 1000).toFixed(0)}k tris\n${(stats.bytes / 1048576).toFixed(1)} MB · load ${stats.loadMs || '…'} ms`;
  }
  requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- boot
function resize() { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight, false); }
addEventListener('resize', resize); resize();
renderPassport(); setSound(false);
setView(T(hero.x, hero.y, 1), 40);
if (/[?&]stats/.test(location.search)) $('stats').classList.add('is-on');
window.__rt = { rig, rigsReady, dogS, props, heroG, dog, scootG, classicUrl, content: () => CONTENT, stats, renderer, scene, camera, controls, hero, st, openPlace, closePanel, goTo, walkable, pins, glide, T };
Object.assign(window.__rt, { SEA_K, setDusk, dusk: () => dusk.v, life: { walkers, cars }, placeIds: () => [...placeIds] });   // placeIds: place buildings in the page (new places appear once exported)   // scene hooks (scene agent)
Object.assign(stats, { fps: 0 });
Promise.all([loadAll(), contentReady]).then(() => {
  const deep = location.hash.slice(1);
  if (PLACES.some(p => p.id === deep)) openPlace(deep, { instant: true });
  else if (!st.welcomed) showWelcome();
});
requestAnimationFrame(frame);
