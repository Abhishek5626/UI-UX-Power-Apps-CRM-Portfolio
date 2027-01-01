// Hero + life, on the reference's motion numbers (island/MOTION_TEARDOWN.md). Hero, scooter, dog and birds are the chars glbs.
import * as THREE from 'three';
import { useEffect, useMemo, useRef } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import { useGLTF } from '@react-three/drei';
import { CapsuleCollider, RigidBody, useRapier } from '@react-three/rapier';
import { clone as skClone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { G, T, WORLD, PARK, isPost, useUI, floorAt, islandAt, task, A, RM } from './store';
import { SND } from './sound';
import { findPath } from './path';

const CH = '/city-src/island/assets/chars/';
// chars are real-size (1.75 m hero); the reference draws its hero big next to the landmarks, so the whole cast is scaled up
export const HS = 1.7, ANIMAL_S = 1.5;
// ride clip is baked seated on scooter.glb at the same origin (chars2.py SEAT_TOP / GRIP_*): no extra lift; grips in scooter-model metres (glTF axes)
const GRIPS = [[0.3625, 'l'], [-0.3625, 'r']] as const, GRIP_Y = 1.102, GRIP_Z = 0.435 - 0.075, WRIST_IN = 0.05;   // wrist 7.5 cm behind, 5 cm inboard of the grip centre: the fist closes on it
// the clip's arms are ~18 cm short of the grips: slide him 8 cm up the seat and lean the spine 2 x 14 deg
const SLIDE = 0.08 * HS, LEAN = 0.25;
const _v = [0, 0, 0, 0, 0].map(() => new THREE.Vector3()), _q = new THREE.Quaternion(), _pq = new THREE.Quaternion();
// turn bone b so its world direction cur points along want
const aim = (b: THREE.Object3D, cur: THREE.Vector3, want: THREE.Vector3) => {
  b.parent!.getWorldQuaternion(_pq); _q.setFromUnitVectors(cur.normalize(), want.normalize());
  b.quaternion.premultiply(_q.premultiply(_pq.clone().invert()).multiply(_pq)); b.updateMatrixWorld(true);
};
// rotate bone b by ang about a world axis
const tilt = (b: THREE.Object3D, axis: THREE.Vector3, ang: number) => {
  b.parent!.getWorldQuaternion(_pq); _q.setFromAxisAngle(axis, ang); b.quaternion.premultiply(_q.premultiply(_pq.clone().invert()).multiply(_pq)); b.updateMatrixWorld(true);
};
// 2-bone arm IK: wrist to t (world), elbow stays in the clip's bend plane; k blends from the clip pose
const armIK = (up: THREE.Object3D, lo: THREE.Object3D, hand: THREE.Object3D, t: THREE.Vector3, k: number) => {
  const [S, E, Wr, T, n] = _v; up.getWorldPosition(S); lo.getWorldPosition(E); hand.getWorldPosition(Wr); T.lerpVectors(Wr, t, k);
  const a = S.distanceTo(E), b = E.distanceTo(Wr), d = THREE.MathUtils.clamp(S.distanceTo(T), 1e-3, a + b - 1e-3), ca = (a * a + d * d - b * b) / (2 * a * d);
  const dir = T.clone().sub(S).normalize(); n.copy(E).sub(S); n.addScaledVector(dir, -n.dot(dir)).normalize();
  const E2 = S.clone().addScaledVector(dir, a * ca).addScaledVector(n, a * Math.sqrt(Math.max(0, 1 - ca * ca)));
  aim(up, E.clone().sub(S), E2.clone().sub(S)); lo.getWorldPosition(E); hand.getWorldPosition(Wr); aim(lo, Wr.clone().sub(E), T.clone().sub(E));
};
const damp = THREE.MathUtils.damp;
// clip weights: damp only reaches 0 after ~80 s, and the mixer evaluates every clip whose weight is > 0, so snap the last 0.1% to 0
const fade = (x: number, y: number, l: number, dt: number) => { const v = damp(x, y, l, dt); return y === 0 && v < 1e-3 ? 0 : v; };
// their player constant table (metres, seconds)
export const P = {
  walk: 1.9, footAccel: 7, footBrake: 11, footMaxAccel: 15, pivotBrake: 16, turn: 15, airAccel: 2.6, airMaxAccel: 6,
  jumpHeight: 0.85, gravity: 22, fallGravity: 38, maxFall: 18, jumpCut: 0.45, minJumpTime: 0.08, coyote: 0.1, buffer: 0.13,
  board: 5.2, boardAccel: 1.6, boardPush: 2, pushEvery: 0.7, boardFriction: 0.9, boardBrake: 7, boardTurnSlow: 5, boardTurnFast: 2.1, ollie: 0.55,
  stepEvery: 0.42, arriveSwitch: 0.35, arriveLast: 0.06,
};
// their numbers are for their hero; ours is BODY x taller on screen-equal zoom (HS cast x 1.15, World.tsx zoomRange), so every
// length / speed / acceleration scales by BODY: same body-heights per second, same air time, legs at the same cadence (no glide)
export const BODY = HS * 1.15;
for (const k of ['walk', 'footAccel', 'footBrake', 'footMaxAccel', 'pivotBrake', 'airAccel', 'airMaxAccel', 'jumpHeight', 'gravity', 'fallGravity', 'maxFall',
  'board', 'boardAccel', 'boardPush', 'boardFriction', 'boardBrake', 'ollie', 'stepEvery', 'arriveSwitch', 'arriveLast'] as const) P[k] *= BODY;
// walk 1.2 not the built-for 1.4: his cadence is 4.5 steps/s at 1.40 body-heights/s, our clip strides 0.38 bh vs his 0.31, so legs run 1.17x (~14% foot slip) to hit 4.1 steps/s
const CLIP_V: Record<string, number> = { walk: 1.4 * HS, run: 2.8 * HS };   // clip speeds from chars/verify.mjs: timeScale = speed / clip speed
const KEYMAP: Record<string, [number, number]> = { KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
const len = (x: number, y: number) => Math.hypot(x, y), wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)), CL = THREE.MathUtils.clamp;
const RAD = 0.4;   // his capsule radius
let POSTS: number[][] | null = null;
const MOUNT = 0.22, DISMOUNT = 0.52;   // his WH(): board pops in over 220 ms, flies off over 520 ms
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
    for (const k of ['jump_up', 'pet', 'wave', 'land']) if (o[k]) { o[k].setLoop(THREE.LoopOnce, 1); o[k].clampWhenFinished = true; o[k].stop(); }
    return o;
  }, [g, mixer]);
  const ENT = useMemo(() => Object.entries(acts), [acts]), TGT = useRef<Record<string, number>>({});
  const wgt = useRef<Record<string, number>>({ idle: 1 }), one = useRef({ name: '', t: 0 }), m = useRef({ push: 0, stepD: 0, foot: 0, t: 0, stuck: 0, replanned: false, was: false, mT: 1, dT: 1, ly: 0, lf: 0, pitch: 0, roll: 0, sq: 0, sqV: 0, wr: 0.1 });
  const arms = useMemo(() => GRIPS.map(([x, s]) => [x, ...['upperarm_', 'lowerarm_', 'hand_'].map(b => g.scene.getObjectByName(b + s)!)] as const), [g]);
  const spine = useMemo(() => ['spine_01', 'spine_02'].map(n => g.scene.getObjectByName(n)!), [g]);
  // d31: bind-pose copies of every bone the seated lean / grip IK touches; restored before each mixer.update so the extra rotation never piles up frame on frame (rider fell flat in turns)
  const rest = useMemo(() => [...spine, ...arms.flatMap(([, u, l, h]) => [u, l, h])].map(b => [b, b.quaternion.clone()] as const), [spine, arms]);
  const wheels = useMemo(() => ['wheel_F', 'wheel_R'].map(n => sc.scene.getObjectByName(n)).filter(Boolean) as THREE.Object3D[], [sc]), poof = useRef<THREE.InstancedMesh>(null!);
  useEffect(() => { sc.scene.updateMatrixWorld(true); if (wheels[0]) { const b = new THREE.Box3().setFromObject(wheels[0]); m.current.wr = Math.max(0.02, (b.max.y - b.min.y) / 2); } }, [sc, wheels]);
  useEffect(() => { for (const s of [g.scene, sc.scene]) s.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; overHalo(o); } }); }, [g, sc]);
  const cam = useThree(s => s.camera);
  useFrame((_, dtRaw) => {
    const dt = Math.min(dtRaw, 0.1), h = G.hero, ui = useUI.getState(), riding = ui.ride || G.shift, mm = m.current; mm.t += dt;
    // --- mount / dismount (his NO / PO): roll straight off at >= 2.2 m/s, step off keeping 0.55 of the board speed
    if (riding !== mm.was) {
      mm.was = riding; const sp = len(h.vx, h.vy);
      if (riding) { if (sp > 0.3 * BODY) h.yaw = Math.atan2(h.vx, h.vy); const b = Math.max(sp, 2.2 * BODY); h.vx = Math.sin(h.yaw) * b; h.vy = Math.cos(h.yaw) * b; mm.push = 0; mm.mT = 0; mm.dT = DISMOUNT; acts.jump_up?.reset().play(); SND.play('pop'); }
      else { h.vx = Math.sin(h.yaw) * sp * 0.55; h.vy = Math.cos(h.yaw) * sp * 0.55; mm.dT = 0; mm.mT = MOUNT; }
    }
    mm.mT += dt; mm.dT += dt;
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
        if (riding && p[2]) {   // d31: brake BEFORE a corner (was after): corner speed from the turn angle, eased in over the distance to it, so the board doesn't swing wide onto a kerb edge
          const ax = wp[0] - h.x, ay = wp[1] - h.y, bx = p[2][0] - wp[0], by = p[2][1] - wp[1], la = len(ax, ay) || 1, lb = len(bx, by) || 1;
          const turn = Math.acos(THREE.MathUtils.clamp((ax * bx + ay * by) / (la * lb), -1, 1)), vc = top * THREE.MathUtils.clamp(1 - turn / 1.9, 0.32, 1);
          cap = Math.min(cap, Math.sqrt(vc * vc + 2 * P.boardBrake * la) / top);
        }
        mag = 1;
      }
    }
    // --- horizontal velocity
    if (riding) {
      // our scooter = their board: accel 1.8 + a 2 m/s push every 0.7 s up to 7.2, friction 0.9, brake 7; turns slower at speed
      const sp = len(h.vx, h.vy), want = mag * cap * P.board;
      // steering toward the input at lerp(5, 2.1, speed/top) rad/s, x0.35 in the air; more than 2 rad off = brake, not a U-turn
      // shortcut: below 0.5 body/s it turns instead of braking (else a stopped board pushed backwards never turns); his exact low-speed rule unread
      const d = mag > 0.02 ? wrap(Math.atan2(dirx, diry) - h.yaw) : 0, rev = Math.abs(d) > 2 && sp > 0.5 * BODY;
      let ns = sp;
      if (rev) ns -= P.boardBrake * dt;
      else if (want > sp + 0.05) { ns += P.boardAccel * dt; mm.push -= dt; if (mm.push <= 0 && h.grounded) { ns += P.boardPush; mm.push = P.pushEvery; } }
      else if (mag < 0.02) { ns -= P.boardFriction * dt; mm.push = 0; } else ns -= P.boardBrake * dt;
      ns = CL(rev || mag < 0.02 ? ns : Math.min(ns, Math.max(want, sp - P.boardBrake * dt)), 0, P.board);
      if (mag > 0.02 && !rev) { const tr = THREE.MathUtils.lerp(P.boardTurnSlow, P.boardTurnFast, sp / P.board) * (h.grounded ? 1 : 0.35); h.yaw += CL(d, -tr * dt, tr * dt); }
      h.vx = Math.sin(h.yaw) * ns; h.vy = Math.cos(h.yaw) * ns;
    } else {
      const tx = dirx * mag * cap * P.walk, ty = diry * mag * cap * P.walk, dx = tx - h.vx, dy = ty - h.vy, dl = len(dx, dy);
      const sp = len(h.vx, h.vy), pivot = h.grounded && mag > 0.02 && sp > 1.2 * BODY && (dirx * h.vx + diry * h.vy) / sp < -0.5;   // sharp reversal: stop fast, no sliding U-turn
      let rate = !h.grounded ? P.airAccel : pivot ? P.pivotBrake : (tx * h.vx + ty * h.vy >= 0 && len(tx, ty) >= sp ? P.footAccel : P.footBrake);
      rate = Math.min(rate, h.grounded ? P.footMaxAccel : P.airMaxAccel);
      if (dl > 1e-5) { const s = Math.min(dl, rate * dt) / dl; h.vx += dx * s; h.vy += dy * s; }
      // body faces the INPUT (not the velocity): yaw += clamp(diff * min(1, dt*30), +-15 rad/s * dt)
      if (mag > 0.02) h.yaw += CL(wrap(Math.atan2(dirx, diry) - h.yaw) * Math.min(1, dt * 30), -P.turn * dt, P.turn * dt);
    }
    // --- move: no floor (open sky) blocks that axis; Rapier slides along walls
    // posts: steer the move round them (his slide-around deflection), keeping the speed; on the board the yaw bends with it
    POSTS ||= WORLD.colliders.filter(isPost);
    for (const c of POSTS) {
      const ox = h.x - c[0], oy = h.y - c[1], R = RAD + Math.max(c[3], c[4]), d = len(ox, oy);
      if (d > R + 0.6 * BODY || d < 1e-4) continue;
      const nx = ox / d, ny = oy / d, vn = h.vx * nx + h.vy * ny, sp = len(h.vx, h.vy);
      if (vn >= 0 || sp < 1e-3) continue;
      let tx = h.vx - vn * nx, ty = h.vy - vn * ny; if (len(tx, ty) < 0.05 * sp) { tx = -ny * sp; ty = nx * sp; }   // dead-on: go round the left
      const k = CL(1 - (d - R) / (0.6 * BODY), 0, 1), tl = len(tx, ty), bx = tx / tl * sp, by = ty / tl * sp;
      h.vx += (bx - h.vx) * k; h.vy += (by - h.vy) * k; const nl = len(h.vx, h.vy) || 1; h.vx *= sp / nl; h.vy *= sp / nl;   // bend, never brake
      // no yaw bend here on the board: it fought the steering (-8 vs +5 rad/s) = scooter pinned on a post and a twitch on mount; the bump rule below turns it to the real movement
    }
    let dx = h.vx * dt, dy = h.vy * dt;
    const step = (x: number, y: number) => { const f = floorAt(x, y); return f !== null && f <= h.z + 0.3 + (h.grounded ? 0 : 1); };   // autostep 0.3
    if (!step(h.x + dx, h.y + dy)) { if (step(h.x + dx, h.y)) dy = 0; else if (step(h.x, h.y + dy)) dx = 0; else { dx = dy = 0; } if (G.path && !dx && !dy) G.path = null; }
    let mx = 0, my = 0;
    if ((dx || dy) && body.current) { ctrl.computeColliderMovement(col.current, { x: dx, y: 0, z: -dy }); const cm = ctrl.computedMovement(); mx = cm.x; my = -cm.z; }
    h.x += mx; h.y += my;
    for (const c of POSTS) { const ox = h.x - c[0], oy = h.y - c[1], R = RAD + Math.max(c[3], c[4]), d = len(ox, oy); if (d < R && d > 1e-4) { h.x = c[0] + ox / d * R; h.y = c[1] + oy / d * R; } }
    if (dt > 0) { const ax = mx / dt, ay = my / dt; if (len(ax, ay) < len(h.vx, h.vy) - 0.5 * BODY) { h.vx = ax; h.vy = ay; if (riding && len(ax, ay) > 0.3 * BODY) h.yaw += CL(wrap(Math.atan2(ax, ay) - h.yaw), -8 * dt, 8 * dt); } }   // bumped: keep the real speed
    h.speed = len(mx, my) / Math.max(dt, 1e-4);
    // stuck on a tap path (pushed against something the grid missed) for 1.2 s: re-plan once from here, then give up
    if (G.path && h.speed < 0.15 * BODY) { mm.stuck += dt; if (mm.stuck > 1.2) { const end = G.path[G.path.length - 1]; mm.stuck = 0; G.path = mm.replanned ? null : findPath([h.x, h.y], [end[0], end[1]]); mm.replanned = !!G.path; } }
    else { mm.stuck = 0; if (!G.path) mm.replanned = false; }
    G.island = islandAt(h.x, h.y).n;
    SND.amb(WORLD.islands[G.island]?.id);
    // --- vertical: jump buffer 0.13, coyote 0.1, gravity 22 up / 38 down, jump cut 0.45, snap 0.35
    const floor = floorAt(h.x, h.y) ?? h.z;
    h.buf = Math.max(0, h.buf - dt); h.air += dt;
    if (h.grounded) h.air = 0;
    if (h.buf > 0 && (h.grounded || h.air < P.coyote)) {
      h.vz = Math.sqrt(2 * P.gravity * (riding ? P.ollie : P.jumpHeight)); h.grounded = false; h.air = P.coyote; h.buf = 0; mm.push = 0; mm.sqV -= 1.6;
      if (!riding) one.current = { name: 'jump_up', t: 0 };
    }
    if (!h.grounded) {
      if (h.vz > 0 && !h.jumpHeld && h.air > P.minJumpTime + P.coyote) h.vz *= P.jumpCut ** (dt * 60);   // released early: short hop
      h.vz -= (h.vz > 0 ? P.gravity : P.fallGravity) * dt; h.vz = Math.max(h.vz, -P.maxFall); h.z += h.vz * dt;
      if (h.z <= floor) { SND.land(-h.vz); mm.sqV += Math.min(-h.vz / BODY, 12) * 0.22; h.z = floor; h.vz = 0; h.grounded = true; }
    } else if (floor < h.z - 0.35) { h.grounded = false; h.air = 0; }      // walked off a step higher than the snap
    else h.z = damp(h.z, floor, 30, dt);                                   // snap to ground (ramps, bridge arches)
    if (h.grounded) G.groundZ = h.z;
    NEXT.x = h.x; NEXT.y = h.z; NEXT.z = -h.y; body.current?.setNextKinematicTranslation(NEXT);
    vis.current.position.set(h.x, h.z, -h.y);   // drawn from this frame's state, not the interpolated physics body (no step lag vs the camera)
    // --- procedural pose on the clips (his PH()): lean with acceleration + speed, bank into turns, squash spring on jump / land. His units = ours / BODY
    const id = 1 / Math.max(dt, 1e-4), yr = wrap(h.yaw - mm.ly) * id, fw = h.vx * Math.sin(h.yaw) + h.vy * Math.cos(h.yaw), af = (fw - mm.lf) * id, sB = h.speed / BODY; mm.ly = h.yaw; mm.lf = fw;
    mm.pitch = damp(mm.pitch, CL(af / BODY * 0.022 + sB * 0.012, -0.22, 0.28), 8, dt);
    mm.roll = damp(mm.roll, CL(yr * sB * (riding ? 0.05 : 0.025), -0.35, 0.35), 8, dt);   // + = head to his right; our yaw grows clockwise
    mm.sqV += (-260 * mm.sq - 16 * mm.sqV) * dt; mm.sq = CL(mm.sq + mm.sqV * dt, -0.18, 0.28);
    // model faces local +Z and game y = -three z, so the three-space yaw is PI - yaw (plain yaw mirrored every N/S move)
    vis.current.rotation.set(0, Math.PI - h.yaw, mm.roll, 'YXZ'); heroG.current.rotation.x = riding ? 0 : mm.pitch;   // seated: no board lean, else the hips slide on the seat
    heroG.current.scale.set(1 + mm.sq * 0.5, 1 - mm.sq, 1 + mm.sq * 0.5);
    // --- footsteps every 0.42 m (grounded, > 0.4 m/s), stone vs wood, alternate feet; scooter roll loop
    if (h.grounded && !riding && h.speed > 0.4 * BODY) { mm.stepD += h.speed * dt; if (mm.stepD >= P.stepEvery) { mm.stepD -= P.stepEvery; mm.foot ^= 1; SND.step(onBridge(h.x, h.y) ? 'wood' : 'stone', h.speed, mm.foot); } }
    else mm.stepD = 0;
    SND.roll(riding && h.grounded ? h.speed : 0);
    // --- animation weights: damp(weight, target, 10, dt), walk timeScale follows the real speed
    if (G.oneShot) { one.current = { name: G.oneShot, t: 0 }; G.oneShot = ''; }
    const os = one.current, osA = acts[os.name];
    if (osA && os.t === 0) osA.reset().play();
    if (osA) { os.t += dt; if (os.t > osA.getClip().duration * (os.name === 'jump_up' ? 0.85 : 1) || (os.name !== 'jump_up' && h.speed > 0.6 * BODY)) one.current = { name: '', t: 0 }; }
    const tgt = TGT.current, gs = h.speed; for (const n in tgt) tgt[n] = 0;
    if (riding && mm.mT < MOUNT) tgt.jump_up = 1;   // the hop onto the deck
    else if (riding) { tgt.ride = 1; const l = CL(mm.roll / 0.35, -1, 1); tgt.ride_lean_R = Math.max(0, l); tgt.ride_lean_L = Math.max(0, -l); tgt.ride = 1 - Math.abs(l); }
    else if (osA && one.current.name) tgt[os.name] = 1;
    else if (!h.grounded) tgt.fall = 1;
    else { const k = THREE.MathUtils.clamp(gs / (0.5 * BODY), 0, 1); tgt.idle = 1 - k; tgt.walk = k; }
    for (const [n, a] of ENT) {
      const w = fade(wgt.current[n] ?? 0, tgt[n] ?? 0, n.startsWith('ride') ? 14 : n === 'fall' || n === 'jump_up' ? 12 : 10, dt);   /* his blends: board 14, air 12, rest 10 */ wgt.current[n] = w; a.setEffectiveWeight(w);
      if (n === 'walk' || n === 'run') a.timeScale = Math.max(0.3, gs / CLIP_V[n]);
    }
    for (const [b, q] of rest) b.quaternion.copy(q);
    mixer.update(dt);
    // --- scooter (his WH()): pops in under the feet, ease-out cubic; on dismount stays put, arcs up, flips, shrinks, then a dust poof
    const sg = scoot.current, me = 1 - (1 - CL(mm.mT / MOUNT, 0, 1)) ** 3, f = CL(mm.dT / DISMOUNT, 0, 1);
    if (riding) {
      sg.position.copy(vis.current.position); sg.position.y += (1 - me) * 0.5 * BODY; sg.rotation.set(0, Math.PI - h.yaw, mm.roll + (1 - me) * Math.PI, 'YXZ'); sg.scale.setScalar(0.6 + 0.4 * me);
      for (const w of wheels) w.rotation.x += len(h.vx, h.vy) / mm.wr * dt;
    } else if (f < 1) {
      sg.position.y = vis.current.position.y + Math.sin(Math.PI * Math.min(f * 1.3, 1)) * 0.55 * BODY; sg.rotation.z = mm.roll + f * Math.PI * 2;
      const k = CL((f - 0.6) / 0.4, 0, 1); sg.scale.setScalar(1 - k * k * (3 - 2 * k));
      if (mm.dT + dt >= DISMOUNT) { mm.dT = DISMOUNT; puff(sg.position.x, vis.current.position.y, sg.position.z); }
    }
    sg.visible = riding || f < 1;
    heroG.current.position.y = riding ? Math.sin(Math.PI * me) * 0.2 * BODY : 0; heroG.current.position.z = riding ? SLIDE * me : 0;
    const ak = riding ? CL((wgt.current.ride ?? 0) + (wgt.current.ride_lean_L ?? 0) + (wgt.current.ride_lean_R ?? 0), 0, 1) * me : 0;
    if (ak > 0.01) { sg.updateMatrixWorld(true); const F = sc.scene; F.getWorldDirection(_v[4]); _v[4].crossVectors(F.up, _v[4]).normalize();   // seated reach: lean the spine forward, then IK the hands onto the grips
      for (const b of spine) tilt(b, _v[4], LEAN * ak);
      for (const [x, up, lo, hd] of arms) armIK(up, lo, hd, F.localToWorld(_v[4].set(x - Math.sign(x) * WRIST_IN, GRIP_Y, GRIP_Z)).clone(), ak); }
    stepPuffs(poof.current, dt);
    if (MOTION.length < 4000 && (W.__rt?.logMotion)) MOTION.push([+performance.now().toFixed(0), +h.speed.toFixed(3), riding ? 1 : 0, +h.z.toFixed(3)]);
  });
  return <><RigidBody ref={body} type="kinematicPosition" colliders={false} position={T(G.hero.x, G.hero.y, G.hero.z)}>
    <CapsuleCollider ref={col} args={[0.8, RAD]} position={[0, 1.25, 0]} />
  </RigidBody>
    <group ref={vis} position={T(G.hero.x, G.hero.y, G.hero.z)}>
      <group ref={heroG}><primitive object={g.scene} scale={HS} /></group>
    </group>
    <group ref={scoot} visible={false}><primitive object={sc.scene} scale={HS} /></group>
    <instancedMesh ref={poof} args={[undefined, undefined, PUFFS.length]} frustumCulled={false}><icosahedronGeometry args={[0.22 * BODY, 1]} /><meshStandardMaterial color="#efe7da" roughness={1} /></instancedMesh></>;
}
// dust poof: 6 puffs per poof, one instanced mesh of 48; scale grows then shrinks to 0 (no alpha, no sorting)
const PUFFS = Array.from({ length: 48 }, () => ({ x: 0, y: 0, z: 0, vx: 0, vz: 0, t: 1 })), PUFF_LIFE = 0.5, PM = new THREE.Matrix4(), PQ = new THREE.Quaternion(), PV = new THREE.Vector3(), PS = new THREE.Vector3();
let puffI = 0;
function puff(x: number, y: number, z: number) {
  for (let k = 0; k < 6; k++) { const p = PUFFS[puffI++ % PUFFS.length], a = k * Math.PI / 3 + Math.random() * 0.5; Object.assign(p, { x, y: y + 0.15 * BODY, z, vx: Math.sin(a) * 1.1 * BODY, vz: Math.cos(a) * 1.1 * BODY, t: 0 }); }
}
function stepPuffs(im: THREE.InstancedMesh, dt: number) {
  if (!im) return;
  PUFFS.forEach((p, i) => {
    p.t += dt; const u = Math.min(p.t / PUFF_LIFE, 1), s = u < 1 ? Math.sin(Math.PI * Math.sqrt(u)) * (0.6 + 0.6 * u) : 0, drag = Math.exp(-5 * dt);
    p.vx *= drag; p.vz *= drag; p.x += p.vx * dt; p.z += p.vz * dt; p.y += 0.35 * BODY * dt * (1 - u);
    im.setMatrixAt(i, PM.compose(PV.set(p.x, p.y, p.z), PQ, PS.setScalar(s)));
  });
  im.instanceMatrix.needsUpdate = true;
}
const W = window as any;


// ---------------------------------------------------------------- dog (pet), birds (take off near the hero), boat bob
// perf: animals well off screen (margin covers their shadow) skip the mixer, the skinning and the draw; frustumCulled is off on skinned meshes
const SV = new THREE.Vector3();
const onScreen = (o: THREE.Object3D, cam: THREE.Camera) => { SV.setFromMatrixPosition(o.matrixWorld).project(cam); return Math.abs(SV.x) < 1.4 && Math.abs(SV.y) < 1.4; };
// Minh Hien's dog is a small white dog: fur is vertex colour (cream 226,212,184 + brown 139,65,23, eyes/nose ~5,3,2), so recolour a cloned geometry; eyes/nose stay dark
const FUR = [244 / 255, 241 / 255, 234 / 255];
function whiteDog(o: THREE.Object3D) {
  o.traverse((m: any) => {
    const c0 = m.isMesh && m.geometry.attributes.color; if (!c0) return;
    m.geometry = m.geometry.clone(); const c = m.geometry.attributes.color;
    for (let i = 0; i < c.count; i++) { const r = c.getX(i); if (r < 0.2) continue; const k = r / (r > 0.7 ? 226 / 255 : 139 / 255); c.setXYZ(i, Math.min(1, FUR[0] * k), Math.min(1, FUR[1] * k), Math.min(1, FUR[2] * k)); }
    c.needsUpdate = true;
  });
  return o;
}
// 1 Jan: a cream copy of the hero's scooter parked at Minh Hien's kerb (collider in store.ts PARK); the red paint is vertex colour, so recolour a cloned geometry, dark seat/tyres/chrome stay
const CREAM = [0.86, 0.77, 0.58];
export function ParkedScooter() {
  const sc = useGLTF(CH + 'scooter.glb', false, true);
  const obj = useMemo(() => { const o = skClone(sc.scene); o.traverse((m: any) => {
    if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
    if (m.material.name !== 'PaletteMaterial') return;
    m.geometry = m.geometry.clone(); const c = m.geometry.attributes.color;
    for (let i = 0; i < c.count; i++) { const r = c.getX(i), g = c.getY(i), b = c.getZ(i); if (r < 0.1 || r < 3 * Math.max(g, b)) continue; const k = Math.min(1, r / 0.58); c.setXYZ(i, CREAM[0] * k, CREAM[1] * k, CREAM[2] * k); }
    c.needsUpdate = true; }); return o; }, [sc]);
  return <group position={T(PARK[0], PARK[1], floorAt(PARK[0], PARK[1]) ?? WORLD.islands[0].top)} rotation={[0, PARK[2], 0]}><primitive object={obj} scale={HS} /></group>;
}
// characters draw after the additive lamp/bulb halos (renderOrder 5-6, no depth write), so a glow never washes over a face or shirt
// forceSinglePass: a transparent DoubleSide material is otherwise drawn twice with needsUpdate flipped each pass = a program re-check every frame
export function overHalo(o: any) { o.renderOrder = 7; o.material.transparent = true; o.material.forceSinglePass = true; }
export function Dog() {
  const D = WORLD.dog, g = useGLTF(CH + 'dog.glb', false, true), ref = useRef<THREE.Group>(null!);
  const obj = g.scene;
  const mixer = useMemo(() => new THREE.AnimationMixer(obj), [obj]);
  const acts = useMemo(() => Object.fromEntries(g.animations.map(c => { const a = mixer.clipAction(c); a.play(); a.setEffectiveWeight(c.name === 'idle' ? 1 : 0); return [c.name, a]; })), [g, mixer]);
  const w = useRef<Record<string, number>>({}), ent = useMemo(() => Object.entries(acts), [acts]);
  useEffect(() => { obj.traverse((o: any) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; overHalo(o); } }); skipHidden(obj, ref); }, [obj]);
  const P = useRef<[number, number]>([D[0], D[1]]);
  useFrame(({ camera }, dt) => {
    G.dogPet = Math.max(0, G.dogPet - dt);
    // d31: the dog trots up to you when you are near its plaza (<= 11 m from its spot), stops ~1.4 m off, wanders home when you leave
    const p = P.current, hx = G.hero.x, hy = G.hero.y, near = len(hx - D[0], hy - D[1]) < 11;
    const tx = near ? hx : D[0], ty = near ? hy : D[1], dx = tx - p[0], dy = ty - p[1], d = len(dx, dy), stop = near ? 1.4 : 0.05;
    let v = 0;
    if (d > stop) { v = Math.min(near ? 3.2 : 1.6, (d - stop) * 2.2); const nx = p[0] + dx / d * v * dt, ny = p[1] + dy / d * v * dt; if (floorAt(nx, ny) != null) { p[0] = nx; p[1] = ny; } }
    (G as any).dog = p;
    const want = G.dogPet > 0 ? 'happy' : v > 0.25 ? 'walk' : near ? 'wag' : 'idle';
    for (const [n, a] of ent) { const k = fade(w.current[n] ?? (n === 'idle' ? 1 : 0), n === want ? 1 : 0, 10, dt); w.current[n] = k; a.setEffectiveWeight(k); if (n === 'walk') a.timeScale = Math.max(0.6, v / 1.4); }
    const g = ref.current, z = floorAt(p[0], p[1]); g.position.set(p[0], z ?? g.position.y, -p[1]);
    g.visible = onScreen(g, camera); if (g.visible) mixer.update(dt);
    const yaw = v > 0.25 ? Math.atan2(dx, -dy) : Math.atan2(hx - p[0], p[1] - hy);   // model forward +Z; game y = -three z
    if (near || v > 0.25) g.rotation.y += Math.atan2(Math.sin(yaw - g.rotation.y), Math.cos(yaw - g.rotation.y)) * Math.min(1, dt * 6);
  });
  return <group ref={ref} position={T(D[0], D[1], floorAt(D[0], D[1]) ?? WORLD.islands[0].top)}><primitive object={obj} scale={ANIMAL_S} /></group>;
}

// d31: Minh Hien's small dog - sits at her door (world x, y), wags and turns to the hero when he is near; no walking off
export function SmallDog({ at }: { at: [number, number] }) {
  const g = useGLTF(CH + 'dog.glb', false, true), obj = useMemo(() => whiteDog(skClone(g.scene)), [g]), ref = useRef<THREE.Group>(null!);
  const mixer = useMemo(() => new THREE.AnimationMixer(obj), [obj]);
  const acts = useMemo(() => Object.fromEntries(g.animations.map(c => { const a = mixer.clipAction(c); a.play(); a.setEffectiveWeight(c.name === 'sit' ? 1 : 0); return [c.name, a]; })), [g, mixer]);
  const w = useRef<Record<string, number>>({}), ent = useMemo(() => Object.entries(acts), [acts]), bark = useRef(false);
  useEffect(() => { obj.traverse((o: any) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; overHalo(o); } }); skipHidden(obj, ref); }, [obj]);
  useFrame(({ camera }, dt) => {
    const P2 = G as any; P2.dog2Pet = Math.max(0, (P2.dog2Pet || 0) - dt);
    const d = len(G.hero.x - at[0], G.hero.y - at[1]), want = P2.dog2Pet > 0 ? 'happy' : d < 5 ? 'wag' : 'sit';
    if (d < 4.5 && !bark.current) { bark.current = true; A.play('bark', { vol: 0.28, gap: 1 }); setTimeout(() => A.play('bark', { vol: 0.22, gap: 0.4 }), 450); }   // d31: a little hello when you reach her door
    if (d > 7) bark.current = false;
    for (const [n, a] of ent) { const v = fade(w.current[n] ?? (n === 'sit' ? 1 : 0), n === want ? 1 : 0, 8, dt); w.current[n] = v; a.setEffectiveWeight(v); }
    ref.current.visible = onScreen(ref.current, camera); if (ref.current.visible) mixer.update(dt);
    { const yaw = d < 8 ? Math.atan2(G.hero.x - at[0], at[1] - G.hero.y) : 0; ref.current.rotation.y += Math.atan2(Math.sin(yaw - ref.current.rotation.y), Math.cos(yaw - ref.current.rotation.y)) * Math.min(1, dt * 4); }
  });
  return <group ref={ref} position={T(at[0], at[1], floorAt(at[0], at[1]) ?? WORLD.islands[0].top)}><primitive object={obj} scale={ANIMAL_S * 0.62} /></group>;
}

const FLOCKS = [{ kind: 'pigeon', n: 3 }, { kind: 'myna', n: 2 }, { kind: 'crow', n: 1 }];
// perf: an animal hidden off screen skips its bone matrices too (~170 bones); the moving parent forces a full update the frame it shows again
function skipHidden(o: THREE.Object3D, g: { current: THREE.Object3D }) { o.updateMatrixWorld = function (f?: boolean) { if (g.current?.visible !== false) THREE.Object3D.prototype.updateMatrixWorld.call(this, f); }; }
function Bird({ src, home, i, fly }: { src: any; home: [number, number, number]; i: number; fly: { current: number } }) {
  const obj = useMemo(() => skClone(src.scene), [src]), ref = useRef<THREE.Group>(null!);
  const mixer = useMemo(() => new THREE.AnimationMixer(obj), [obj]);
  const acts = useMemo(() => Object.fromEntries(src.animations.map((c: THREE.AnimationClip) => { const a = mixer.clipAction(c); a.play(); a.time = Math.random() * c.duration; a.setEffectiveWeight(c.name === 'idle_peck' ? 1 : 0); return [c.name, a]; })), [src, mixer]);
  const w = useRef<Record<string, number>>({}), ent = useMemo(() => Object.entries<any>(acts), [acts]);
  useEffect(() => { obj.traverse((o: any) => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } }); skipHidden(obj, ref); }, [obj]);
  const px = home[0] + Math.cos(i * 2.4) * 1.5, py = home[1] + Math.sin(i * 2.4) * 1.2;
  useFrame(({ clock, camera }, dt) => {
    const t = clock.elapsedTime, f = fly.current, up = Math.min(1, f > 8.5 ? (10 - f) / 1.5 : f / 2), a = t * 0.5 + i * 0.9, r = 7 + i;
    const cx = home[0] + Math.cos(a) * r, cy = home[1] + Math.sin(a) * r;
    const g = ref.current, ox = g.position.x, oz = g.position.z;
    g.position.set(px + (cx - px) * up, home[2] + up * (7 + (i % 3)), -(py + (cy - py) * up));
    const dx = g.position.x - ox, dz = g.position.z - oz;   // face the way it actually travels (model forward = +Z, like the dog); was -a, which flew sideways/backwards
    if (up > 0.05 && dx * dx + dz * dz > 1e-8) { const yaw = Math.atan2(dx, dz); g.rotation.y += Math.atan2(Math.sin(yaw - g.rotation.y), Math.cos(yaw - g.rotation.y)) * Math.min(1, dt * 8); }
    const want = up <= 0.02 ? 'idle_peck' : f > 8.8 ? 'takeoff' : 'fly';
    for (const [n, ac] of ent) { const v = fade(w.current[n] ?? (n === 'idle_peck' ? 1 : 0), n === want ? 1 : 0, 10, dt); w.current[n] = v; ac.setEffectiveWeight(v); }
    g.visible = onScreen(g, camera); if (g.visible) mixer.update(RM.matches ? 0 : dt);
  });
  return <group ref={ref} rotation-y={i * 1.7}><primitive object={obj} scale={ANIMAL_S} /></group>;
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
