import { SND } from './sound';
// UI state (zustand, like the reference) + per-frame data kept outside React so frames never re-render the HUD.

const W = window as any;
export const C = W.CITY_CONFIG, K = W.CityCore;
// named sounds: real CC0 files (sound.ts) where we have one, else the old synth in web/audio.js
export const A = { ...W.CityAudio, play: (n: string, o?: any) => (SND.has(n) ? SND.play(n, o) : W.CityAudio.play(n, o)) };
export const COARSE = matchMedia('(hover: none) and (pointer: coarse)').matches;
export const PHONE = COARSE || innerWidth < 700;
export const RM = matchMedia('(prefers-reduced-motion: reduce)');

const store = K.makeStore('city.island.v2', localStorage);
export const st = store.load();
export const save = () => store.save(st);
export const vib = (p: number | number[]) => { try { navigator.vibrate && navigator.vibrate(p); } catch (e) { /* needs a gesture */ } };

// Blender (x, y, z) -> three
export const NO_LAMP = [36, -8.4], PARK = [37.9, -8.05, 0.35];   // world x, y (+ yaw for the scooter)
export const T = (x: number, y: number, z = 0): [number, number, number] => [x, z, -y];

// shared per-frame data (mutable, read in useFrame)
export const G = {
  hero: { x: 0, y: -10, yaw: 0, vx: 0, vy: 0, z: 1, vz: 0, speed: 0, grounded: true, air: 0, buf: 0, jumpHeld: false },
  keys: new Set<string>(),
  hov: -1,                           // hovered place index (cut.ts footprint order): warm colour lift
  path: null as null | number[][],   // tap-to-walk waypoints (grid A*, path.ts)
  autoRide: false,                   // the scooter was taken for a long tap-trip: get off on arrival
  shift: false,                      // desktop Shift = ride
  oneShot: '' as string,             // 'pet' | 'wave' | 'jump': one-shot clip to blend in
  view: 'world' as 'hero' | 'world',
  glide: null as null | { t: [number, number, number]; dist: number; ms: number },
  zoom: 0,             // dolly steps from the buttons (+1 in, -1 out), consumed by the camera rig
  follow: true,
  groundZ: 1,          // grounded floor height under the hero (camera follows this, not jumps)
  dogPet: 0,
  island: 0,           // index of the island the hero is on
};

// UI state lives in ./ui/store.js (the overlay's zustand store). useUI(sel) is its hook; useUI.getState() works too.
import { ui, useUI as useUIHook } from './ui/store';
export { ui };
export const useUI: any = Object.assign(useUIHook, { getState: ui.getState, setState: ui.setState, subscribe: ui.subscribe });
export const toast = (msg: string, ms?: number) => ui.getState().toast(msg, ms);
// small tasks (pet the dog, birds) are not passport slots: a sound and a line only
export const task = (id: string) => {
  if (st.tasks[id]) return; st.tasks[id] = Date.now(); save();
  const t = C.tasks.find((t: any) => t.id === id); A.play('stamp'); vib([12, 40, 12]); if (t) toast('Done: ' + t.label);
};

// ---------------------------------------------------------------- world data from island.json (schema in island/ASSETS.md)
// Chain: islands[] {id,name,glb,cx,cy,hx,hy,r,frame}, bridges[] {path,width}, walk[], ramps[], colliders[], spots, start.
// Without islands[] (stage-1 file) the single plinth is island 0 with a pier.
export type Island = { id: string; name: string; c: [number, number]; plinth: [number, number, number]; top: number; glb: string; frame?: any };
type Path = { pts: number[][]; w: number };
export let WORLD: {
  islands: Island[]; paths: Path[]; boxes: { x0: number; x1: number; y0: number; y1: number; z: number }[];
  ramps: { x0: number; x1: number; y0: number; y1: number; z0: number; z1: number; up: string }[];
  colliders: number[][]; places: any; trees: number[][]; pier: boolean; dog: [number, number]; start: number; nBridges: number; spots: any; cam: number[] | null; taxis?: any[];
} = null as any;
export function setWorld(j: any) {
  const base = '/city-src/island/', top = j.top ?? 1;
  const islands: Island[] = j.islands
    ? j.islands.map((i: any) => ({ id: i.id, name: i.name, c: [i.cx, i.cy], plinth: [i.hx, i.hy, i.r], top, glb: base + i.glb + (j.v ? '?v=' + j.v : ''), frame: i.frame }))
    : [{ id: 'studio', name: 'My Studio', c: [0, 0], plinth: j.plinth, top, glb: base + 'assets/island.glb' }];
  const walk = j.walk || [];
  const paths: Path[] = [
    // 31 Dec: bridge floors run 1.2 m into each island and 0.6 m wider, so a board turning off a bridge mouth never drops into the thin no-floor strip at the kerb gap
    ...(j.bridges || []).map((b: any) => { const p = b.path, a = p[0], z = p[p.length - 1], dx = z[0] - a[0], dy = z[1] - a[1], l = Math.hypot(dx, dy) || 1, ux = dx / l * 1.2, uy = dy / l * 1.2;
      return { pts: [[a[0] - ux, a[1] - uy, a[2]], ...p, [z[0] + ux, z[1] + uy, z[2]]], w: b.width + 0.6 }; }),
    ...walk.filter((w: any) => w.path).map((w: any) => ({ pts: w.path, w: w.width })),
    ...(j.ramps || []).filter((r: any) => r.path).map((r: any) => ({ pts: r.path, w: r.width })),
  ];
  if (!j.islands) { const hy = j.plinth[1]; paths.push({ pts: [[0, -hy + 1, top - 0.08], [0, -hy - 8, top - 0.08]], w: 2.4 }); }   // stage-1 pier
  const boxes = walk.filter((w: any) => w.x0 != null).map((w: any) => ({ x0: w.x0, x1: w.x1, y0: w.y0, y1: w.y1, z: w.z }));
  const ramps = (j.ramps || []).filter((r: any) => r.x0 != null);
  const start = Math.max(0, islands.findIndex(i => i.id === j.start));
  const d = j.spots && j.spots.dog;
  // 1 Jan: no street light in front of Minh Hien's house (its mesh is cut in World.tsx NO_LAMP); her cream scooter is parked there instead
  const gone = (c: number[]) => Math.hypot(c[0] - NO_LAMP[0], c[1] - NO_LAMP[1]) < 0.8;
  const colliders = [...(j.colliders || []).filter((c: any[]) => c[7] !== 'brands' || !gone(c)), [PARK[0], PARK[1], 1.55, 0.3, 0.75, 0.55, PARK[2], 'brands']];
  WORLD = { islands, paths, boxes, ramps, colliders, places: j.places || {}, trees: j.trees || [], lamps: ((j.lamps || []) as number[][]).filter(l => !gone(l)), pier: !j.islands,
    dog: d ? [d.x ?? d[0], d.y ?? d[1]] : [5.5, -4.5], start, nBridges: (j.bridges || []).length, spots: j.spots || {}, cam: j.camera?.dir || null, taxis: j.taxis || [] };   // d31: taxis [{name, x, y, rz, lane}]
}
const sdBox = (x: number, y: number, hx: number, hy: number, r: number) => {
  const qx = Math.abs(x) - hx + r, qy = Math.abs(y) - hy + r;
  return Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - r;
};
export function islandAt(x: number, y: number) {
  let best = 0, bd = 1e9;
  WORLD.islands.forEach((i, n) => { const d = sdBox(x - i.c[0], y - i.c[1], i.plinth[0], i.plinth[1], i.plinth[2]); if (d < bd) { bd = d; best = n; } });
  return { n: best, d: bd };
}
// floor height (Blender z) under (x, y), or null for open sky (Hero blocks the move there, so no falling). Highest floor wins (terraces over the plinth; bridges arch).
export function floorAt(x: number, y: number): number | null {
  if (!WORLD) return null;
  let z: number | null = null;
  const up = (v: number) => { if (z === null || v > z) z = v; };
  const isl = islandAt(x, y); if (isl.d < -1.3) up(WORLD.islands[isl.n].top);   // stay inside the kerb
  for (const b of WORLD.boxes) if (x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1) up(b.z);
  for (const r of WORLD.ramps) if (x >= r.x0 && x <= r.x1 && y >= r.y0 && y <= r.y1) {
    const t = r.up === '+x' ? (x - r.x0) / (r.x1 - r.x0) : r.up === '-x' ? (r.x1 - x) / (r.x1 - r.x0) : r.up === '-y' ? (r.y1 - y) / (r.y1 - r.y0) : (y - r.y0) / (r.y1 - r.y0);
    up(r.z0 + (r.z1 - r.z0) * t);
  }
  for (const p of WORLD.paths) for (let k = 0; k + 1 < p.pts.length; k++) {
    const a = p.pts[k], b = p.pts[k + 1], dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy || 1;
    const t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / L));
    if (Math.hypot(x - a[0] - dx * t, y - a[1] - dy * t) < p.w / 2 - 0.3) up((a[2] ?? 1) + ((b[2] ?? 1) - (a[2] ?? 1)) * t);
  }
  return z;
}
export const onFloor = (x: number, y: number) => floorAt(x, y) !== null;
// shortcut: same straight-line test as stage 1 for click targets inside buildings, no path finding around them
export function inBuilding(x: number, y: number) {
  for (const b of Object.values<any>(WORLD.places)) if (Math.abs(x - b.x) < b.w / 2 + 0.3 && Math.abs(y - b.y) < b.d / 2 + 0.3) return true;
  return false;
}

// small props (posts, planters, benches): circles the hero slides round (his thin-post deflection), not Rapier boxes that stop him dead
export const isPost = (c: number[]) => Math.max(c[3], c[4]) <= 0.65;
