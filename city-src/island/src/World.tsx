// The 3D world, on the reference's stack (island/TECH_TEARDOWN.md): R3F Canvas, PCF shadows, NeutralToneMapping, PerformanceMonitor DPR,
// drei useGLTF (meshopt), Rapier character + box colliders, one sun with a tight ortho shadow box on the hero's island.
import * as THREE from 'three';
import { Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls, PerformanceMonitor, useGLTF, useAnimations, Html, RoundedBox, Instances, Instance } from '@react-three/drei';
import { Physics, RigidBody, CuboidCollider, CapsuleCollider, useRapier } from '@react-three/rapier';
import { G, T, WORLD, useUI, onFloor, floorAt, inBuilding, islandAt, toast, task, A, RM, PHONE, st } from './store';
import { openPlace, PLACES } from './actions';

const DRACO = '/node_modules/three/examples/jsm/libs/draco/gltf/';
const W = window as any;
const uTime = { value: 0 }, uDusk = { value: 0 };
const SKY = { top: new THREE.Color('#f4e6d6'), bot: new THREE.Color('#cddcda'), topD: new THREE.Color('#efc9b8'), botD: new THREE.Color('#b7b9d3') };
const uTop = { value: SKY.top.clone() }, uBot = { value: SKY.bot.clone() }, uRes = { value: new THREE.Vector2(1, 1) };
const HERO_S = 1.4, RIG_V = 1.1494 * HERO_S, WALK_V = 1.4 * HERO_S;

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
    if (G.hero.speed > 0.01 || G.hero.jump > 0 || G.glide || fr.current % 3 === 0) gl.shadowMap.needsUpdate = true;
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
  return <mesh rotation-x={-Math.PI / 2} receiveShadow material={mat}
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
    if (!onFloor(x, y) || inBuilding(x, y)) { toast("Can't walk there. Try the paving."); return; }
    G.hero.target = [x, y]; G.follow = true; useUI.getState().set({ view: 'hero' });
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

// ---------------------------------------------------------------- hero: capsule on a Rapier character controller; click target, WASD, joystick
const KEYMAP: Record<string, [number, number]> = { KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
function Hero() {
  const body = useRef<any>(null!), col = useRef<any>(null!), vis = useRef<THREE.Group>(null!);
  const { world } = useRapier();
  const ctrl = useMemo(() => { const c = world.createCharacterController(0.05); c.setSlideEnabled(true); return c; }, [world]);
  const g = useGLTF('/city-src/rt/assets/hero.glb', DRACO);
  const { actions } = useAnimations(g.animations, vis);
  const cur = useRef('');
  const play = (n: string, s = 1) => { const a = actions[n]; if (!a) return; a.timeScale = s; if (cur.current === n) return; a.reset().fadeIn(0.22).play(); actions[cur.current]?.fadeOut(0.22); cur.current = n; };
  useEffect(() => { g.scene.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } }); play('idle'); }, [g]);
  const cam = useThree(s => s.camera), controls: any = useThree(s => s.controls);
  useFrame((_, dt) => {
    const h = G.hero; let mx = 0, my = 0;
    G.keys.forEach(k => { mx += KEYMAP[k][0]; my += KEYMAP[k][1]; });
    mx += G.joy.x; my += G.joy.y;
    if (mx || my) {
      h.target = null;
      const tx = controls ? controls.target.x : 0, tz = controls ? controls.target.z : 0, fx = tx - cam.position.x, fy = -(tz - cam.position.z), fl = Math.hypot(fx, fy) || 1;
      const dx = (fx / fl) * my + (fy / fl) * mx, dy = (fy / fl) * my - (fx / fl) * mx; mx = dx; my = dy;
    } else if (h.target) {
      mx = h.target[0] - h.x; my = h.target[1] - h.y;
      if (Math.hypot(mx, my) < 0.15) { h.target = null; mx = my = 0; }
    }
    const len = Math.hypot(mx, my), v = WALK_V * (G.run ? 1.9 : 1) * Math.min(1, len);
    let moved = 0;
    if (len > 0 && body.current) {
      const s = Math.min(v * dt, len), ux = mx / len, uy = my / len;
      let dx = ux * s, dy = uy * s;
      if (!onFloor(h.x + dx, h.y + dy)) { if (onFloor(h.x + dx, h.y)) dy = 0; else if (onFloor(h.x, h.y + dy)) dx = 0; else { dx = dy = 0; h.target = null; } }
      ctrl.computeColliderMovement(col.current, { x: dx, y: 0, z: -dy });
      const m = ctrl.computedMovement();
      moved = Math.hypot(m.x, m.z);
      if (h.target && moved < s * 0.2) h.target = null;   // walked into a wall: stop instead of pushing
      h.x += m.x; h.y -= m.z;
      if (moved > 1e-4) { const yaw = Math.atan2(ux, uy); let d = yaw - h.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); h.yaw += d * Math.min(1, dt * 10); }
      const isl = islandAt(h.x, h.y); G.island = isl.n;
      if (WORLD.pier && h.y < -WORLD.islands[0].plinth[1] - 6) task('pier');
    }
    h.speed = moved / Math.max(dt, 1e-3);
    if (moved > 1e-4) play('walk', h.speed / RIG_V); else play('idle');
    const top = floorAt(h.x, h.y) ?? WORLD.islands[G.island].top;
    h.jump = Math.max(0, h.jump - dt);
    const hop = h.jump > 0 ? Math.sin((1 - h.jump / 0.6) * Math.PI) * 0.9 : 0;
    body.current?.setNextKinematicTranslation({ x: h.x, y: top, z: -h.y });
    vis.current.position.y = hop; vis.current.rotation.y = h.yaw;
  });
  return <RigidBody ref={body} type="kinematicPosition" colliders={false} position={T(G.hero.x, G.hero.y, floorAt(G.hero.x, G.hero.y) ?? 1)}>
    <CapsuleCollider ref={col} args={[0.5, 0.35]} position={[0, 0.85, 0]} />
    <group ref={vis}><primitive object={g.scene} scale={HERO_S} /></group>
  </RigidBody>;
}

// ---------------------------------------------------------------- life: dog (pet), birds (lift off near the hero), boat, lamps
function Dog() {
  const DOG_AT = WORLD.dog;
  const g = useGLTF('/city-src/rt/assets/dog.glb', DRACO), ref = useRef<THREE.Group>(null!);
  const { actions } = useAnimations(g.animations, ref);
  const s = useMemo(() => { const b = new THREE.Box3().setFromObject(g.scene), z = b.getSize(new THREE.Vector3()); g.scene.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } }); return 1.25 / Math.max(z.x, z.z, 1e-3); }, [g]);
  const mode = useRef('');
  useFrame((_, dt) => {
    const want = G.dogPet > 0 ? 'wag' : 'idle'; G.dogPet = Math.max(0, G.dogPet - dt);
    if (mode.current !== want) { actions[want]?.reset().fadeIn(0.25).play(); actions[mode.current]?.fadeOut(0.25); mode.current = want; }
    const yaw = Math.atan2(G.hero.x - DOG_AT[0], G.hero.y - DOG_AT[1]);   // looks at you when you are close
    if (Math.hypot(G.hero.x - DOG_AT[0], G.hero.y - DOG_AT[1]) < 6) ref.current.rotation.y += (Math.atan2(Math.sin(yaw - ref.current.rotation.y), Math.cos(yaw - ref.current.rotation.y))) * Math.min(1, dt * 3);
  });
  return <group ref={ref} position={T(DOG_AT[0], DOG_AT[1], floorAt(DOG_AT[0], DOG_AT[1]) ?? WORLD.islands[0].top)}><primitive object={g.scene} scale={s} /></group>;
}
const NB = 7;
function Birds() {
  const ref = useRef<THREE.InstancedMesh>(null!), o = useMemo(() => new THREE.Object3D(), []);
  const geo = useMemo(() => { const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0.18, -0.42, 0, -0.08, 0, 0.03, -0.12, 0, 0, 0.18, 0.42, 0, -0.08, 0, 0.03, -0.12], 3)); b.computeVertexNormals(); return b; }, []);
  const at = WORLD.islands[WORLD.start], home = [at.c[0] - 6, at.c[1] - 6] as const, fly = useRef(0);
  useFrame(({ clock }, dt) => {
    const t = clock.elapsedTime, near = Math.hypot(G.hero.x - home[0], G.hero.y - home[1]) < 5;
    if (near && fly.current <= 0) { fly.current = 10; task('birds'); A.play('flap', { vol: 0.4, gap: 4 }); }
    fly.current = Math.max(0, fly.current - dt);
    const up = Math.min(1, fly.current > 8.5 ? (10 - fly.current) / 1.5 : fly.current / 2);   // lift 1.5 s, circle, glide back down 2 s
    for (let i = 0; i < NB; i++) {
      const px = home[0] + Math.cos(i * 2.4) * 1.4, py = home[1] + Math.sin(i * 2.4) * 1.1, a = t * 0.5 + i * 0.9;
      const cx = home[0] + Math.cos(a) * (7 + i), cy = home[1] + Math.sin(a) * (7 + i);
      o.position.set(...T(px + (cx - px) * up, py + (cy - py) * up, at.top + 0.12 + up * (8 + (i % 3))));
      o.rotation.set(0, up > 0.05 ? -a : i, up > 0.05 ? Math.sin(t * 9 + i) * 0.6 : 0);
      o.scale.setScalar(up > 0.05 ? 1 : 0.7);
      if (RM.matches) o.rotation.z = 0;
      o.updateMatrix(); ref.current.setMatrixAt(i, o.matrix);
    }
    ref.current.instanceMatrix.needsUpdate = true;
    if (boat && !RM.matches) { boat.position.y = boat.userData.base.y + Math.sin(t * 0.9) * 0.06; boat.rotation.z = Math.sin(t * 0.7) * 0.03; boat.rotation.x = Math.sin(t * 0.8 + 1) * 0.02; }
  });
  return <instancedMesh ref={ref} args={[geo, undefined, NB]} castShadow frustumCulled={false}><meshStandardMaterial color="#3b3f46" side={THREE.DoubleSide} /></instancedMesh>;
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

// ---------------------------------------------------------------- pins over places (hover lift, tap -> travel + card)
function Pins() {
  return <>{PLACES().map((p: any) => <Pin key={p.id} p={p} />)}</>;
}
function Pin({ p }: { p: any }) {
  const ref = useRef<THREE.Group>(null!), [hov, setHov] = useState(false), pin = p.box.pin || [p.xy[0], p.xy[1], (p.box.z ?? WORLD.islands[0].top) + p.box.h + 1.6], base = pin[2];
  useFrame((_, dt) => { ref.current.position.y += (base + (hov ? 0.35 : 0) - ref.current.position.y) * Math.min(1, dt * 8); });
  const go = (e?: any) => { e?.stopPropagation(); A.play('tap'); openPlace(p.id, { walk: true }); };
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
  const show = useUI(s => !s.ready || s.view === 'world');
  return <>{WORLD.islands.map((i, n) => <Html key={n} center position={T(i.c[0], i.c[1] - i.plinth[1] - 3, 0)} zIndexRange={[4, 0]}>
    <span className={'isl-chip' + (show ? ' is-on' : '')}>{i.name}</span></Html>)}</>;
}

// ---------------------------------------------------------------- camera: close high three-quarter on the hero; glides; whole world
const DIR = new THREE.Vector3(0, Math.sin(0.86), Math.cos(0.86));   // ~49 deg elevation
export const HERO_DIST = PHONE ? 36 : 30;
function worldFrame(aspect: number, fov: number) {
  const b = new THREE.Box3();
  for (const i of WORLD.islands) { b.expandByPoint(new THREE.Vector3(...T(i.c[0] - i.plinth[0], i.c[1] - i.plinth[1] - 4, 0))); b.expandByPoint(new THREE.Vector3(...T(i.c[0] + i.plinth[0], i.c[1] + i.plinth[1], 0))); }
  const c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3());
  const hf = 2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(fov / 2)) * aspect);
  return { c, d: Math.max((s.x / 2 + 3) / Math.tan(hf / 2), (s.z / 2 + 3) / Math.tan(THREE.MathUtils.degToRad(fov / 2)) * 1.3) };
}
const ease = (t: number) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
function CameraRig() {
  const controls: any = useThree(s => s.controls), cam = useThree(s => s.camera) as THREE.PerspectiveCamera;
  const tw = useRef<any>(null), placed = useRef(false);
  useFrame((_, dt) => {
    if (!controls) return;
    const ui = useUI.getState();
    if (!placed.current) { const f = worldFrame(cam.aspect, cam.fov); controls.target.copy(f.c); cam.position.copy(f.c).addScaledVector(DIR, f.d); placed.current = true; }
    if (G.zoom) { const d = cam.position.distanceTo(controls.target) * (G.zoom > 0 ? 0.75 : 1.33); G.glide = { t: controls.target.toArray() as any, dist: THREE.MathUtils.clamp(d, 10, 220), ms: 350 }; G.zoom = 0; }
    if (G.glide) {
      const g = G.glide; G.glide = null;
      let t = new THREE.Vector3(...g.t), dist = g.dist;
      if (dist < 0) { const f = worldFrame(cam.aspect, cam.fov); t = f.c; dist = f.d; }
      const dir = cam.position.clone().sub(controls.target).normalize();
      tw.current = { t0: performance.now(), ms: RM.matches ? 1 : g.ms, ft: controls.target.clone(), fc: cam.position.clone(), tt: t, tc: t.clone().addScaledVector(dir, dist) };
    }
    if (tw.current) {
      const w = tw.current, k = Math.min(1, (performance.now() - w.t0) / w.ms), e = ease(k);
      controls.target.lerpVectors(w.ft, w.tt, e); cam.position.lerpVectors(w.fc, w.tc, e);
      if (k >= 1) tw.current = null;
    } else if (ui.view === 'hero' && G.follow && ui.ready) {
      const want = new THREE.Vector3(...T(G.hero.x, G.hero.y, WORLD.islands[G.island].top + 1.2)), d = want.sub(controls.target).multiplyScalar(Math.min(1, dt * 4));
      controls.target.add(d); cam.position.add(d);
    }
  });
  return <OrbitControls makeDefault enableDamping dampingFactor={0.08} enablePan={false} minDistance={10} maxDistance={220}
    minPolarAngle={THREE.MathUtils.degToRad(26)} maxPolarAngle={THREE.MathUtils.degToRad(64)} onStart={() => { tw.current = null; }} />;
}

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
function Ready() {   // the first island + hero + dog are in: fly from the clay chain down to the hero, then the welcome card
  const go = useUI(s => s.loaded >= 1 && !!s.content);
  useEffect(() => {
    if (!go || useUI.getState().ready) return;
    const ui = useUI.getState();
    W.__rt.stats.loadMs = Math.round(performance.now() - W.__t0);
    // first-load size: content-length of every glb/json fetched so far (dev server sends no transfer sizes)
    const urls = [...new Set(performance.getEntriesByType('resource').map(r => r.name).filter(n => /\.(glb|json)(\?|$)/.test(n)))];
    Promise.all(urls.map(u => fetch(u, { method: 'HEAD' }).then(r => +(r.headers.get('content-length') || 0)).catch(() => 0)))
      .then(b => { W.__rt.stats.mb = +(b.reduce((a, x) => a + x, 0) / 1048576).toFixed(2); W.__rt.stats.files = urls.length; });
    const deep = location.hash.slice(1);
    ui.set({ ready: true, view: 'hero' });
    if (PLACES().some((p: any) => p.id === deep)) { openPlace(deep, { instant: true }); return; }
    G.glide = { t: T(G.hero.x, G.hero.y, (floorAt(G.hero.x, G.hero.y) ?? 1) + 1.2), dist: HERO_DIST, ms: RM.matches ? 1 : 1800 };
    if (!st.welcomed && !/[?&]nowelcome/.test(location.search)) setTimeout(() => useUI.getState().set({ welcome: true }), 1200);
    // other islands in the background, as the reference does (requestIdleCallback)
    const idle = (W.requestIdleCallback || ((f: any) => setTimeout(f, 300)));
    idle(() => WORLD.islands.slice(1).forEach(i => useGLTF.preload(i.glb, false, true)));
  }, [go]);
  return null;
}

export default function World() {
  const [dpr, setDpr] = useState(Math.min(devicePixelRatio, 2));
  return <Canvas shadows="percentage" dpr={dpr} gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }}
    camera={{ fov: 32, near: 0.5, far: 700, position: [0, 80, 80] }}
    onCreated={({ gl }) => { gl.toneMapping = THREE.NeutralToneMapping; }}>
    <PerformanceMonitor flipflops={2} onDecline={() => setDpr(d => Math.max(1, d - 0.25))} />
    <Stats dpr={dpr} />
    <Lights />
    <Water />
    <CameraRig />
    <Chips />
    {WORLD.islands.map((_, n) => <Suspense key={n} fallback={<Clay n={n} />}><IslandModel n={n} /></Suspense>)}
    <Suspense fallback={null}><Physics gravity={[0, -9.81, 0]} timeStep={1 / 60}>
      <Colliders />
      <Suspense fallback={null}>
        <Hero />
        <Dog />
        <Pins />
        <Ready />
      </Suspense>
    </Physics></Suspense>
    <Birds />
    <Lamps />
  </Canvas>;
}
