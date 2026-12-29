// The 3D world, on the reference's stack (island/TECH_TEARDOWN.md): R3F Canvas, PCF shadows, NeutralToneMapping, PerformanceMonitor DPR,
// drei useGLTF (meshopt), Rapier character + box colliders, one sun with a tight ortho shadow box on the hero's island.
import * as THREE from 'three';
import { Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, PerformanceMonitor, useGLTF, Html, RoundedBox, Instances, Instance } from '@react-three/drei';
import { Physics, RigidBody, CuboidCollider } from '@react-three/rapier';
import { G, T, WORLD, useUI, onFloor, floorAt, islandAt, toast, A, RM, PHONE } from './store';
import { openPlace, PLACES, walkTo, HERO_DIST } from './actions';
import { Hero, Dog, Birds } from './Hero';

const W = window as any;
const uTime = { value: 0 }, uDusk = { value: 0 };
const SKY = { top: new THREE.Color('#f4e6d6'), bot: new THREE.Color('#cddcda'), topD: new THREE.Color('#efc9b8'), botD: new THREE.Color('#b7b9d3') };
const uTop = { value: SKY.top.clone() }, uBot = { value: SKY.bot.clone() }, uRes = { value: new THREE.Vector2(1, 1) };

// ---------------------------------------------------------------- light: hemi 1.45, sun 2.5 (tight ortho box), cool fill, dusk palette
const L = { hemiSky: ['#f8f1e6', '#f7d6c6'], sun: ['#ffe1bd', '#ffbe94'], fill: ['#b7c6e6', '#9aa2e2'] };
const SUN_DIR = new THREE.Vector3(...T(-10, -5.5, 8.6)).normalize();
function Lights() {
  const sun = useRef<THREE.DirectionalLight>(null!), hemi = useRef<THREE.HemisphereLight>(null!), fill = useRef<THREE.DirectionalLight>(null!);
  const { scene } = useThree();
  const c = useMemo(() => Object.fromEntries(Object.entries(L).map(([k, v]) => [k, v.map(h => new THREE.Color(h))])), []);
  useEffect(() => { scene.add(sun.current.target); }, [scene]);
  let k = useRef(0), fr = useRef(0);
  const gl = useThree(s => s.gl);
  useFrame((_, dt) => {
    // shadow map: every frame while the hero walks or the camera glides, else every 3rd frame (dog, boat, birds move slowly)
    gl.shadowMap.autoUpdate = false; fr.current++;
    if (G.hero.speed > 0.01 || !G.hero.grounded || G.glide || fr.current % 3 === 0) gl.shadowMap.needsUpdate = true;
    const want = useUI.getState().dusk ? 1 : 0, was = k.current;
    k.current += (want - k.current) * Math.min(1, dt * 1.5); const d = k.current; uDusk.value = d;
    for (const m of GLOWS) m.emissiveIntensity = d * 2.2;
    hemi.current.color.lerpColors(c.hemiSky[0], c.hemiSky[1], d); hemi.current.intensity = 1.45 - 0.45 * d;
    sun.current.color.lerpColors(c.sun[0], c.sun[1], d); sun.current.intensity = 2.5 - 1.1 * d;
    fill.current.color.lerpColors(c.fill[0], c.fill[1], d);
    if (Math.abs(was - d) > 1e-4 || !uRes.value.x) {
      uTop.value.lerpColors(SKY.top, SKY.topD, d); uBot.value.lerpColors(SKY.bot, SKY.botD, d);
      document.body.style.background = `linear-gradient(#${uTop.value.getHexString()}, #${uBot.value.getHexString()})`;
    }
    // shadow box sits on the island the hero is on (the reference's +-32 x +-22 m box follows the player)
    if (WORLD) {
      const isl = WORLD.islands[G.island], cx = isl.c[0] * 0.4 + G.hero.x * 0.6, cy = isl.c[1] * 0.4 + G.hero.y * 0.6;
      const t = new THREE.Vector3(...T(cx, cy, isl.top));
      sun.current.target.position.copy(t); sun.current.position.copy(t).addScaledVector(SUN_DIR, 60); sun.current.target.updateMatrixWorld();
    }
  });
  const m = PHONE ? 1024 : 2048;
  return <>
    <hemisphereLight ref={hemi} args={['#f8f1e6', '#9f907f', 1.45]} />
    <directionalLight ref={sun} color="#ffe1bd" intensity={2.5} castShadow shadow-mapSize={[m, m]} shadow-bias={-5e-5} shadow-normalBias={0.02} shadow-radius={3}
      shadow-camera-left={-32} shadow-camera-right={32} shadow-camera-top={22} shadow-camera-bottom={-22} shadow-camera-near={1} shadow-camera-far={140} />
    <directionalLight ref={fill} color="#b7c6e6" intensity={0.6} position={T(8, 10, 6)} />
  </>;
}

// ---------------------------------------------------------------- water: meshStandard + onBeforeCompile; light shallow rim, deeper teal, fades into the sky
function Water() {
  const mat = useMemo(() => {
    const m = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.32, metalness: 0 });
    m.precision = 'highp';   // phones: mediump made the old distance rings stripe
    const isl = WORLD.islands.slice(0, 4), u = { uTime, uTop, uBot, uRes,
      uIsl: { value: [0, 1, 2, 3].map(i => isl[i] ? new THREE.Vector4(isl[i].c[0], isl[i].c[1], isl[i].plinth[0], isl[i].plinth[1]) : new THREE.Vector4(1e4, 1e4, 1, 1)) },
      uR: { value: isl[0].plinth[2] }, uDeep: { value: new THREE.Color('#6b97a1') }, uShal: { value: new THREE.Color('#a5cbc3') }, uFoam: { value: new THREE.Color('#f7f3ea') } };
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, u);
      s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
      s.fragmentShader = `uniform float uTime, uR; uniform vec3 uTop, uBot, uDeep, uShal, uFoam; uniform vec2 uRes; uniform vec4 uIsl[4]; varying vec3 vW;
        float sdBox(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
        ` + s.fragmentShader
        .replace('#include <color_fragment>', `#include <color_fragment>
          vec2 wp = vec2(vW.x, -vW.z);
          float wd = 1e4; for (int i = 0; i < 4; i++) wd = min(wd, sdBox(wp - uIsl[i].xy, uIsl[i].zw, uR));
          float wob = sin(wp.x * 0.35 + uTime * 0.3) * sin(wp.y * 0.3 - uTime * 0.25) * 0.6;   // soft, no rings
          vec3 wc = mix(uShal, uDeep, smoothstep(0.5, 14.0, wd + wob));
          wc = mix(wc, uFoam, smoothstep(0.9, 0.0, wd + wob * 0.3) * 0.75);
          diffuseColor.rgb = wc;`)
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
          float r1 = sin(wp.x * 0.8 + uTime * 0.7) * sin(wp.y * 0.65 - uTime * 0.5), r2 = sin((wp.x - wp.y) * 1.3 + uTime * 1.1);
          normal = normalize(normal + (mat3(viewMatrix) * vec3(r1 * 0.025 + r2 * 0.012, 0.0, r2 * 0.025)));`)
        .replace('#include <dithering_fragment>', `#include <dithering_fragment>
          vec3 sky = mix(uBot, uTop, gl_FragCoord.y / uRes.y);
          gl_FragColor.rgb = mix(gl_FragColor.rgb, sky, smoothstep(30.0, 120.0, wd));`);
    };
    return m;
  }, []);
  const { gl } = useThree();
  useFrame(() => { gl.getDrawingBufferSize(uRes.value); });
  const shown = useUI((s: any) => s.phase !== 'loading');
  return <mesh visible={shown} rotation-x={-Math.PI / 2} receiveShadow material={mat}
    onClick={e => { if (e.delta > 8) return; toast(WORLD.pier ? 'That is the water. The pier goes out a little way.' : 'That is the water. Take a bridge.'); }}>
    <planeGeometry args={[700, 700]} />
  </mesh>;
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
      totalEmissiveRadiance += vColor.rgb * win * uDusk * 1.6;`);
  };
}
let boat: THREE.Object3D | null = null;
const GLOWS: THREE.MeshStandardMaterial[] = [];   // GlowMaterial (lamp heads, windows) from the chain glbs: emissive at dusk
let hasGlow = false;
function IslandModel({ n }: { n: number }) {
  const g = useGLTF(WORLD.islands[n].glb, false, true);
  useMemo(() => g.scene.traverse((o: any) => {
    if (!o.isMesh || o.userData.done) return; o.userData.done = true;
    const old = o.material;
    o.material = new THREE.MeshStandardMaterial({ map: old.map || null, color: old.map ? '#ffffff' : old.color, vertexColors: true, roughness: 0.9, metalness: 0 });
    o.castShadow = o.receiveShadow = true;
    if (old.name === 'GlowMaterial') { hasGlow = true; o.material.emissive = new THREE.Color('#ffc778'); o.material.emissiveIntensity = 0; GLOWS.push(o.material); o.castShadow = false; }
    else if (o.name.startsWith('trees')) sway(o.material); else if (o.name.startsWith('static') && !WORLD.colliders.length) glow(o.material);   // stage-1 glb: no GlowMaterial, guess windows from COLOR_0
    if (o.name.startsWith('boat')) { boat = o; o.userData.base = o.position.clone(); o.material.side = THREE.DoubleSide; }
    old.dispose();
  }), [g]);
  useEffect(() => { useUI.getState().set({ loaded: useUI.getState().loaded + 1 }); }, []);
  return <primitive object={g.scene} onClick={(e: any) => {
    e.stopPropagation(); if (e.delta > 8) return;
    const x = e.point.x, y = -e.point.z;
    if (!onFloor(x, y) || !walkTo(x, y)) toast("Can't walk there. Try the paving.");
  }} />;
}

// ---------------------------------------------------------------- colliders from island.json (Rapier, fixed boxes)
function Colliders() {
  const top = WORLD.islands[0].top;
  if (WORLD.colliders.length) return <RigidBody type="fixed" colliders={false}>
    {WORLD.colliders.map((c, k) => <CuboidCollider key={k} args={[c[3], c[5], c[4]]} position={T(c[0], c[1], c[2])} rotation={[0, c[6] || 0, 0]} />)}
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

// ---------------------------------------------------------------- boat bob
function Boat() {
  useFrame(({ clock }) => { const t = clock.elapsedTime; if (boat && !RM.matches) { boat.position.y = boat.userData.base.y + Math.sin(t * 0.9) * 0.06; boat.rotation.z = Math.sin(t * 0.7) * 0.03; boat.rotation.x = Math.sin(t * 0.8 + 1) * 0.02; } });
  return null;
}
// ---------------------------------------------------------------- scene -> overlay: heroXY (screen px above the head) + prox (door / dog), 10 Hz
const LOVES = ['starbucks', 'nike', 'mcdonalds'];
function Probe() {
  const cam = useThree(s => s.camera), size = useThree(s => s.size), v = useMemo(() => new THREE.Vector3(), []), last = useRef(0);
  useFrame(() => {
    const now = performance.now(); if (now - last.current < 100) return; last.current = now;
    const ui = useUI.getState(), h = G.hero; if (ui.phase === 'loading') return;
    v.set(...T(h.x, h.y, h.z + 2.1)).project(cam);
    const xy: [number, number] = [Math.round((v.x + 1) / 2 * size.width), Math.round((1 - v.y) / 2 * size.height)], o = ui.heroXY;
    if (!o || Math.abs(o[0] - xy[0]) + Math.abs(o[1] - xy[1]) > 2) ui.set({ heroXY: xy });
    let best: any = null, bd = 2.6;   // dog distance - 1: its collider keeps you ~1 m further off
    const dd = Math.hypot(h.x - WORLD.dog[0], h.y - WORLD.dog[1]) - 1; if (dd < bd) { bd = dd; best = { id: 'dog', verb: 'Pet the dog' }; }
    for (const p of PLACES()) { const d = Math.hypot(h.x - p.door[0], h.y - p.door[1]); if (d < bd) { bd = d; best = { id: p.id, verb: LOVES.includes(p.id) ? 'Read the postcard' : 'Open ' + p.name }; } }
    if ((best && best.id) !== (ui.prox && ui.prox.id)) ui.set({ prox: best });
  });
  return null;
}
// ---------------------------------------------------------------- pins over places (hover lift, tap -> travel + card)
function Pins() {
  return <>{PLACES().map((p: any) => <Pin key={p.id} p={p} />)}</>;
}
function Pin({ p }: { p: any }) {
  const ref = useRef<THREE.Group>(null!), [hov, setHov] = useState(false), pin = p.box.pin || [p.xy[0], p.xy[1], (p.box.z ?? WORLD.islands[0].top) + p.box.h + 1.6], base = pin[2];
  useFrame((_, dt) => { ref.current.position.y += (base + (hov ? 0.35 : 0) - ref.current.position.y) * Math.min(1, dt * 8); });
  const go = (e?: any) => { e?.stopPropagation(); A.play('tap'); openPlace(p.id); };
  return <group ref={ref} position={T(pin[0], pin[1], base)} onClick={go} onPointerOver={() => setHov(true)} onPointerOut={() => setHov(false)}>
    <mesh castShadow><sphereGeometry args={[0.55, 20, 14]} /><meshStandardMaterial color="#d4473a" roughness={0.6} /></mesh>
    <mesh position={[0, -0.62, 0]} rotation-x={Math.PI}><coneGeometry args={[0.42, 0.9, 16]} /><meshStandardMaterial color="#d4473a" roughness={0.6} /></mesh>
    <mesh position={[0, 0, 0.47]}><sphereGeometry args={[0.2, 12, 8]} /><meshStandardMaterial color="#fff4ea" roughness={0.9} /></mesh>
    <Html center position={[0, 1.2, 0]} zIndexRange={[5, 0]} style={{ pointerEvents: 'none' }}>
      <span className={'pin-tip' + (hov ? ' is-on' : '')}>{p.name}</span>
    </Html>
  </group>;
}
function Chips() {
  const show = useUI((s: any) => s.phase === 'loading') || G.view === 'world';
  return <>{WORLD.islands.map((i, n) => <Html key={n} center position={T(i.c[0], i.c[1] - i.plinth[1] - 3, 0)} zIndexRange={[4, 0]}>
    <span className={'isl-chip' + (show ? ' is-on' : '')}>{i.name}</span></Html>)}</>;
}

// ---------------------------------------------------------------- camera: high three-quarter; follow with damp (pan 6, zoom 9, ground height 5)
// view direction from island.json camera.dir (Blender target -> camera, from the south-east, high): the chain runs upper-left -> lower-right
const DIR = new THREE.Vector3(0, Math.sin(0.86), Math.cos(0.86));
// shortcut: island.json camera.dir (0.6,-0.6,0.85) made the chain run ~55 deg down-right; the reference's runs ~35 deg, so the page turns
// the azimuth toward south (0.32,-0.8). Move this into island.json once the layout owner agrees.
const CAM_FIX = [0.32, -0.8, 0.85];
const camDir = () => { const d = WORLD.cam ? CAM_FIX : null; if (d) DIR.set(...T(d[0], d[1], d[2])).normalize(); return DIR; };
function worldFrame(aspect: number, fov: number) {
  // fit every island corner into the view along camera.dir: extents on the screen's right/up axes vs the two half-fovs
  const dir = camDir(), right = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), dir).normalize(), up = new THREE.Vector3().crossVectors(dir, right);
  const pts: THREE.Vector3[] = [];
  for (const i of WORLD.islands) for (const sx of [-1, 1]) for (const sy of [-1, 1]) pts.push(new THREE.Vector3(...T(i.c[0] + sx * i.plinth[0], i.c[1] + sy * i.plinth[1], 0)));
  const c = pts.reduce((a, p) => a.add(p), new THREE.Vector3()).multiplyScalar(1 / pts.length);
  let w = 0, h = 0; for (const p of pts) { const q = p.clone().sub(c); w = Math.max(w, Math.abs(q.dot(right))); h = Math.max(h, Math.abs(q.dot(up))); }
  const tv = Math.tan(THREE.MathUtils.degToRad(fov / 2)), th = tv * aspect;
  return { c, d: Math.min(380, Math.max((w + 3) / th, (h + 3) / tv) * 1.12) };   // 12% margin like the reference overview
}
// follow point: the hero pulled 35% toward the island's own frame centre, so the hero's landmark and its neighbours stay in view
const followPt = () => { const f = WORLD.islands[G.island].frame?.target, h = G.hero, k = 0.35;
  return new THREE.Vector3(...T(f ? h.x + (f[0] - h.x) * k : h.x, f ? h.y + (f[1] - h.y) * k : h.y, G.groundZ + 1.2)); };
const ease = (t: number) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
function CameraRig() {
  const controls: any = useThree(s => s.controls), cam = useThree(s => s.camera) as THREE.PerspectiveCamera;
  const tw = useRef<any>(null), placed = useRef(false), dist = useRef(0);
  useFrame((_, dt) => {
    if (!controls) return;
    if (!placed.current) { const f = worldFrame(cam.aspect, cam.fov); controls.target.copy(f.c); cam.position.copy(f.c).addScaledVector(camDir(), f.d * 1.25); placed.current = true; }   // loading: the whole clay chain small in the sky, like the reference's first frame
    if (G.zoom) { dist.current = THREE.MathUtils.clamp(cam.position.distanceTo(controls.target) * (G.zoom > 0 ? 1 / 1.35 : 1.35), 10, 220); G.zoom = 0; }   // zoom steps x1.35
    if (G.glide) {
      const g = G.glide; G.glide = null;
      let t = new THREE.Vector3(...g.t), d = g.dist;
      if (d < 0) { const f = worldFrame(cam.aspect, cam.fov); t = f.c; d = f.d; }
      const dir = cam.position.clone().sub(controls.target).normalize();
      tw.current = { t0: performance.now(), ms: RM.matches ? 1 : g.ms, ft: controls.target.clone(), fc: cam.position.clone(), tt: t, tc: t.clone().addScaledVector(dir, d) };
      dist.current = 0;
    }
    if (tw.current) {
      const w = tw.current, k = Math.min(1, (performance.now() - w.t0) / w.ms), e = ease(k);
      controls.target.lerpVectors(w.ft, w.tt, e); cam.position.lerpVectors(w.fc, w.tc, e);
      if (k >= 1) { tw.current = null; if (G.view === 'hero' && !useUI.getState().panel) G.follow = true; }
      return;
    }
    if (G.view === 'hero' && G.follow && useUI.getState().phase !== 'loading') {
      const want = followPt(), t = controls.target, off = cam.position.clone().sub(t);
      const nx = damp(t.x, want.x, 6, dt), nz = damp(t.z, want.z, 6, dt), ny = damp(t.y, want.y, 5, dt);
      t.set(nx, ny, nz);
      if (dist.current) { const L = damp(off.length(), dist.current, 9, dt); off.setLength(L); if (Math.abs(L - dist.current) < 0.01) dist.current = 0; }
      cam.position.copy(t).add(off);
    } else if (dist.current) {
      const off = cam.position.clone().sub(controls.target), L = damp(off.length(), dist.current, 9, dt); off.setLength(L); cam.position.copy(controls.target).add(off);
      if (Math.abs(L - dist.current) < 0.01) dist.current = 0;
    }
  });
  return <OrbitControls makeDefault enableDamping dampingFactor={0.08} enablePan={false} minDistance={10} maxDistance={400}
    minPolarAngle={THREE.MathUtils.degToRad(26)} maxPolarAngle={THREE.MathUtils.degToRad(64)} onStart={() => { tw.current = null; }} />;
}
const damp = THREE.MathUtils.damp;

// ---------------------------------------------------------------- stats hook (rt/cdp.mjs waits for window.__rt.stats.loadMs)
function Stats({ dpr }: { dpr: number }) {
  const gl = useThree(s => s.gl), scene = useThree(s => s.scene); W.__rt.scene = scene; W.__rt.gl = gl;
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
  const go = useUI((s: any) => s.loaded >= 1 && !!s.content);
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

// island by island: the hero's island first, the rest once it is in (clay silhouettes until then)
function Islands() {
  const first = useUI((s: any) => s.loaded >= 1);
  return <>{WORLD.islands.map((_, n) => <Suspense key={n} fallback={<Clay n={n} />}>{n === WORLD.start || first ? <IslandModel n={n} /> : <Clay n={n} />}</Suspense>)}</>;
}

export default function World() {
  const [dpr, setDpr] = useState(Math.min(devicePixelRatio, 2));
  return <Canvas shadows="percentage" dpr={dpr} gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }}
    camera={{ fov: 30, near: 0.5, far: 900, position: [0, 80, 80] }}
    onCreated={({ gl }) => { gl.toneMapping = THREE.NeutralToneMapping; }}>
    <PerformanceMonitor flipflops={2} onDecline={() => setDpr(d => Math.max(1, d - 0.25))} />
    <Stats dpr={dpr} />
    <Lights />
    <Water />
    <CameraRig />
    <Chips />
    <Islands />
    <Suspense fallback={null}><Physics gravity={[0, -9.81, 0]} timeStep={1 / 60}>
      <Colliders />
      <Suspense fallback={null}>
        <Hero />
        <Pins />
        <Ready />
      </Suspense>
    </Physics></Suspense>
    <Suspense fallback={null}><Dog /><Birds /></Suspense>
    <Boat />
    <Probe />
    <Lamps />
  </Canvas>;
}
