// Hero + life, on the reference's motion numbers (island/MOTION_TEARDOWN.md). Hero, scooter, dog and birds are the chars glbs.
import * as THREE from 'three';
import { useEffect, useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { useGLTF } from '@react-three/drei';
import { CapsuleCollider, RigidBody, useRapier } from '@react-three/rapier';
import { clone as skClone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { G, T, WORLD, useUI, floorAt, islandAt, task, A, RM } from './store';
import { SND } from './sound';
import { findPath } from './path';

const CH = '/city-src/island/assets/chars/';
// chars are real-size (1.75 m hero); the reference draws its hero big next to the landmarks, so the whole cast is scaled up
export const HS = 1.7, ANIMAL_S = 1.5;
const SEAT = 0.32 * HS;   // hero ride clip stands on the scooter deck (check against chars/CHARS.md)
const damp = THREE.MathUtils.damp;
// their player constant table (metres, seconds)
export const P = {
  walk: 1.9, footAccel: 7, footBrake: 11, footMaxAccel: 15, pivotBrake: 16, turn: 15, airAccel: 2.6, airMaxAccel: 6,
  jumpHeight: 0.85, gravity: 22, fallGravity: 38, maxFall: 18, jumpCut: 0.45, minJumpTime: 0.08, coyote: 0.1, buffer: 0.13,
  board: 7.2, boardAccel: 1.8, boardPush: 2, pushEvery: 0.7, boardFriction: 0.9, boardBrake: 7, boardTurnSlow: 5, boardTurnFast: 2.1, ollie: 0.55,
  stepEvery: 0.42, arriveSwitch: 0.35, arriveLast: 0.06,
};
// their numbers are for their hero; ours is BODY x taller on screen-equal zoom (HS cast x 1.15, World.tsx zoomRange), so every
// length / speed / acceleration scales by BODY: same body-heights per second, same air time, legs at the same cadence (no glide)
export const BODY = HS * 1.15;
for (const k of ['walk', 'footAccel', 'footBrake', 'footMaxAccel', 'pivotBrake', 'airAccel', 'airMaxAccel', 'jumpHeight', 'gravity', 'fallGravity', 'maxFall',
  'board', 'boardAccel', 'boardPush', 'boardFriction', 'boardBrake', 'ollie', 'stepEvery', 'arriveSwitch', 'arriveLast'] as const) P[k] *= BODY;
// walk 1.2 not the built-for 1.4: his cadence is 4.5 steps/s at 1.40 body-heights/s, our clip strides 0.38 bh vs his 0.31, so legs run 1.17x (~14% foot slip) to hit 4.1 steps/s
const CLIP_V: Record<string, number> = { walk: 1.2 * HS, run: 2.8 * HS };   // clip speeds from chars/verify.mjs: timeScale = speed / clip speed
const KEYMAP: Record<string, [number, number]> = { KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
const len = (x: number, y: number) => Math.hypot(x, y);
const onBridge = (x: number, y: number) => {
  for (const p of WORLD.paths.slice(0, WORLD.nBridges)) for (let k = 0; k + 1 < p.pts.length; k++) {
    const a = p.pts[k], b = p.pts[k + 1], dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy || 1, t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / L));
    if (len(x - a[0] - dx * t, y - a[1] - dy * t) < p.w / 2) return true;
  }
  return false;
};
// motion log for the PARITY proof (window.__rt.motion): [t, speed, riding]
export const MOTION: number[][] = [];
const IN = [0, 0], NEXT = { x: 0, y: 0, z: 0 };
const addKey = (k: string) => { const v = KEYMAP[k]; if (v) { IN[0] += v[0]; IN[1] += v[1]; } };

export function Hero() {
  const body = useRef<any>(null!), col = useRef<any>(null!), vis = useRef<THREE.Group>(null!), scoot = useRef<THREE.Group>(null!), heroG = useRef<THREE.Group>(null!);
  const { world } = useRapier();
  const ctrl = useMemo(() => {   // their controller: offset 0.02, autostep 0.3/0.12, snap 0.35, climb 45, slide 50
    const c = world.createCharacterController(0.02); c.setUp({ x: 0, y: 1, z: 0 }); c.setSlideEnabled(true);
    c.enableAutostep(0.3, 0.12, true); c.enableSnapToGround(0.35); c.setMaxSlopeClimbAngle(45 * Math.PI / 180); c.setMinSlopeSlideAngle(50 * Math.PI / 180); c.setApplyImpulsesToDynamicBodies(false);
    return c;
  }, [world]);
  const g = useGLTF(CH + 'hero.glb', false, true), sc = useGLTF(CH + 'scooter.glb', false, true);
  const mixer = useMemo(() => new THREE.AnimationMixer(g.scene), [g]);
  const acts = useMemo(() => {
    const o: Record<string, THREE.AnimationAction> = {};
    for (const clip of g.animations) { const a = mixer.clipAction(clip); a.play(); a.setEffectiveWeight(clip.name === 'idle' ? 1 : 0); o[clip.name] = a; }
    for (const k of ['jump', 'pet', 'wave']) if (o[k]) { o[k].setLoop(THREE.LoopOnce, 1); o[k].clampWhenFinished = true; o[k].stop(); }
    return o;
  }, [g, mixer]);
  const ENT = useMemo(() => Object.entries(acts), [acts]), TGT = useRef<Record<string, number>>({});
  const wgt = useRef<Record<string, number>>({ idle: 1 }), one = useRef({ name: '', t: 0 }), m = useRef({ push: 0, stepD: 0, foot: 0, t: 0, stuck: 0, replanned: false });
  useEffect(() => { for (const s of [g.scene, sc.scene]) s.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; } }); }, [g, sc]);
  const cam = useThree(s => s.camera);
  useFrame((_, dtRaw) => {
    const dt = Math.min(dtRaw, 0.1), h = G.hero, ui = useUI.getState(), riding = ui.ride || G.shift, mm = m.current; mm.t += dt;
    // --- input: keys / joystick (camera relative) or the tap path
    IN[0] = IN[1] = 0; G.keys.forEach(addKey); let ix = IN[0], iy = IN[1];
    const joy = ui.joy; if (joy.mag > 0.02) { ix += joy.x; iy += joy.y; }
    let mag = Math.min(1, len(ix, iy)), dirx = 0, diry = 0, cap = 1;
    if (mag > 0.02) {
      G.path = null;
      const me = cam.matrixWorld.elements, fx = -me[8], fy = me[10], fl = len(fx, fy) || 1;   // camera forward on the ground (fixed-angle ortho rig)
      const l = len(ix, iy); dirx = ((fx / fl) * iy + (fy / fl) * ix) / l; diry = ((fy / fl) * iy - (fx / fl) * ix) / l;
    } else if (G.path) {
      // arrive: speed = min(max * clamp(cos(turnError), 0.15, 1), sqrt(2 * brake * dist)); switch waypoints at 0.35 m (0.06 last)
      const p = G.path; let wp = p[1];
      while (wp && len(wp[0] - h.x, wp[1] - h.y) < (p.length === 2 ? P.arriveLast : P.arriveSwitch)) { p.shift(); wp = p[1]; }
      if (!wp) { G.path = null; mag = 0; if (G.autoRide) { G.autoRide = false; useUI.getState().set({ ride: false }); } }
      else {
        let rest = len(wp[0] - h.x, wp[1] - h.y); for (let i = 2; i < p.length; i++) rest += len(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
        dirx = (wp[0] - h.x) / (len(wp[0] - h.x, wp[1] - h.y) || 1); diry = (wp[1] - h.y) / (len(wp[0] - h.x, wp[1] - h.y) || 1);
        const err = Math.atan2(Math.sin(Math.atan2(dirx, diry) - h.yaw), Math.cos(Math.atan2(dirx, diry) - h.yaw));
        const top = riding ? P.board : P.walk;
        cap = Math.min(THREE.MathUtils.clamp(Math.cos(err), 0.15, 1), Math.sqrt(2 * (riding ? P.boardBrake : P.footBrake) * rest) / top);
        mag = 1;
      }
    }
    // --- horizontal velocity
    if (riding) {
      // our scooter = their board: accel 1.8 + a 2 m/s push every 0.7 s up to 7.2, friction 0.9, brake 7; turns slower at speed
      const sp = len(h.vx, h.vy), want = mag * cap * P.board;
      let ns = sp;
      if (want > sp + 0.05) { ns += P.boardAccel * dt; mm.push -= dt; if (mm.push <= 0 && h.grounded) { ns += P.boardPush; mm.push = P.pushEvery; } }
      else if (mag < 0.02) { ns -= P.boardFriction * dt; mm.push = 0; } else ns -= P.boardBrake * dt;
      ns = THREE.MathUtils.clamp(Math.min(ns, Math.max(want, sp - P.boardBrake * dt)), 0, P.board);
      if (mag > 0.02) { const want = Math.atan2(dirx, diry), tr = THREE.MathUtils.lerp(P.boardTurnSlow, P.boardTurnFast, sp / P.board); let d = Math.atan2(Math.sin(want - h.yaw), Math.cos(want - h.yaw)); h.yaw += THREE.MathUtils.clamp(d, -tr * dt, tr * dt); }
      h.vx = Math.sin(h.yaw) * ns; h.vy = Math.cos(h.yaw) * ns;
    } else {
      const tx = dirx * mag * cap * P.walk, ty = diry * mag * cap * P.walk, dx = tx - h.vx, dy = ty - h.vy, dl = len(dx, dy);
      let rate = !h.grounded ? P.airAccel : (tx * h.vx + ty * h.vy < 0 ? P.pivotBrake : len(tx, ty) >= len(h.vx, h.vy) ? P.footAccel : P.footBrake);
      rate = Math.min(rate, h.grounded ? P.footMaxAccel : P.airMaxAccel);
      if (dl > 1e-5) { const s = Math.min(dl, rate * dt) / dl; h.vx += dx * s; h.vy += dy * s; }
      const sp = len(h.vx, h.vy);
      // yaw follows velocity above 0.3 m/s (no jitter at rest); on a tap path it also turns toward the waypoint from rest
      if (sp > 0.3 * BODY || (G.path && mag > 0)) { const want = sp > 0.3 * BODY ? Math.atan2(h.vx, h.vy) : Math.atan2(dirx, diry); h.yaw += Math.atan2(Math.sin(want - h.yaw), Math.cos(want - h.yaw)) * Math.min(1, dt * P.turn); }   // yaw only above 0.3 m/s
    }
    // --- move: no floor (the sea) blocks that axis; Rapier slides along walls
    let dx = h.vx * dt, dy = h.vy * dt;
    const step = (x: number, y: number) => { const f = floorAt(x, y); return f !== null && f <= h.z + 0.3 + (h.grounded ? 0 : 1); };   // autostep 0.3
    if (!step(h.x + dx, h.y + dy)) { if (step(h.x + dx, h.y)) dy = 0; else if (step(h.x, h.y + dy)) dx = 0; else { dx = dy = 0; } if (G.path && !dx && !dy) G.path = null; }
    let mx = 0, my = 0;
    if ((dx || dy) && body.current) { ctrl.computeColliderMovement(col.current, { x: dx, y: 0, z: -dy }); const cm = ctrl.computedMovement(); mx = cm.x; my = -cm.z; }
    h.x += mx; h.y += my;
    if (dt > 0) { const ax = mx / dt, ay = my / dt; if (len(ax, ay) < len(h.vx, h.vy) - 0.5 * BODY) { h.vx = ax; h.vy = ay; } }   // bumped: keep the real speed
    h.speed = len(mx, my) / Math.max(dt, 1e-4);
    // stuck on a tap path (pushed against something the grid missed) for 1.2 s: re-plan once from here, then give up
    if (G.path && h.speed < 0.15 * BODY) { mm.stuck += dt; if (mm.stuck > 1.2) { const end = G.path[G.path.length - 1]; mm.stuck = 0; G.path = mm.replanned ? null : findPath([h.x, h.y], [end[0], end[1]]); mm.replanned = !!G.path; } }
    else { mm.stuck = 0; if (!G.path) mm.replanned = false; }
    G.island = islandAt(h.x, h.y).n;
    // --- vertical: jump buffer 0.13, coyote 0.1, gravity 22 up / 38 down, jump cut 0.45, snap 0.35
    const floor = floorAt(h.x, h.y) ?? h.z;
    h.buf = Math.max(0, h.buf - dt); h.air += dt;
    if (h.grounded) h.air = 0;
    if (h.buf > 0 && (h.grounded || h.air < P.coyote)) {
      h.vz = Math.sqrt(2 * P.gravity * (riding ? P.ollie : P.jumpHeight)); h.grounded = false; h.air = P.coyote; h.buf = 0; mm.push = 0;
      if (!riding) one.current = { name: 'jump', t: 0 };
    }
    if (!h.grounded) {
      if (h.vz > 0 && !h.jumpHeld && h.air > P.minJumpTime + P.coyote) h.vz *= P.jumpCut ** (dt * 60);   // released early: short hop
      h.vz -= (h.vz > 0 ? P.gravity : P.fallGravity) * dt; h.vz = Math.max(h.vz, -P.maxFall); h.z += h.vz * dt;
      if (h.z <= floor) { SND.land(-h.vz); h.z = floor; h.vz = 0; h.grounded = true; }
    } else if (floor < h.z - 0.35) { h.grounded = false; h.air = 0; }      // walked off a step higher than the snap
    else h.z = damp(h.z, floor, 30, dt);                                   // snap to ground (ramps, bridge arches)
    if (h.grounded) G.groundZ = h.z;
    NEXT.x = h.x; NEXT.y = h.z; NEXT.z = -h.y; body.current?.setNextKinematicTranslation(NEXT);
    vis.current.position.set(h.x, h.z, -h.y); vis.current.rotation.y = h.yaw;   // drawn from this frame's state, not the interpolated physics body (no step lag vs the camera)
    // --- footsteps every 0.42 m (grounded, > 0.4 m/s), stone vs wood, alternate feet; scooter roll loop
    if (h.grounded && !riding && h.speed > 0.4 * BODY) { mm.stepD += h.speed * dt; if (mm.stepD >= P.stepEvery) { mm.stepD -= P.stepEvery; mm.foot ^= 1; SND.step(onBridge(h.x, h.y) ? 'wood' : 'stone', h.speed, mm.foot); } }
    else mm.stepD = 0;
    SND.roll(riding && h.grounded ? h.speed : 0);
    // --- animation weights: damp(weight, target, 10, dt), walk timeScale follows the real speed
    if (G.oneShot) { one.current = { name: G.oneShot, t: 0 }; G.oneShot = ''; }
    const os = one.current, osA = acts[os.name];
    if (osA && os.t === 0) osA.reset().play();
    if (osA) { os.t += dt; if (os.t > osA.getClip().duration * (os.name === 'jump' ? 0.85 : 1) || (os.name !== 'jump' && h.speed > 0.6 * BODY)) one.current = { name: '', t: 0 }; }
    const tgt = TGT.current, gs = h.speed; for (const n in tgt) tgt[n] = 0;
    if (riding) tgt.ride = 1;
    else if (osA && one.current.name) tgt[os.name] = 1;
    else if (!h.grounded) tgt.jump = 1;
    else { const k = THREE.MathUtils.clamp(gs / (0.5 * BODY), 0, 1); tgt.idle = 1 - k; tgt.walk = k; }
    for (const [n, a] of ENT) {
      const w = damp(wgt.current[n] ?? 0, tgt[n] ?? 0, 10, dt); wgt.current[n] = w; a.setEffectiveWeight(w);
      if (n === 'walk' || n === 'run') a.timeScale = Math.max(0.3, gs / CLIP_V[n]);
    }
    mixer.update(dt);
    scoot.current.visible = riding; heroG.current.position.y = riding ? SEAT : 0;
    if (MOTION.length < 4000 && (W.__rt?.logMotion)) MOTION.push([+performance.now().toFixed(0), +h.speed.toFixed(3), riding ? 1 : 0, +h.z.toFixed(3)]);
  });
  return <><RigidBody ref={body} type="kinematicPosition" colliders={false} position={T(G.hero.x, G.hero.y, G.hero.z)}>
    <CapsuleCollider ref={col} args={[0.8, 0.5]} position={[0, 1.35, 0]} />
  </RigidBody>
    <group ref={vis} position={T(G.hero.x, G.hero.y, G.hero.z)}>
      <group ref={heroG}><primitive object={g.scene} scale={HS} /></group>
      <group ref={scoot} visible={false}><primitive object={sc.scene} scale={HS} /></group>
    </group></>;
}
const W = window as any;


// ---------------------------------------------------------------- dog (pet), birds (take off near the hero), boat bob
export function Dog() {
  const D = WORLD.dog, g = useGLTF(CH + 'dog.glb', false, true), ref = useRef<THREE.Group>(null!);
  const mixer = useMemo(() => new THREE.AnimationMixer(g.scene), [g]);
  const acts = useMemo(() => Object.fromEntries(g.animations.map(c => { const a = mixer.clipAction(c); a.play(); a.setEffectiveWeight(c.name === 'idle' ? 1 : 0); return [c.name, a]; })), [g, mixer]);
  const w = useRef<Record<string, number>>({}), ent = useMemo(() => Object.entries(acts), [acts]);
  useEffect(() => { g.scene.traverse((o: any) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } }); }, [g]);
  useFrame((_, dt) => {
    G.dogPet = Math.max(0, G.dogPet - dt);
    const want = G.dogPet > 0 ? 'happy' : len(G.hero.x - D[0], G.hero.y - D[1]) < 4 ? 'wag' : 'idle';
    for (const [n, a] of ent) { const v = damp(w.current[n] ?? (n === 'idle' ? 1 : 0), n === want ? 1 : 0, 10, dt); w.current[n] = v; a.setEffectiveWeight(v); }
    mixer.update(dt);
    if (len(G.hero.x - D[0], G.hero.y - D[1]) < 6) { const yaw = Math.atan2(G.hero.x - D[0], G.hero.y - D[1]); ref.current.rotation.y += Math.atan2(Math.sin(yaw - ref.current.rotation.y), Math.cos(yaw - ref.current.rotation.y)) * Math.min(1, dt * 3); }
  });
  return <group ref={ref} position={T(D[0], D[1], floorAt(D[0], D[1]) ?? WORLD.islands[0].top)}><primitive object={g.scene} scale={ANIMAL_S} /></group>;
}

const FLOCKS = [{ kind: 'pigeon', n: 3 }, { kind: 'myna', n: 2 }, { kind: 'crow', n: 1 }];
function Bird({ src, home, i, fly }: { src: any; home: [number, number, number]; i: number; fly: { current: number } }) {
  const obj = useMemo(() => skClone(src.scene), [src]), ref = useRef<THREE.Group>(null!);
  const mixer = useMemo(() => new THREE.AnimationMixer(obj), [obj]);
  const acts = useMemo(() => Object.fromEntries(src.animations.map((c: THREE.AnimationClip) => { const a = mixer.clipAction(c); a.play(); a.time = Math.random() * c.duration; a.setEffectiveWeight(c.name === 'idle_peck' ? 1 : 0); return [c.name, a]; })), [src, mixer]);
  const w = useRef<Record<string, number>>({}), ent = useMemo(() => Object.entries<any>(acts), [acts]);
  useEffect(() => { obj.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } }); }, [obj]);
  const px = home[0] + Math.cos(i * 2.4) * 1.5, py = home[1] + Math.sin(i * 2.4) * 1.2;
  useFrame(({ clock }, dt) => {
    const t = clock.elapsedTime, f = fly.current, up = Math.min(1, f > 8.5 ? (10 - f) / 1.5 : f / 2), a = t * 0.5 + i * 0.9, r = 7 + i;
    const cx = home[0] + Math.cos(a) * r, cy = home[1] + Math.sin(a) * r;
    ref.current.position.set(px + (cx - px) * up, home[2] + up * (7 + (i % 3)), -(py + (cy - py) * up));
    ref.current.rotation.y = up > 0.05 ? -a : i * 1.7;
    const want = up <= 0.02 ? 'idle_peck' : f > 8.8 ? 'takeoff' : 'fly';
    for (const [n, ac] of ent) { const v = damp(w.current[n] ?? (n === 'idle_peck' ? 1 : 0), n === want ? 1 : 0, 10, dt); w.current[n] = v; ac.setEffectiveWeight(v); }
    mixer.update(RM.matches ? 0 : dt);
  });
  return <group ref={ref}><primitive object={obj} scale={ANIMAL_S} /></group>;
}
export function Birds() {
  const srcs = { pigeon: useGLTF(CH + 'pigeon.glb', false, true), myna: useGLTF(CH + 'myna.glb', false, true), crow: useGLTF(CH + 'crow.glb', false, true) } as any;
  const at = WORLD.islands[WORLD.start], home: [number, number, number] = [at.c[0] - 6, at.c[1] - 5, 0];
  home[2] = floorAt(home[0], home[1]) ?? at.top;
  const fly = useRef(0);
  useFrame((_, dt) => {
    if (len(G.hero.x - home[0], G.hero.y - home[1]) < 5 && fly.current <= 0) { fly.current = 10; task('birds'); A.play('flap', { vol: 0.4, gap: 1.2 }); }   // wings at most once per 1.2 s
    fly.current = Math.max(0, fly.current - dt);
  });
  let k = 0;
  return <>{FLOCKS.flatMap(fl => Array.from({ length: fl.n }, () => { const i = k++; return <Bird key={i} src={srcs[fl.kind]} home={home} i={i} fly={fly} />; }))}</>;
}
