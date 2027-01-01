// The 3D world, on the reference's stack (island/TECH_TEARDOWN.md): R3F Canvas, PCF shadows, NeutralToneMapping, PerformanceMonitor DPR,
// drei useGLTF (meshopt), Rapier character + box colliders, one sun with a tight ortho shadow box on the hero's island.
import * as THREE from 'three';
import { Component, Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';
import { Ico } from './ui/icons';
import './pins.css';
import { PerformanceMonitor, useGLTF, Html, Instances, Instance, Text } from '@react-three/drei';
import { toCreasedNormals } from 'three-stdlib';
import { Physics, RigidBody, CuboidCollider } from '@react-three/rapier';
import { G, T, WORLD, NO_LAMP, isPost, useUI, onFloor, floorAt, islandAt, toast, A, RM, PHONE } from './store';
import { openPlace, PLACES, walkTo, HERO_DIST } from './actions';
import { Hero, Dog, SmallDog, ParkedScooter, Birds, HS, overHalo } from './Hero';
// hero + scooter fetch at start, not after rapier's wasm init and then one after the other (Hero suspends on each in turn)
['hero', 'scooter'].forEach(c => useGLTF.preload('/city-src/island/assets/chars/' + c + '.glb', false, true));   // one url each: an array is a different cache key from Hero's useGLTF(url) = double fetch
import { Cutout, cutout, placeAt } from './cut';

const W = window as any;
const uTime = { value: 0 }, uDusk = { value: 0 };
// sky all round and below (CSS behind the transparent canvas): a touch deeper blue at top and bottom, warm light band through the middle
const SKY = [['#b9d3ea', '#f6ede2', '#bdd5ea'], ['#2c4652', '#4f6a72', '#2a4250']].map(r => r.map(h => new THREE.Color(h)));   // d31: night = his deep blue-teal evening, so lamps and windows carry the scene
const sky = [0, 1, 2].map(() => new THREE.Color());
const uTip = { value: new THREE.Vector3() };   // underside tip shift: low sky now minus the day low sky the UNDER colours were picked for
const DUSK_Q = new URLSearchParams(location.search).get('dusk');   // ?dusk=0..1 forces the dusk value (shots, probes)

// ---------------------------------------------------------------- light: hemi 1.45, sun 2.5 (tight ortho box), cool fill, dusk palette
const L = { hemiSky: ['#fbf6ee', '#e9cdbb'], sun: ['#fff0dc', '#ffc08e'], fill: ['#b7c6e6', '#9aa6d8'] };   // d31: his night = warm-lit town under a dark teal sky, not a dim scene
const EVE = 0.9;   // d31: default = his warm evening (lights on, golden sun); the night toggle still goes to 1
const SUN_DIR = new THREE.Vector3(-7, 26, 16).normalize();   // l1: his sun (-7,26,16), 56 deg up: short, dark shadows and a lit plaza
function Lights() {
  const sun = useRef<THREE.DirectionalLight>(null!), hemi = useRef<THREE.HemisphereLight>(null!), fill = useRef<THREE.DirectionalLight>(null!);
  const { scene } = useThree();
  const c = useMemo(() => Object.fromEntries(Object.entries(L).map(([k, v]) => [k, v.map(h => new THREE.Color(h))])), []);
  useEffect(() => { scene.add(sun.current.target); }, [scene]);
  let k = useRef(0), fr = useRef(0);
  const gl = useThree(s => s.gl);
  useFrame((_, dt) => {
    // shadow map: every frame while the hero walks or the camera glides, else every 3rd frame (dog, birds move slowly)
    gl.shadowMap.autoUpdate = false; fr.current++;
    if (fr.current % (G.hero.speed > 0.01 || !G.hero.grounded || G.glide ? (PHONE ? 2 : 1) : 3) === 0) gl.shadowMap.needsUpdate = true;   // phones: every 2nd frame while moving
    const us = useUI.getState(), want = DUSK_Q !== null ? +DUSK_Q : us.phase === 'loading' ? 0 : us.dusk ? 1 : EVE, was = k.current;   // d31: light clay loading, night after
    k.current += (want - k.current) * Math.min(1, dt * 1.5); const d = k.current; uDusk.value = d;
    const e = 0.7 + THREE.MathUtils.smoothstep(d, 0.2, 0.85) * 0.5;   // d31: HDR emissive, lit by default (his night), so windows/lamps pass the bloom threshold
    for (const m of GLOWS) m.emissiveIntensity = e;
    hemi.current.color.lerpColors(c.hemiSky[0], c.hemiSky[1], d); hemi.current.intensity = 1.15 - 0.2 * d;   // l1: less sky fill so cast shadows read darker
    sun.current.color.lerpColors(c.sun[0], c.sun[1], d); sun.current.intensity = 2.7 - 0.75 * d;
    fill.current.color.lerpColors(c.fill[0], c.fill[1], d);
    if (Math.abs(was - d) > 1e-4 || fr.current % 60 === 1) {   // d31: repaint the sky now and then (the loader reset it, so a still night kept the day sky)
      sky.forEach((c, q) => c.lerpColors(SKY[0][q], SKY[1][q], d)); uTip.value.set(sky[2].r - SKY[0][2].r, sky[2].g - SKY[0][2].g, sky[2].b - SKY[0][2].b);
      document.body.style.background = `linear-gradient(#${sky[0].getHexString()}, #${sky[1].getHexString()} 50%, #${sky[2].getHexString()})`;
    }
    // shadow box sits on the island the hero is on (the reference's +-32 x +-22 m box follows the player)
    if (WORLD) {
      const isl = WORLD.islands[G.island], cx = isl.c[0] * 0.4 + G.hero.x * 0.6, cy = isl.c[1] * 0.4 + G.hero.y * 0.6;
      const t = sun.current.target.position.set(cx, isl.top, -cy);
      sun.current.position.copy(t).addScaledVector(SUN_DIR, 60); sun.current.target.updateMatrixWorld();
    }
  });
  const m = PHONE ? 1024 : 2048;
  return <>
    <hemisphereLight ref={hemi} args={['#fbf6ee', '#9f907f', 1.15]} />
    <directionalLight ref={sun} color="#fff0dc" intensity={2.7} castShadow shadow-mapSize={[m, m]} shadow-bias={-5e-5} shadow-normalBias={0.02} shadow-radius={2}
      shadow-camera-left={-32} shadow-camera-right={32} shadow-camera-top={22} shadow-camera-bottom={-22} shadow-camera-near={1} shadow-camera-far={140} />
    <directionalLight ref={fill} color="#b7c6e6" intensity={0.42} position={T(8, 10, 6)} />
  </>;
}

// ---------------------------------------------------------------- sky below: nothing under the islands; this invisible plane only answers clicks into the open sky
function SkyClick() {
  return <mesh rotation-x={-Math.PI / 2} position-y={-0.7}
    onClick={e => { if (e.delta > 8) return; toast(WORLD.pier ? 'Open sky. The pier goes out a little way.' : 'Open sky down there. Take a bridge.'); }}>
    <planeGeometry args={[700, 700]} /><meshBasicMaterial visible={false} />
  </mesh>;
}

// ---------------------------------------------------------------- island undersides: h2: a shallow faceted stone base per island (~6 m, was 14.5), pale stone fading into the low sky colour at the tip, so it floats without a dark mass
const UNDER = [[0.985, -0.62, '#d6cbbb'], [0.86, -1.6, '#cdc3b5'], [0.64, -2.9, '#c5c6c6'], [0.4, -4.2, '#c0cbd6'], [0.18, -5.3, '#bcd2e6']] as const;   // last ring ~ SKY[0][2]
function underGeo(i: (typeof WORLD.islands)[number], seed: number) {
  const [hx, hy, r] = i.plinth, ring: number[][] = [];
  for (const [sx, sy, a0] of [[1, 1, 0], [-1, 1, 0.5], [-1, -1, 1], [1, -1, 1.5]])   // rounded-rect outline, 5 points per corner arc
    for (let k = 0; k < 5; k++) { const a = (a0 + k / 8) * Math.PI; ring.push([sx * (hx - r) + Math.cos(a) * r, sy * (hy - r) + Math.sin(a) * r]); }
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, N = ring.length, P: number[] = [], C: number[] = [], col = new THREE.Color();
  const v: number[][][] = UNDER.map(([s, z], j) => ring.map(([x, y]) => { const k = j ? s * (0.9 + rnd() * 0.2) : s; return [x * k + (j ? (rnd() - 0.5) * 1.2 : 0), z + (j ? (rnd() - 0.5) * 0.45 : 0), -y * k]; }));
  const tip = [(rnd() - 0.5) * 2, -6.1 - rnd() * 0.8, (rnd() - 0.5) * 2];
  const tri = (a: number[], b: number[], c: number[], h: string) => { P.push(...a, ...b, ...c); col.set(h).multiplyScalar(0.94 + rnd() * 0.1); for (let q = 0; q < 3; q++) C.push(col.r, col.g, col.b); };
  for (let j = 0; j + 1 < v.length; j++) for (let k = 0; k < N; k++) {
    const a = v[j][k], b = v[j][(k + 1) % N], c = v[j + 1][k], d = v[j + 1][(k + 1) % N];
    tri(a, c, b, UNDER[j][2]); tri(b, c, d, UNDER[j + 1][2]);
  }
  for (let k = 0; k < N; k++) tri(v[v.length - 1][k], tip, v[v.length - 1][(k + 1) % N], UNDER[UNDER.length - 1][2]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  g.computeVertexNormals(); return g;   // non-indexed: flat facets
}
function tipShader(s: THREE.WebGLProgramParametersWithUniforms) {   // lower rings follow the sky's low colour as dusk comes in
  s.uniforms.uTip = uTip;
  s.vertexShader = 'varying float vUw;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vUw = smoothstep(-1.6, -5.6, position.y);');
  s.fragmentShader = 'uniform vec3 uTip;\nvarying float vUw;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb = max(diffuseColor.rgb + uTip * vUw, 0.0);');
}
function Undersides() {
  const geos = useMemo(() => WORLD.islands.map((i, n) => underGeo(i, 11 + n * 977)), []);
  return <>{WORLD.islands.map((i, n) => <mesh key={n} ref={freeze} geometry={geos[n]} position={[i.c[0], 0, -i.c[1]]} receiveShadow>
    <meshStandardMaterial vertexColors roughness={1} side={THREE.DoubleSide} onBeforeCompile={tipShader} />
  </mesh>)}</>;
}

// ---------------------------------------------------------------- clouds: his small soft puffs above, bigger ones drifting below and between the islands (high up); one instanced draw, no per-frame allocation
const PUFF = [[0, 0, 0, 1.6], [1.5, 0.15, -0.1, 1.15], [-1.4, 0.2, 0.15, 1.05], [0.3, 0.55, 0.6, 1.0]];
function Clouds() {
  const ref = useRef<THREE.InstancedMesh>(null!), o = useMemo(() => new THREE.Object3D(), []);
  const cl = useMemo(() => {
    const xs = WORLD.islands.map(i => i.c[0]), ys = WORLD.islands.map(i => i.c[1]);
    const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2;
    const R = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)) / 2 + 60;
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const up = Array.from({ length: 12 }, () => ({ x: cx + (rnd() * 2 - 1) * R, y: cy + (rnd() * 2 - 1) * R, s: 0.6 + rnd() * 0.45, z: 7 + rnd() * 3, r: rnd() * 6, v: 0.1 + rnd() * 0.06 }));
    const down = Array.from({ length: 22 }, () => ({ x: cx + (rnd() * 2 - 1) * R, y: cy + (rnd() * 2 - 1) * R * 0.7, s: 1.3 + rnd() * 1.4, z: -7 - rnd() * 16, r: rnd() * 6, v: 0.1 + rnd() * 0.06 }));
    return { cx, cy, R, c: [...up, ...down] };
  }, []);
  const fr = useRef(0), acc = useRef(0);
  useFrame((_, dt0) => {
    // perf: lay out every 2nd frame (drift 0.10-0.16 m/s = ~0.2 px a step at 30 fps, still smooth)
    acc.current += dt0; if (++fr.current % 2) return; const dt = acc.current; acc.current = 0;
    const m = ref.current; if (!m) return; let k = 0;
    for (const c of cl.c) {
      if (!RM.matches) { c.x += dt * c.v;   // his drift 0.10-0.16 m/s (LIVELY_TEARDOWN), ours was 0.5
      if (c.x > cl.cx + cl.R) c.x -= cl.R * 2; }
      let d = 1e9;   // clear of the islands: shrink away within ~10 m of a plinth (never over the hero)
      for (const i of WORLD.islands) { const qx = Math.abs(c.x - i.c[0]) - i.plinth[0], qy = Math.abs(c.y - i.c[1]) - i.plinth[1]; d = Math.min(d, Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0)); }
      const v = c.s * (c.z < 0 ? THREE.MathUtils.smoothstep(d, -6, 1) : THREE.MathUtils.smoothstep(d, 4, 12));   // below: may tuck under the rock, never up through the deck
      for (const p of PUFF) {
        o.position.set(c.x + p[0] * c.s, c.z + p[1] * c.s, -(c.y + p[2] * c.s)); o.rotation.y = c.r + k; o.scale.set(p[3] * v, p[3] * v * 0.62, p[3] * v); o.updateMatrix();
        m.setMatrixAt(k++, o.matrix);
      }
    }
    m.instanceMatrix.needsUpdate = true;
  });
  return <instancedMesh ref={ref} args={[undefined, undefined, cl.c.length * PUFF.length]} frustumCulled={false}>
    <icosahedronGeometry args={[1, 2]} />
    <meshStandardMaterial color="#ffffff" emissive="#efe8dc" emissiveIntensity={0.12} roughness={1} />
  </instancedMesh>;
}

// perf: static content stops recomposing its matrix every frame (446 objects did, ~0.6 s of an 8 s phone walk); call after it is placed
function freeze(o: THREE.Object3D | null, keep?: Set<THREE.Object3D>) { o?.traverse(c => { if (keep?.has(c)) return; c.updateMatrix(); c.matrixAutoUpdate = false; }); }
// drei RoundedBox, but each size is built once: its toCreasedNormals ran on every mount (clay plinths remount when an island lands), 200-350 ms on a phone
const RB = new Map<string, THREE.BufferGeometry>();
function RoundedBox({ args: [w, h, d], radius, smoothness = 4, children, ...rest }: any) {
  const k = [w, h, d, radius, smoothness].join();
  let g = RB.get(k);
  if (!g) {
    const e = 0.00001, r = radius - e, sh = new THREE.Shape();
    sh.absarc(e, e, e, -Math.PI / 2, -Math.PI, true); sh.absarc(e, h - r * 2, e, Math.PI, Math.PI / 2, true);
    sh.absarc(w - r * 2, h - r * 2, e, Math.PI / 2, 0, true); sh.absarc(w - r * 2, e, e, 0, -Math.PI / 2, true);
    g = new THREE.ExtrudeGeometry(sh, { depth: d - radius * 2, bevelEnabled: true, bevelSegments: 8, steps: 1, bevelSize: radius - e, bevelThickness: radius, curveSegments: smoothness });
    g.center(); g = toCreasedNormals(g, 0.4); RB.set(k, g);
  }
  return <mesh {...rest} geometry={g}>{children}</mesh>;
}
// ---------------------------------------------------------------- one island glb (clay silhouette while loading)
function Clay({ n }: { n: number }) {
  const i = WORLD.islands[n];
  const own = Object.values<any>(WORLD.places).filter(b => islandAt(b.x, b.y).n === n);
  return <group>
    <RoundedBox args={[i.plinth[0] * 2, i.top + 1, i.plinth[1] * 2]} radius={Math.min(1.5, i.plinth[2])} position={T(i.c[0], i.c[1], (i.top - 1) / 2)}>
      <meshStandardMaterial color="#e6dccd" roughness={1} />
    </RoundedBox>
    {own.map((b, k) => <mesh key={k} position={T(b.x, b.y, i.top + b.h / 2)}><boxGeometry args={[b.w * 0.9, b.h, b.d * 0.9]} /><meshStandardMaterial color="#efe6da" roughness={1} /></mesh>)}
  </group>;
}
function sway(m: THREE.MeshStandardMaterial) {
  m.onBeforeCompile = s => {
    s.uniforms.uTime = uTime;
    s.vertexShader = 'uniform float uTime;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec4 wq = modelMatrix * vec4(transformed, 1.0); float k = smoothstep(2.4, 4.4, wq.y), ph = wq.x * 0.21 + wq.z * 0.17;
      transformed.x += k * (0.07 * sin(uTime * 1.1 + ph) + 0.035 * sin(uTime * 2.3 + ph * 1.7)); transformed.z += k * 0.05 * sin(uTime * 0.9 + ph * 1.3);`);
  };
}
function glow(m: THREE.MeshStandardMaterial) {   // dusk: warm window/lamp-yellow vertex colours light up (heuristic on COLOR_0)
  m.onBeforeCompile = s => {
    s.uniforms.uDusk = uDusk;
    s.fragmentShader = 'uniform float uDusk;\n' + s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      float win = smoothstep(0.55, 0.75, vColor.r) * smoothstep(0.30, 0.45, vColor.g) * (1.0 - smoothstep(0.12, 0.25, vColor.b));
      totalEmissiveRadiance += vColor.rgb * win * smoothstep(0.2, 0.85, uDusk) * 1.15;`);
  };
}
const GLOWS: THREE.MeshStandardMaterial[] = [];   // GlowMaterial (lamp heads, windows) from the chain glbs: emissive at dusk
let hasGlow = false;
// d31: point + game heading at arc length s along polyline P (cum = running lengths)
function at(P: number[][], cum: number[], s: number): [number, number, number] {
  let k = 1; while (k < cum.length - 1 && cum[k] < s) k++;
  const a = P[k - 1], b = P[k], f = (s - cum[k - 1]) / Math.max(1e-6, cum[k] - cum[k - 1]);
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, Math.atan2(b[1] - a[1], b[0] - a[0])];
}
// d31: his loading reveal - every island first shows as plain clay, then colour + texture sweeps across it from its west end, island by island
const FILL = [0, 1, 2, 3, 4, 5].map(() => ({ r: { value: -5 }, o: { value: new THREE.Vector2() }, t0: 1e12 }));
const CLAY = new THREE.Color('#e9dccb');
function fillWrap(m: THREE.MeshStandardMaterial, n: number) {
  const prev = m.onBeforeCompile, F = FILL[n], isl = WORLD.islands[n];
  F.o.value.set(isl.c[0] - isl.plinth[0], -isl.c[1]);
  m.onBeforeCompile = (sh: any, r: any) => {
    prev?.call(m, sh, r);
    sh.uniforms.uFillR = F.r; sh.uniforms.uFillO = F.o; sh.uniforms.uClay = { value: CLAY };
    sh.vertexShader = 'varying vec3 vFillW;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  vFillW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = 'uniform float uFillR; uniform vec2 uFillO; uniform vec3 uClay; varying vec3 vFillW;\n' + sh.fragmentShader
      .replace('#include <color_fragment>', '#include <color_fragment>\n  float dFill = smoothstep(uFillR - 3.0, uFillR, length(vFillW.xz - uFillO));\n  diffuseColor.rgb = mix(diffuseColor.rgb, uClay, dFill);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance *= 1.0 - dFill;');
  };
  m.needsUpdate = true;
}
function FillDriver() {
  useFrame(() => { const t = performance.now(); for (const F of FILL) { if (F.t0 > 1e11) continue; const k = Math.min(1, Math.max(0, (t - F.t0) / 1700)); F.r.value = -5 + k * k * (3 - 2 * k) * 70; } });
  return null;
}
// 1 Jan: the street light in front of Minh Hien's house is baked into static_brands, so drop its triangles (all 3 corners inside its box) at load
function noLamp(scene: THREE.Object3D) {
  scene.updateMatrixWorld(true); const v = new THREE.Vector3(), [lx, ly] = NO_LAMP;
  scene.traverse((m: any) => {
    if (!m.isMesh || !m.geometry.index || m.userData.noLamp) return; m.userData.noLamp = true;
    const p = m.geometry.attributes.position, ins = new Uint8Array(p.count), I = m.geometry.index.array, keep: number[] = [];
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); ins[i] = Math.abs(v.x - lx) < 0.65 && Math.abs(-v.z - ly) < 0.33 && v.y > 1 && v.y < 4 ? 1 : 0; }
    for (let t = 0; t < I.length; t += 3) if (!(ins[I[t]] && ins[I[t + 1]] && ins[I[t + 2]])) keep.push(I[t], I[t + 1], I[t + 2]);
    if (keep.length < I.length) m.geometry.setIndex(keep);
  });
}
const MATS: Map<string, THREE.MeshStandardMaterial>[] = [];
function IslandModel({ n }: { n: number }) {
  const g = useGLTF(WORLD.islands[n].glb, false, true);
  useMemo(() => { if (WORLD.islands[n].id === 'brands') noLamp(g.scene); }, [g]);
  useMemo(() => g.scene.traverse((o: any) => {
    if (!o.isMesh || o.userData.done) return; o.userData.done = true;
    const old = o.material, st = o.name.startsWith('static') || !!o.parent?.name.startsWith('static');   // multi-primitive glb meshes are children of the static_* group
    const gm = old.name === 'GlowMaterial', tx = !gm && old.name.startsWith('taxi_gloss'), tr = o.name.startsWith('trees'), live = /^(pp_|taxi_)/.test(o.name) || /^(pp_|taxi_)/.test(o.parent?.name || '');   // people + cabs (drivers) are own nodes: never cut, drawn over halos
    // perf: one material per look per island (was one per mesh: 75 materials, a uniform upload on every draw); fill uniforms stay per island
    const key = [gm, tx, tr, st, live, old.map ? old.map.uuid : old.color.getHexString()].join('|'), mats = MATS[n] || (MATS[n] = new Map());
    o.castShadow = o.receiveShadow = true;
    if (gm) o.castShadow = false;
    if (o.name.startsWith('boat')) o.visible = false;   // no sea to float on any more
    let m = mats.get(key);
    if (!m) {
      m = new THREE.MeshStandardMaterial({ map: old.map || null, color: old.map ? '#ffffff' : old.color, vertexColors: true, roughness: 0.9, metalness: 0 });
      if (gm) { hasGlow = true; m.emissive = new THREE.Color('#ffffff'); m.emissiveIntensity = 0; m.onBeforeCompile = (sh: any) => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance *= vColor.rgb * vec3(1.0, 0.97, 0.9) * mix(1.0, 2.6, step(vColor.b, 0.1) * step(0.55, vColor.r)) * mix(1.0, 0.75, step(0.86, min(vColor.r, min(vColor.g, vColor.b))));'); }; GLOWS.push(m); }
      else if (tx) { m.roughness = 0.35; m.metalness = 0.1; }   // f1: taxi body catches the sun
      else if (tr) sway(m); else if (st && !WORLD.colliders.length) glow(m);   // stage-1 glb: no GlowMaterial, guess windows from COLOR_0
      if (st || tr) cutout(m);   // all scenery; the ground is safe via the feet test in cut.ts
      fillWrap(m, n);
      mats.set(key, m);
    }
    o.material = m;
    if (live) overHalo(o);
    if (old !== m) old.dispose();
  }), [g]);
  useEffect(() => { FILL[n].t0 = performance.now() + 200 + (n === WORLD.start ? 0 : 450 * n); }, [n]);
  // d31: town people are own nodes (pp_sit_N / pp_stand_N, origin at the feet): a slow breath, a little sway and now and then a look around, each out of step
  const ppl = useMemo(() => { const l: { o: THREE.Object3D; ry: number; sy: number; sit: boolean; ph: number }[] = [];
    g.scene.traverse((o: any) => { if (/^pp_(sit|stand)_\d+$/.test(o.name)) l.push({ o, ry: o.rotation.y, sy: o.scale.y, sit: o.name.startsWith('pp_sit'), ph: (+o.name.split('_')[2] * 2.399) % 6.283 }); }); return l; }, [g]);
  // d31: taxis drive slowly up and down their kerb lane (island.json taxis[].lane), turn round at each end, wait for the hero
  // d31: taxis drive their lane (island.json taxis[].lane = polyline [[x,y],..], loop: true for a road loop): ease off at corners and lane ends, stop for the hero
  const cabs = useMemo(() => { const l: any[] = []; g.scene.traverse((o: any) => { const d = (WORLD.taxis || []).find((t: any) => t.name === o.name); if (!d || !d.lane || d.lane.length < 2) return;
    if (!d.loop) return;   // d31: only cabs on a real road loop drive; kerbside cabs stay parked
    const P: number[][] = [...d.lane, d.lane[0]], cum = [0]; for (let k = 1; k < P.length; k++) cum.push(cum[k - 1] + Math.hypot(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]));
    const L = cum[cum.length - 1]; if (L < 3) return;
    let s0 = 0, bd = 1e9; for (let k = 0; k < 200; k++) { const q = at(P, cum, L * k / 200); const dd = Math.hypot(q[0] - d.x, q[1] - d.y); if (dd < bd) { bd = dd; s0 = L * k / 200; } }
    l.push({ o, P, cum, L, loop: !!d.loop, s: s0, dir: 1, wait: 0, v: 0, rz: d.rz || 0, yaw: 0, y0: o.position.y }); }); return l; }, [g]);
  useEffect(() => { const w = window as any; w.__dbg = w.__dbg || { cabs: [] }; w.__dbg.cabs.push(...cabs); }, [cabs]);
  useEffect(() => freeze(g.scene, new Set([...cabs.map(c => c.o), ...ppl.map(p => p.o)])), [g, cabs, ppl]);   // taxis + people keep moving
  // perf: an island far from the hero's one casts no shadow (checked when the hero changes island, not every frame)
  const casters = useMemo(() => { const l: THREE.Object3D[] = []; g.scene.traverse((o: any) => { if (o.isMesh && o.castShadow) l.push(o); }); return l; }, [g]);
  const shIsl = useRef(-1);
  useFrame(() => {
    if (shIsl.current === G.island) return; shIsl.current = G.island;
    const a = WORLD.islands[n], b = WORLD.islands[G.island]; if (!b) return;
    const near = Math.abs(a.c[0] - b.c[0]) - a.plinth[0] < 45 && Math.abs(a.c[1] - b.c[1]) - a.plinth[1] < 35;   // shadow box +-32 x +-22 around the hero + slack for the slanted sun
    for (const o of casters) o.castShadow = near;
  });
  useFrame((_, dt) => {
    for (const c of cabs) {
      const p = at(c.P, c.cum, c.s), ahead = at(c.P, c.cum, c.loop ? (c.s + 3 * c.dir + c.L) % c.L : THREE.MathUtils.clamp(c.s + 3 * c.dir, 0, c.L));
      const block = Math.hypot(G.hero.x - (p[0] + ahead[0]) / 2, G.hero.y - (p[1] + ahead[1]) / 2) < 2.6, turn = Math.abs(Math.atan2(Math.sin(ahead[2] - p[2]), Math.cos(ahead[2] - p[2])));
      if (c.wait > 0) { c.wait -= dt; c.v = 0; }
      else {
        const end = c.loop ? 99 : c.dir > 0 ? c.L - c.s : c.s, want = block ? 0 : Math.min(4.2 - 2.6 * Math.min(1, turn / 1.2), end * 0.9 + 0.3);
        c.v += (want - c.v) * Math.min(1, dt * 2.2); c.s += c.v * c.dir * dt;
        if (c.loop) c.s = (c.s + c.L) % c.L; else { c.s = THREE.MathUtils.clamp(c.s, 0, c.L); if (end < 0.05 && !block) { c.dir = -c.dir; c.wait = 2.5; } }
      }
      const yaw = (c.dir > 0 ? p[2] : p[2] + Math.PI) - c.rz;   // mesh is baked facing game angle rz (its +X)
      c.yaw += Math.atan2(Math.sin(yaw - c.yaw), Math.cos(yaw - c.yaw)) * Math.min(1, dt * (c.wait > 0 ? 1.6 : 5));
      c.o.position.set(p[0], c.y0, -p[1]); c.o.rotation.y = c.yaw;
    }
  });
  useFrame(({ clock }) => {
    const t = clock.elapsedTime;
    for (const p of ppl) {
      const look = Math.sin(t * 0.23 + p.ph) * Math.sin(t * 0.11 + p.ph * 1.7);   // slow, uneven head-and-shoulders turn
      p.o.rotation.y = p.ry + (p.sit ? 0.16 : 0.32) * look + 0.035 * Math.sin(t * 0.9 + p.ph);
      p.o.rotation.z = (p.sit ? 0.025 : 0.018) * Math.sin(t * 0.7 + p.ph);   // weight shift
      p.o.scale.y = p.sy * (1 + 0.012 * Math.sin(t * 1.6 + p.ph));   // breath
    }
  });
  useEffect(() => { useUI.getState().set({ loaded: useUI.getState().loaded + 1 }); }, []);
  return <primitive object={g.scene} onPointerMove={(e: any) => { G.hov = placeAt(e.point.x, -e.point.z); }} onPointerOut={() => { G.hov = -1; }} onClick={(e: any) => {
    e.stopPropagation(); if (e.delta > 8) return;
    const x = e.point.x, y = -e.point.z;
    if (!onFloor(x, y) || !walkTo(x, y)) toast("Can't walk there. Try the paving.");
  }} />;
}

// ---------------------------------------------------------------- lamp halos (video tip 4: bloom on lit parts): one instanced additive quad per lantern, no post pass, so phones keep 60 fps
function Halos() {
  const L: number[][] = (WORLD as any).lamps || [];
  const ref = useRef<THREE.InstancedMesh>(null!), { camera } = useThree();
  const mat = useMemo(() => {
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
    const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,214,150,1)'); g.addColorStop(0.25, 'rgba(255,190,120,0.55)'); g.addColorStop(1, 'rgba(255,170,90,0)');
    x.fillStyle = g; x.fillRect(0, 0, 64, 64);
    return new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 });
  }, []);
  const tmp = useMemo(() => ({ m: new THREE.Matrix4(), p: new THREE.Vector3(), s: new THREE.Vector3(1, 1, 1), q: new THREE.Quaternion() }), []);
  useFrame(() => {
    if (!ref.current) return;
    if (!tmp.q.equals(camera.quaternion)) {   // billboard each lantern quad toward the (ortho) camera; only when the view turns
      tmp.q.copy(camera.quaternion);
      L.forEach((p, i) => ref.current.setMatrixAt(i, tmp.m.compose(tmp.p.set(...T(p[0], p[1], p[2])), tmp.q, tmp.s))); ref.current.instanceMatrix.needsUpdate = true;
    }
    mat.opacity = 0.35 + 0.5 * THREE.MathUtils.smoothstep(uDusk.value, 0.2, 0.85); });
  if (!L.length) return null;
  return <instancedMesh ref={ref} args={[undefined, undefined, L.length]} material={mat} frustumCulled={false} renderOrder={5}><planeGeometry args={[1.5, 1.5]} /></instancedMesh>;
}


// ---------------------------------------------------------------- d31: his evening ambience - warm light pools under every lamp + string lights between lamps (one instanced draw each, no post pass)
function glowTex(a: string, b: string) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d')!;
  const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, a); g.addColorStop(0.35, b); g.addColorStop(1, 'rgba(255,170,90,0)');
  x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c);
}
const groundZ = (x: number, y: number) => { let best = WORLD.islands[0], bd = 1e9; for (const i of WORLD.islands) { const d = Math.hypot(x - i.c[0], y - i.c[1]); if (d < bd) { bd = d; best = i; } } return best.top; };
function Pools() {
  const L: number[][] = ((WORLD as any).lamps || []).filter((l: number[]) => l[2] < 5), ref = useRef<THREE.InstancedMesh>(null!);   // not the 12 m lighthouse
  const mat = useMemo(() => new THREE.MeshBasicMaterial({ map: glowTex('rgba(255,200,130,0.9)', 'rgba(255,185,110,0.45)'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0, polygonOffset: true, polygonOffsetFactor: -2 }), []);
  useEffect(() => {
    if (!ref.current) return; const m = new THREE.Matrix4(), q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0)), v = new THREE.Vector3(), sc = new THREE.Vector3(1, 1, 1);
    L.forEach((p, i) => ref.current.setMatrixAt(i, m.compose(v.set(...T(p[0], p[1], groundZ(p[0], p[1]) + 0.05)), q, sc))); ref.current.instanceMatrix.needsUpdate = true;
  }, [L]);
  useFrame(() => { mat.opacity = 0.22 + 0.3 * THREE.MathUtils.smoothstep(uDusk.value, 0.2, 0.9); });
  if (!L.length) return null;
  return <instancedMesh ref={ref} args={[undefined, undefined, L.length]} material={mat} frustumCulled={false} renderOrder={4}><planeGeometry args={[5.5, 5.5]} /></instancedMesh>;
}
function Strings() {
  const { bulbs, wires } = useMemo(() => {
    const L: number[][] = ((WORLD as any).lamps || []).filter((l: number[]) => l[2] < 5), used = new Set<number>(), per: Record<number, number> = {}, bulbs: number[][] = [], wires: number[] = [];
    const isl = (p: number[]) => WORLD.islands.reduce((b: number, i: any, n: number) => Math.hypot(p[0] - i.c[0], p[1] - i.c[1]) < Math.hypot(p[0] - WORLD.islands[b].c[0], p[1] - WORLD.islands[b].c[1]) ? n : b, 0);
    const pairs: [number, number, number][] = [];
    L.forEach((a, i) => L.forEach((b, j) => { if (j <= i || isl(a) !== isl(b)) return; const d = Math.hypot(a[0] - b[0], a[1] - b[1]), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
      if (Math.hypot(mx - 35.4, my + 7.4) < 5) return;   // d31: keep Minh Hien's shop sign clear
      if (d > 4 && d < 11) pairs.push([d, i, j]); }));
    pairs.sort((a, b) => a[0] - b[0]);
    for (const [d, i, j] of pairs) {
      const n = isl(L[i]); if (used.has(i) || used.has(j) || (per[n] || 0) >= 2) continue; used.add(i); used.add(j); per[n] = (per[n] || 0) + 1;
      const g = groundZ(L[i][0], L[i][1]), a = [L[i][0], L[i][1], g + 3.7], b = [L[j][0], L[j][1], g + 3.7], N = Math.round(d * 1.6), sag = 0.45;   // masts 3.7 m: the sag stays > 3.2 m, over the hero's head
      for (const m of [a, b]) wires.push(...T(m[0], m[1], g), ...T(m[0], m[1], m[2] + 0.05));
      let prev: number[] | null = null;
      for (let k = 0; k <= N; k++) { const t = k / N, z = a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t), p = T(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z);
        if (k > 0 && k < N) bulbs.push(p); if (prev) wires.push(...prev, ...p); prev = p; }
    }
    return { bulbs, wires: new Float32Array(wires) };
  }, []);
  const halo = useMemo(() => new THREE.PointsMaterial({ map: glowTex('rgba(255,236,190,1)', 'rgba(255,200,120,0.5)'), size: 0.9, sizeAttenuation: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.5 }), []);
  const pts = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(bulbs.flat(), 3)); return g; }, [bulbs]);
  const wire = useMemo(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(wires, 3)); return g; }, [wires]);
  useFrame(() => { halo.opacity = 0.75 + 0.25 * THREE.MathUtils.smoothstep(uDusk.value, 0.2, 0.9); });
  if (!bulbs.length) return null;
  return <>
    <lineSegments geometry={wire}><lineBasicMaterial color="#3a2f28" /></lineSegments>
    <Instances limit={bulbs.length}><sphereGeometry args={[0.085, 8, 6]} /><meshBasicMaterial color={[3.2, 2.6, 1.6]} toneMapped={false} />
      {bulbs.map((p, k) => <Instance key={k} position={p as any} />)}</Instances>
    <points geometry={pts} material={halo} renderOrder={6} />
  </>;
}


// ---------------------------------------------------------------- d31: his place banners - rooftop signs on the front edge, slab boards + neon script (fonts: OFL, Latin subset ~15-27 KB)
const FONT = { slab: '/city-src/island/assets/fonts/AlfaSlabOne.woff', neon: '/city-src/island/assets/fonts/Pacifico.woff' };
const BANNERS: Record<string, { t: string; f: 'slab' | 'neon'; bg?: string; fg: string; dx?: number }> = {
  my_studio: { t: 'My Studio', f: 'neon', fg: '#ffd37a' }, home: { t: 'HOME', f: 'slab', bg: '#b8413a', fg: '#fff4e2' },
  my_work: { t: 'MY WORK', f: 'slab', bg: '#22594f', fg: '#ffe7b0' }, how_i_work: { t: 'How I Work', f: 'neon', fg: '#ff9d7a' },
  travel: { t: 'TRAVEL', f: 'slab', bg: '#2f4a7a', fg: '#fff4e2' }, say_hello: { t: 'Say Hello!', f: 'neon', fg: '#ffd37a' },
  minh_hien: { t: "MINH HIEN'S", f: 'slab', bg: '#b8413a', fg: '#fff4e2', dx: 0.55 },   // dx: clear of the Vietnam flag on the west parapet   // d31: board, not thin neon (the neon was unreadable)
};
function Banners() {
  const places = (WORLD as any).places || {};
  return <>{Object.entries(BANNERS).map(([id, b]) => {
    const p = places[id]; if (!p) return null;
    const w = Math.max(3.2, Math.min(p.w * 0.82, 6.4)), neon = b.f === 'neon', fs = neon ? Math.min(1.15, w / (b.t.length * 0.5)) : Math.min(0.95, w / (b.t.length * 0.72));
    return <group key={id} ref={freeze} position={T(p.x + (b.dx || 0), p.y - p.d / 2 + 0.45, p.z + p.h + 0.72)}>
      {!neon && <RoundedBox args={[w, 1.25, 0.16]} radius={0.06} smoothness={2} castShadow><meshStandardMaterial color={b.bg} roughness={0.7} /></RoundedBox>}
      {neon && <mesh position={[0, -0.05, -0.04]}><boxGeometry args={[w * 0.92, 0.06, 0.06]} /><meshStandardMaterial color="#3a2f28" /></mesh>}
      <Text font={FONT[b.f]} fontSize={fs} anchorX="center" anchorY="middle" position={[0, neon ? 0.12 : 0.02, 0.1]} outlineWidth={neon ? fs * 0.06 : 0} outlineColor={b.fg} outlineOpacity={0.35} outlineBlur={neon ? fs * 0.25 : 0}>
        {b.t}<meshBasicMaterial color={neon ? new THREE.Color(b.fg).multiplyScalar(1.5) : b.fg} toneMapped={false} />
      </Text>
    </group>;
  })}</>;
}


// ---------------------------------------------------------------- d31: real bloom like his (lamps, bulbs, lit windows glow and spill). HDR half-float chain, threshold above sunlit paving so only emissive parts bloom; half-res bloom keeps phones smooth
const BLOOM_OFF = new URLSearchParams(location.search).get('bloom') === '0';
// perf: the canvas has antialias off when this runs (the composer only draws one full-screen quad to it), so the RT's MSAA is the only AA;
// the CSS colour grade (saturate 1.08, contrast 1.04, sepia 0.05) is folded into the output pass instead of a compositor filter on the canvas
const GRADE = `
  vec3 g = clamp(mat3(1.06296, -0.01704, -0.01704, -0.05720, 1.02280, -0.05720, -0.00576, -0.00576, 1.07424) * gl_FragColor.rgb, 0.0, 1.0);
  g = clamp(g * 1.04 - 0.02 * gl_FragColor.a, 0.0, 1.0);
  gl_FragColor.rgb = mat3(0.96965, 0.01745, 0.01360, 0.03845, 0.98430, 0.02670, 0.00945, 0.00840, 0.95655) * g;
}`;
function Bloom({ on }: { on: boolean }) {
  const { gl, scene, camera, size } = useThree();
  const comp = useMemo(() => {
    const rt = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 });
    const c = new EffectComposer(gl, rt); c.addPass(new RenderPass(scene, camera));
    const b = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.3, 0.25, 1.25), o = new OutputPass();
    o.material.fragmentShader = o.material.fragmentShader.replace(/\}\s*$/, GRADE);
    c.addPass(b); c.addPass(o);
    return { c, b };
  }, [gl, scene, camera]);
  useEffect(() => { const pr = gl.getPixelRatio(); comp.c.setPixelRatio(pr); comp.c.setSize(size.width, size.height); }, [comp, size, gl, gl.getPixelRatio()]);
  useFrame(() => { comp.b.enabled = on; comp.b.strength = 0.16 + 0.14 * uDusk.value; comp.c.render(); }, 1);   // d31: softer, so things around lights stay readable
  return null;
}


// d31: floating dust motes (his air sparkle): 260 soft warm points drifting in a box that follows the hero, wrap at the edges; one draw call
function Dust() {
  const N = 260, B = [36, 9, 26];
  const mat = useMemo(() => {
    const mat = new THREE.PointsMaterial({ map: glowTex('rgba(255,240,210,1)', 'rgba(255,220,170,0.35)'), size: 0.16, sizeAttenuation: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.5 });
    // perf: the drift used to be integrated in JS for 260 points every frame + a buffer upload; this is the same motion in closed form
    mat.onBeforeCompile = sh => {
      sh.uniforms.uTime = uTime;
      sh.vertexShader = 'uniform float uTime;\nattribute float aSeed;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      transformed.x = mod(position.x + 0.12 * uTime - 0.26667 * cos(0.3 * uTime + aSeed) + ${B[0] / 2}.0, ${B[0]}.0) - ${B[0] / 2}.0;
      transformed.y -= 0.083333 * cos(0.6 * uTime + aSeed); transformed.z += 0.15 * sin(0.4 * uTime + aSeed);`);
    };
    return mat;
  }, []);
  const geo = useMemo(() => {
    const p = new Float32Array(N * 3), seed = new Float32Array(N);
    for (let i = 0; i < N; i++) { p[i * 3] = (Math.random() - 0.5) * B[0]; p[i * 3 + 1] = Math.random() * B[1]; p[i * 3 + 2] = (Math.random() - 0.5) * B[2]; seed[i] = Math.random() * 6.28; }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(p, 3)); geo.setAttribute('aSeed', new THREE.BufferAttribute(seed, 1));
    return geo;
  }, []);
  const ref = useRef<THREE.Points>(null!);
  useFrame(() => {
    ref.current.position.set(G.hero.x, WORLD.islands[0].top + 0.3, -G.hero.y);
    mat.opacity = 0.32 + 0.3 * uDusk.value;
  });
  return <points ref={ref} geometry={geo} material={mat} frustumCulled={false} renderOrder={7} />;
}

// ---------------------------------------------------------------- vada-cart steam (his NYC street steam): 10 soft puffs rise 1.2-1.8 m and fade, one instanced draw, 80 tris each, no post pass
function Steam() {
  const s = (WORLD as any).spots?.steam as number[] | undefined, N = 10, ref = useRef<THREE.InstancedMesh>(null!);
  const { mat, fade, seeds, o } = useMemo(() => {
    const fade = new THREE.InstancedBufferAttribute(new Float32Array(N), 1);
    const mat = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 1, transparent: true, depthWrite: false });
    mat.onBeforeCompile = sh => {   // per-puff opacity from aFade (instanced meshes share one material)
      sh.vertexShader = 'attribute float aFade;\nvarying float vFade;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvFade = aFade;');
      sh.fragmentShader = 'varying float vFade;\n' + sh.fragmentShader.replace('#include <dithering_fragment>', '#include <dithering_fragment>\ngl_FragColor.a *= vFade;');
    };
    const seeds = Array.from({ length: N }, (_, i) => ({ ph: i / N, rise: 1.2 + 0.6 * ((i * 7) % N) / N, dx: Math.sin(i * 2.4) * 0.12, dy: Math.cos(i * 2.4) * 0.12 }));
    return { mat, fade, seeds, o: new THREE.Object3D() };
  }, []);
  useFrame(({ clock }) => {
    const m = ref.current; if (!m || !s) return;
    if (!m.geometry.attributes.aFade) m.geometry.setAttribute('aFade', fade);
    const z0 = WORLD.islands[0].top + 1.0;   // just above the kadhai
    seeds.forEach((p, i) => {
      const k = (clock.elapsedTime / 3.2 + p.ph) % 1;   // 3.2 s life, staggered
      o.position.set(...T(s[0] + p.dx + 0.25 * k * k, s[1] + p.dy, z0 + p.rise * k)); o.scale.setScalar(0.1 + 0.16 * k); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
      fade.setX(i, 0.75 * THREE.MathUtils.smoothstep(k, 0, 0.15) * (1 - k));
    });
    m.instanceMatrix.needsUpdate = true; fade.needsUpdate = true;
  });
  if (!s) return null;
  return <instancedMesh ref={ref} args={[undefined, undefined, N]} material={mat} frustumCulled={false} renderOrder={4}><icosahedronGeometry args={[1, 2]} /></instancedMesh>;
}

// ---------------------------------------------------------------- colliders from island.json (Rapier, fixed boxes)
function Colliders() {
  const top = WORLD.islands[0].top;
  if (WORLD.colliders.length) return <RigidBody type="fixed" colliders={false}>
    {WORLD.colliders.filter(c => !isPost(c)).map((c, k) => <CuboidCollider key={k} args={[c[3], c[5], c[4]]} position={T(c[0], c[1], c[2])} rotation={[0, c[6] || 0, 0]} />)}
  </RigidBody>;
  return <RigidBody type="fixed" colliders={false}>
    {Object.values<any>(WORLD.places).map((b, k) => <CuboidCollider key={k} args={[b.w / 2 + 0.1, b.h / 2, b.d / 2 + 0.1]} position={T(b.x, b.y, top + b.h / 2)} />)}
    {WORLD.trees.map((t, k) => <CuboidCollider key={'t' + k} args={[0.3, 1.2, 0.3]} position={T(t[0], t[1], top + 1.2)} />)}
  </RigidBody>;
}

function Lamps() {
  const pts = useMemo(() => {
    const p: [number, number, number][] = [];
    for (const i of WORLD.islands) for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) p.push(T(i.c[0] + sx * (i.plinth[0] - 2.2), i.c[1] + sy * (i.plinth[1] - 2.2), i.top));
    return p;
  }, []);
  const head = useRef<THREE.MeshStandardMaterial>(null!);
  useFrame(() => { if (!head.current) return; head.current.emissiveIntensity = 0.15 + uDusk.value * 3; });
  if (WORLD.colliders.length) return null;   // the chain glbs carry their own lamps (GlowMaterial)
  return <>
    <Instances castShadow><cylinderGeometry args={[0.07, 0.09, 2.6, 8]} /><meshStandardMaterial color="#3d3a37" roughness={0.6} />
      {pts.map((p, k) => <Instance key={k} position={[p[0], p[1] + 1.3, p[2]]} />)}</Instances>
    <Instances><sphereGeometry args={[0.24, 16, 10]} /><meshStandardMaterial ref={head} color="#fff1d6" emissive="#ffc778" roughness={0.4} />
      {pts.map((p, k) => <Instance key={k} position={[p[0], p[1] + 2.7, p[2]]} />)}</Instances>
  </>;
}

// ---------------------------------------------------------------- scene -> overlay: heroXY (screen px above the head) + prox (door / dog), 10 Hz
const LOVES = ['starbucks', 'nike', 'mcdonalds'];
function Probe() {
  const cam = useThree(s => s.camera), size = useThree(s => s.size), v = useMemo(() => new THREE.Vector3(), []), last = useRef(0);
  useFrame(() => {
    const now = performance.now(); if (now - last.current < 100) return; last.current = now;
    const ui = useUI.getState(), h = G.hero; if (ui.phase === 'loading') return;
    v.set(h.x, h.z + 2.1, -h.y).project(cam);
    const xy: [number, number] = [Math.round((v.x + 1) / 2 * size.width), Math.round((1 - v.y) / 2 * size.height)], o = ui.heroXY;
    if (!o || Math.abs(o[0] - xy[0]) + Math.abs(o[1] - xy[1]) > 2) ui.set({ heroXY: xy });
    let best: any = null, bd = G.view === 'hero' ? 2.6 : -1;   // dog distance - 1: its collider keeps you ~1 m further off; world view: no pill (camera is on other islands)
    const DG = (G as any).dog || WORLD.dog, dd = Math.hypot(h.x - DG[0], h.y - DG[1]) - 0.4; if (dd < bd) { bd = dd; best = { id: 'dog', verb: 'Pet the dog' }; } const d2 = Math.hypot(h.x - 36.6, h.y + 7.9) - 0.3; if (d2 < bd) { bd = d2; best = { id: 'dog2', verb: 'Pet her dog' }; }
    for (const p of PLACES()) { const d = Math.hypot(h.x - p.door[0], h.y - p.door[1]); if (d < bd) { bd = d; best = { id: p.id, verb: p.id === 'minh-hien' ? 'Say hello to Minh Hien' : ui.content?.sections?.['order-' + p.id] ? 'See my order' : LOVES.includes(p.id) ? 'Read the postcard' : 'Open ' + p.name }; } }
    if ((best && best.id) !== (ui.prox && ui.prox.id)) ui.set({ prox: best });
  });
  return null;
}
// ---------------------------------------------------------------- pins over places (hover lift, tap -> travel + card)
function Pins() {
  if (useUI((s: any) => s.phase === 'loading')) return null;   // d31: his loading shows the clay chain only
  return <>{PLACES().map((p: any) => <Pin key={p.id} p={p} />)}</>;
}
const PIN_ICON: Record<string, string> = { 'my-studio': 'layout', 'my-work': 'layers', 'say-hello': 'mail', travel: 'passport', 'minh-hien': 'pin' };
const PV = new THREE.Vector3(), PIN_OUT = new WeakMap<object, [number, number]>();
// perf: drei Html already writes one transform per pin per frame; the bob rides in it (was a 2nd style write on the button), and a pin
// that stays off screen keeps its last value, so drei writes nothing for it (the first off-screen frame still writes the true spot)
function pos(o: THREE.Object3D, cam: THREE.Camera, sz: { width: number; height: number }): [number, number] {
  PV.setFromMatrixPosition(o.matrixWorld).project(cam);
  const x = (PV.x + 1) * sz.width / 2, y = (1 - PV.y) * sz.height / 2, last = PIN_OUT.get(o);
  if (x < -160 || x > sz.width + 160 || y < -160 || y > sz.height + 160) { if (last) return last; PIN_OUT.set(o, [x, y]); return [x, y]; }
  PIN_OUT.delete(o);
  return [x, RM.matches ? y : y - 3.5 + 3.5 * Math.cos(performance.now() * 0.002244)];
}
function Pin({ p }: { p: any }) {
  // d31: his pins = a small square badge that floats (bob) and grows as you walk up to the door
  const el = useRef<HTMLButtonElement>(null!), k = useRef(0), [hov, setHov] = useState(false), pin = p.box.pin || [p.xy[0], p.xy[1], (p.box.z ?? WORLD.islands[0].top) + p.box.h + 1.6];
  useFrame((_, dt) => {
    const h = G.hero, d = Math.hypot(h.x - p.door[0], h.y - p.door[1]), want = hov || (G.view === 'hero' && d < 7) ? 1 : 0;
    const n = k.current + (want - k.current) * Math.min(1, dt * 6); if (Math.abs(n - k.current) < 0.002) return;
    k.current = n; el.current?.style.setProperty('--k', n.toFixed(3));
  });
  const go = (e?: any) => { e?.stopPropagation(); A.play('pin'); openPlace(p.id); }, card = LOVES.includes(p.id);
  return <group position={T(pin[0], pin[1], pin[2])}>
    <Html center zIndexRange={[2, 0]} calculatePosition={pos}>
      <button type="button" ref={el} className={'pin3' + (card ? '' : ' pin3--work')} aria-label={(card ? 'Read the postcard: ' : 'Open ') + p.name} onClick={go}
        onPointerOver={() => { setHov(true); G.hov = placeAt(p.box.x ?? p.xy[0], p.box.y ?? p.xy[1]); }} onPointerOut={() => { setHov(false); G.hov = -1; }}>
        <Ico k={card ? 'stamp' : PIN_ICON[p.id] || 'door'} size={18} /><span className="pin3__t">{p.name}</span>
      </button>
    </Html>
  </group>;
}
// perf: chips are only shown while loading / in world view; hidden (or off screen) they keep their last spot, so drei writes no transform
const CHIP_AT = new WeakMap<object, [number, number]>();
function chipPos(o: THREE.Object3D, cam: THREE.Camera, sz: { width: number; height: number }): [number, number] {
  const last = CHIP_AT.get(o);
  if (last && G.view !== 'world' && useUI.getState().phase !== 'loading') return last;
  PV.setFromMatrixPosition(o.matrixWorld).project(cam);
  const x = (PV.x + 1) * sz.width / 2, y = (1 - PV.y) * sz.height / 2;
  if (last && (x < -160 || x > sz.width + 160 || y < -160 || y > sz.height + 160) && (last[0] < -160 || last[0] > sz.width + 160 || last[1] < -160 || last[1] > sz.height + 160)) return last;
  const v: [number, number] = [x, y]; CHIP_AT.set(o, v); return v;
}
function Chips() {
  const show = useUI((s: any) => s.phase === 'loading') || G.view === 'world';
  return <>{WORLD.islands.map((i, n) => <Html key={n} center position={T(i.c[0], i.c[1] - i.plinth[1] - 3, 0)} zIndexRange={[4, 0]} calculatePosition={chipPos}>
    <span className={'isl-chip' + (show ? ' is-on' : '')}>{i.name}</span></Html>)}</>;
}

// ---------------------------------------------------------------- camera: the reference's rig (read from its bundle 29 Dec): ORTHOGRAPHIC, fixed angle, never turns.
// zoom = px per metre: hero view min(H/13, W/11), max x1.9, min = whole chain fits (phones: footprint x1.1 of the width).
// Drag PANS 1:1 under the finger (threshold 5 px mouse / 10 px touch), release within 80 ms flings (cap 40 m/s, decay e^-5t);
// once the hero moves (> 0.3 m/s) and 1.2 s after the last pan, the pan eases back (e^-2.5t). Follow pan rate 6, zoom 9, ground height 5,
// glides approach at rate 4. View direction: island.json camera.dir (our chain runs upper-left -> lower-right).
const DIR = new THREE.Vector3(0, Math.sin(0.86), Math.cos(0.86));
// the reference's chain runs along world X and its camera sits at (1, 1.15, 1): 45 deg off the chain axis, 39 deg up.
// Same geometry for ours: take our chain axis (first -> last island) and put the camera 45 deg off it, on island.json camera.dir's side.
let dirDone = false;
const camDir = () => {
  if (dirDone || !WORLD) return DIR; dirDone = true;
  const a = WORLD.islands[0].c, b = WORLD.islands[WORLD.islands.length - 1].c, cx = b[0] - a[0], cz = -(b[1] - a[1]), L = Math.hypot(cx, cz) || 1;
  const ax = cx / L, az = cz / L, d = WORLD.cam ? T(WORLD.cam[0], WORLD.cam[1], WORLD.cam[2]) : [0, 1, 1];
  const c = Math.SQRT1_2, o1 = [ax * c - az * c, ax * c + az * c], o2 = [ax * c + az * c, -ax * c + az * c];
  const h = (o1[0] * d[0] + o1[1] * d[2]) >= (o2[0] * d[0] + o2[1] * d[2]) ? o1 : o2;
  DIR.set(h[0], 1.15 / Math.SQRT2, h[1]).normalize(); return DIR;
};
const CAM_D = 200;   // ortho: distance only has to clear the whole chain
const ease = (t: number) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
type Ax = { R: THREE.Vector3; U: THREE.Vector3; up: THREE.Vector3 };
const AX: Ax = { R: new THREE.Vector3(), U: new THREE.Vector3(), up: new THREE.Vector3() };
function axes() {   // R = screen right on the ground, U = ground direction that moves up the screen (scaled so 1 m of U = 1 m of screen)
  const d = camDir(); AX.R.set(d.z, 0, -d.x).normalize();
  AX.up.crossVectors(d, AX.R).normalize().negate(); if (AX.up.y < 0) AX.up.negate();
  AX.U.set(-d.x, 0, -d.z).normalize(); AX.U.multiplyScalar(1 / AX.U.dot(AX.up));
  return AX;
}
// screen-plane extents (metres) of every island block, so the fit is exact for any aspect
function chainSpan() {
  const { R, up } = axes(), v = new THREE.Vector3(); let r0 = 1e9, r1 = -1e9, u0 = 1e9, u1 = -1e9, f0 = 1e9, f1 = -1e9;
  for (const i of WORLD.islands) for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const z of [0, i.top + 14]) {   // 14 m: the tallest landmark (My Studio 13.4 m) stays in the frame
    v.set(...T(i.c[0] + sx * i.plinth[0], i.c[1] + sy * i.plinth[1], z));
    const r = v.dot(R), u = v.dot(up); r0 = Math.min(r0, r); r1 = Math.max(r1, r); u0 = Math.min(u0, u); u1 = Math.max(u1, u);
    if (!z) { f0 = Math.min(f0, r); f1 = Math.max(f1, r); }
  }
  const E = 1.2; return { r0: r0 - E, r1: r1 + E, u0: u0 - E, u1: u1 + E, f0, f1 };
}
export function zoomRange(w: number, h: number) {
  const tall = h > w, s = chainSpan(), base = (tall ? Math.sqrt(w * h) / 16.18 : Math.min(h / 13, w / 11)) / (HS * (tall ? 1.15 : 1.35)) * 1.25,   /* s3: 30 Dec pair his hero read ~1.3x ours on both sizes */   // our cast is drawn HS x real size; hero 47 css px at 390x844 (ref still) and ~42.5 px at 393x667 (user's iPhone Safari video): his phone zoom follows sqrt(area), 16.18 = sqrt(390*844)/(390/11); desk 77 px at 1440x900 (/1.35)
    fit = Math.min(w / (s.r1 - s.r0), h / (s.u1 - s.u0));
  const min = tall ? Math.max(fit, w / (s.f1 - s.f0) * 1.1) : fit;
  return { base, min: Math.min(min, base), max: base * 1.9, fit, s, rc: tall ? (s.f0 + s.f1) / 2 : (s.r0 + s.r1) / 2, uc: (s.u0 + s.u1) / 2 };
}
// a point on the ground (y = h) whose screen position is r right, u up
const fromRU = (r: number, u: number, h: number, out: THREE.Vector3) => {
  const { R, U } = AX; out.copy(R).multiplyScalar(r).addScaledVector(U, u - h * AX.up.y); out.y += h; return out;
};
const RUo = [0, 0];
const RU = (p: THREE.Vector3) => { RUo[0] = p.dot(AX.R); RUo[1] = p.dot(AX.up); return RUo; };
const followPt = () => new THREE.Vector3(...T(G.hero.x, G.hero.y, G.groundZ + 1.2));   // used once per glide, not per frame
export const CAMSTATE = { r: 0, u: 0, h: 1, zoom: 20, zoomT: 20, panR: 0, panU: 0, flingR: 0, flingU: 0, lastPan: -1e9, glide: null as any, dragging: false };
function CameraRig() {
  const cam = useThree(s => s.camera) as THREE.OrthographicCamera, size = useThree(s => s.size), gl = useThree(s => s.gl);
  const S = CAMSTATE, rng = useRef<any>(null), tmp = useMemo(() => new THREE.Vector3(), []), placed = useRef(false);
  useEffect(() => { rng.current = zoomRange(size.width, size.height); }, [size.width, size.height]);
  // drag = pan, wheel / pinch = zoom (the reference's pointer rules)
  useEffect(() => {
    const el = gl.domElement, pts = new Map<number, { x: number; y: number }>(); let start: any = null, moved = false, pinch = 0;
    const vel = { r: 0, u: 0, at: 0 };
    const down = (e: PointerEvent) => {
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); S.flingR = S.flingU = 0;
      if (pts.size === 1) { start = { x: e.clientX, y: e.clientY, type: e.pointerType }; moved = false; vel.r = vel.u = 0; vel.at = e.timeStamp; }
      if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = Math.hypot(a.x - b.x, a.y - b.y); }
    };
    const move = (e: PointerEvent) => {
      const p = pts.get(e.pointerId); if (!p || !start || useUI.getState().phase === 'loading') return;
      if (pts.size === 2) {
        p.x = e.clientX; p.y = e.clientY; const [a, b] = [...pts.values()], d = Math.hypot(a.x - b.x, a.y - b.y);
        if (pinch) { const R = rng.current; S.zoomT = THREE.MathUtils.clamp(S.zoomT * d / pinch, R.min, R.max); } pinch = d; moved = true; return;
      }
      if (!moved) { if (Math.hypot(e.clientX - start.x, e.clientY - start.y) < (start.type === 'mouse' ? 5 : 10)) return; moved = true; S.dragging = true; G.follow = G.view === 'hero'; S.glide = null; }
      const dr = -(e.clientX - p.x) / S.zoom, du = (e.clientY - p.y) / S.zoom; p.x = e.clientX; p.y = e.clientY;
      S.panR += dr; S.panU += du; S.lastPan = performance.now();
      const h = Math.max(e.timeStamp - vel.at, 1) / 1000, k = 1 - Math.exp(-h / 0.05); vel.r += (dr / h - vel.r) * k; vel.u += (du / h - vel.u) * k; vel.at = e.timeStamp;
    };
    const up = (e: PointerEvent) => {
      if (!pts.has(e.pointerId)) return; pts.delete(e.pointerId); if (pts.size < 2) pinch = 0;
      if (pts.size === 0) {
        if (moved && e.type === 'pointerup' && e.timeStamp - vel.at < 80) { const t = Math.hypot(vel.r, vel.u), n = 40 / Math.max(t, 1e-6); S.flingR = vel.r * Math.min(1, n); S.flingU = vel.u * Math.min(1, n); }
        start = null; moved = false; S.dragging = false;
      }
    };
    const wheel = (e: WheelEvent) => { e.preventDefault(); const R = rng.current; if (!R) return; S.zoomT = THREE.MathUtils.clamp(S.zoomT * Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0015)), R.min, R.max); };
    el.addEventListener('pointerdown', down); addEventListener('pointermove', move); addEventListener('pointerup', up); addEventListener('pointercancel', up);
    el.addEventListener('wheel', wheel, { passive: false });
    return () => { el.removeEventListener('pointerdown', down); removeEventListener('pointermove', move); removeEventListener('pointerup', up); removeEventListener('pointercancel', up); el.removeEventListener('wheel', wheel); };
  }, [gl]);
  useFrame((_, dtRaw) => {
    const R = rng.current; if (!R) return;
    const dt = Math.min(dtRaw, 0.1), now = performance.now(), ui = useUI.getState();
    if (!placed.current) {   // loading frame: the whole clay chain small and centred, a little above the middle (the tagline sits below)
      cam.quaternion.setFromRotationMatrix(new THREE.Matrix4().lookAt(camDir(), new THREE.Vector3(), new THREE.Vector3(0, 1, 0)));
      const z = R.fit * (size.height > size.width ? 0.8 : 0.6);
      S.r = R.rc; S.u = R.uc - size.height * 0.1 / z; S.h = 0; S.zoom = S.zoomT = z; placed.current = true;
    }
    if (G.zoom) { S.zoomT = THREE.MathUtils.clamp(S.zoomT * (G.zoom > 0 ? 1.35 : 1 / 1.35), R.min, R.max); G.zoom = 0; }
    if (G.glide) {   // travelTo / goHero / goWorld / intro dive: aim point + zoom (dist kept as the old API: zoom = base * HERO_DIST / dist)
      const g = G.glide; G.glide = null; axes();
      if (g.dist < 0) S.glide = { r: R.rc, u: R.uc, h: 0, z: R.min };
      else { const [r, u] = RU(tmp.set(...g.t)); S.glide = { r, u, h: g.t[1], z: THREE.MathUtils.clamp(R.base * HERO_DIST() / g.dist, R.min, R.max) }; }
      S.panR = S.panU = 0; S.flingR = S.flingU = 0; S.zoomT = S.glide.z; S.glide.t0 = now; S.glide.ms = g.ms;
    }
    if (S.flingR || S.flingU) { S.panR += S.flingR * dt; S.panU += S.flingU * dt; const e = Math.exp(-5 * dt); S.flingR *= e; S.flingU *= e; S.lastPan = now; if (Math.hypot(S.flingR, S.flingU) < 0.05) S.flingR = S.flingU = 0; }
    if (S.glide) {
      const g = S.glide, e = 1 - Math.exp(-4 * dt);
      S.r += (g.r - S.r) * e; S.u += (g.u - S.u) * e; S.h += (g.h - S.h) * e;
      if ((Math.hypot(g.r - S.r, g.u - S.u) < 0.03 && Math.abs(S.zoom - S.zoomT) < 0.05) || (G.view === 'hero' && G.hero.speed > 0.3 && G.follow)) { S.glide = null; if (G.view === 'hero' && !ui.panel) G.follow = true; }
    } else if (G.view === 'hero' && G.follow && ui.phase !== 'loading') {
      axes(); const h = G.hero; tmp.set(h.x, G.groundZ, -h.y); RU(tmp); const r = RUo[0], u = RUo[1];
      S.r = damp(S.r, r, 6, dt); S.u = damp(S.u, u, 6, dt); S.h = damp(S.h, G.groundZ, 5, dt);
      if (h.speed > 0.3 && now - S.lastPan > 1200 && !S.dragging) { const e = Math.exp(-2.5 * dt); S.panR *= e; S.panU *= e; if (Math.hypot(S.panR, S.panU) < 0.02) S.panR = S.panU = 0; }
    }
    S.zoom = damp(S.zoom, S.zoomT, 9, dt);
    // keep the view on the chain
    const pr = THREE.MathUtils.clamp(S.r + S.panR, R.s.r0, R.s.r1), pu = THREE.MathUtils.clamp(S.u + S.panU, R.s.u0, R.s.u1);
    S.panR = pr - S.r; S.panU = pu - S.u;
    axes(); fromRU(pr, pu, S.h, tmp);
    cam.position.copy(tmp).addScaledVector(DIR, CAM_D);
    if (Math.abs(cam.zoom - S.zoom) > 1e-4) { cam.zoom = S.zoom; cam.updateProjectionMatrix(); }
  });
  return null;
}
const damp = THREE.MathUtils.damp;

// ---------------------------------------------------------------- stats hook (rt/cdp.mjs waits for window.__rt.stats.loadMs)
function Stats({ dpr }: { dpr: number }) {
  const gl = useThree(s => s.gl), scene = useThree(s => s.scene); W.__rt.scene = scene; W.__rt.G = G; W.__rt.gl = gl; W.__rt.camera = useThree(s => s.camera);
  const fs = useRef<number[]>([]), last = useRef(0);
  useFrame(({ clock }, dt) => {
    if (!RM.matches) uTime.value = clock.elapsedTime;
    fs.current.push(dt); if (fs.current.length > 60) fs.current.shift();
    const now = performance.now(); if (now - last.current < 500) return; last.current = now;
    const i = gl.info.render;
    Object.assign(W.__rt.stats, { fps: Math.round(fs.current.length / fs.current.reduce((a, b) => a + b, 0)), calls: i.calls, tris: i.triangles, dpr });
  });
  return null;
}
function Ready() {   // the first island + hero are in: fly from the clay chain down to the hero, then the welcome card
  // d31: his loading - wait for every island to arrive and fill with colour (sweep ~1.9 s), but never longer than 12 s on a slow phone
  const one = useUI((s: any) => s.loaded >= 1 && !!s.content), all = one;   // d31 perf: wait for the start island's fill only
  const [late, setLate] = useState(false), [filled, setFilled] = useState(false);
  useEffect(() => { const t = setTimeout(() => setLate(true), 12000); return () => clearTimeout(t); }, []);
  useEffect(() => { if (!all) return; const t = setTimeout(() => setFilled(true), 2100); return () => clearTimeout(t); }, [all]);
  const go = filled || (late && one);
  useEffect(() => {
    const ui = useUI.getState();
    if (!go || ui.phase !== 'loading') return;
    W.__rt.stats.loadMs = Math.round(performance.now() - W.__t0);
    // first-load size: content-length of every glb/json/wasm fetched so far (dev server sends no transfer sizes)
    const urls = [...new Set(performance.getEntriesByType('resource').map(r => r.name).filter(n => /\.(glb|json|wasm)(\?|$)/.test(n)))];
    Promise.all(urls.map(u => fetch(u, { method: 'HEAD' }).then(r => +(r.headers.get('content-length') || 0)).catch(() => 0)))
      .then(b => { W.__rt.stats.mb = +(b.reduce((a, x) => a + x, 0) / 1048576).toFixed(2); W.__rt.stats.files = urls.length; });
    G.view = 'hero'; ui.ready();
    const deep = decodeURIComponent(location.hash.slice(1));
    if (ui.content?.places?.[deep]) { ui.openPanel(deep); return; }
    G.glide = { t: followPt().toArray() as any, dist: HERO_DIST(), ms: RM.matches ? 1 : 1800 };
    // other islands in the background, as the reference does (requestIdleCallback)
    const idle = (W.requestIdleCallback || ((f: any) => setTimeout(f, 300)));
    idle(() => WORLD.islands.forEach((i, n) => n !== WORLD.start && useGLTF.preload(i.glb, false, true)));
  }, [go]);
  return null;
}

// shader + texture pre-warm (their trick): upload every texture and compile every program before it walks into view
function Prewarm() {
  const gl = useThree(s => s.gl), scene = useThree(s => s.scene), cam = useThree(s => s.camera);
  useEffect(() => {
    const run = () => {
      scene.traverse((o: any) => { if (!o.material) return; for (const m of [].concat(o.material)) for (const v of Object.values<any>(m)) if (v && v.isTexture) gl.initTexture(v); });
      gl.compileAsync(scene, cam).then(() => { W.__rt.warm = (W.__rt.warm || 0) + 1; }).catch(() => {});
    };
    // perf: once per island that lands (was 3 timers + every load = 7 compiles, ~750 ms of getProgram in the load)
    let n = useUI.getState().loaded, t = 0;
    const off = useUI.subscribe((s: any) => { if (s.loaded !== n) { n = s.loaded; clearTimeout(t); t = setTimeout(run, 120); } });
    return () => { clearTimeout(t); off(); };
  }, [gl, scene, cam]);
  return null;
}
// a glb that fails to load (404, bad file) shows its fallback instead of taking the whole canvas down
class Safe extends Component<{ f: any, children: any }, { bad: boolean }> {
  state = { bad: false };
  static getDerivedStateFromError() { return { bad: true }; }
  componentDidCatch(e: any) { console.warn('[island] asset failed, using fallback:', e?.message || e); }
  render() { return this.state.bad ? this.props.f : this.props.children; }
}
function ClayFailed({ n }: { n: number }) {   // still counts as loaded, so the page leaves the loading frame
  useEffect(() => { useUI.getState().set({ loaded: useUI.getState().loaded + 1 }); }, []);
  return <Clay n={n} />;
}
// island by island: the hero's island first, the rest after the first view is up (clay until then; on a throttled phone the far
// islands' fetch + decode before ready cost ~10 s of the first view)
function Islands() {
  const first = useUI((s: any) => s.phase !== 'loading');   // d31 perf: the other islands load after the first view (a throttled phone choked on 4 at once); each still fills clay -> colour as it lands   // d31: the rest follow as soon as the start island is in (his chain fills during loading)
  return <>{WORLD.islands.map((_, n) => <Safe key={n} f={<ClayFailed n={n} />}><Suspense fallback={<Clay n={n} />}>{n === WORLD.start || first ? <IslandModel n={n} /> : <Clay n={n} />}</Suspense></Safe>)}</>;
}

function Later({ children }: { children: any }) { return useUI((s: any) => s.phase !== 'loading') ? children : null; }   // not needed for the first view

export default function World() {
  // phones start at 1.5 (a 3x screen at 3 costs 4x the fill of 1.5); PerformanceMonitor steps DPR down to 1, then drops the bloom glow
  const cap = Math.min(devicePixelRatio, 2), [dpr, setDpr] = useState(PHONE ? Math.min(cap, 1.5) : cap), [glow, setGlow] = useState(true);
  return <Canvas shadows="percentage" dpr={dpr} style={BLOOM_OFF ? { filter: "saturate(1.08) contrast(1.04) sepia(0.05)" } : undefined}   /* reel 2 tip 12: a light warm colour grade; with the composer it is done in its output pass (GRADE) */ gl={{ antialias: BLOOM_OFF, alpha: true, powerPreference: 'high-performance' }}
    orthographic camera={{ near: 1, far: 900, position: [0, 80, 80], zoom: 20 }}
    onCreated={({ gl }) => { gl.toneMapping = THREE.NeutralToneMapping; gl.toneMappingExposure = 1.2; }}>
    <PerformanceMonitor flipflops={2} onDecline={() => dpr > 1 ? setDpr(d => Math.max(1, d - 0.25)) : setGlow(false)} onIncline={() => setDpr(d => Math.min(cap, d + 0.25))} />
    <Stats dpr={dpr} />
    {!BLOOM_OFF && <Bloom on={glow} />}
    <Lights />
    <SkyClick />
    <Undersides />
    <Clouds />
    <Halos /><Pools /><Strings /><Dust /><FillDriver />
    <Steam />
    <CameraRig />
    <Chips />
    <Islands />
    <Suspense fallback={null}><Physics gravity={[0, -9.81, 0]} timeStep={1 / 60}>
      <Colliders />
      <Suspense fallback={null}>
        <Safe f={null}><Hero /></Safe>
        <Pins /><Banners />
        <Ready />
      </Suspense>
    </Physics></Suspense>
    <Later><Safe f={null}><Suspense fallback={null}><Dog /><SmallDog at={[36.6, -7.9]} /><ParkedScooter /></Suspense></Safe></Later>
    <Later><Safe f={null}><Suspense fallback={null}><Birds /></Suspense></Safe></Later>
    <Probe />
    <Cutout />
    <Prewarm />
    <Lamps />
  </Canvas>;
}
