// UI state (zustand, like the reference) + per-frame data kept outside React so frames never re-render the HUD.
import { create } from 'zustand';

const W = window as any;
export const C = W.CITY_CONFIG, K = W.CityCore, A = W.CityAudio;
export const COARSE = matchMedia('(hover: none) and (pointer: coarse)').matches;
export const PHONE = COARSE || innerWidth < 700;
export const RM = matchMedia('(prefers-reduced-motion: reduce)');

const store = K.makeStore('city.island.v2', localStorage);
export const st = store.load();
export const save = () => store.save(st);
export const vib = (p: number | number[]) => { try { navigator.vibrate && navigator.vibrate(p); } catch (e) { /* needs a gesture */ } };

// Blender (x, y, z) -> three
export const T = (x: number, y: number, z = 0): [number, number, number] => [x, z, -y];

// shared per-frame data (mutable, read in useFrame)
export const G = {
  hero: { x: 0, y: -10, yaw: 0, target: null as null | [number, number], speed: 0, jump: 0 },
  keys: new Set<string>(),
  joy: { x: 0, y: 0 },
  run: false,
  glide: null as null | { t: [number, number, number]; dist: number; ms: number },
  zoom: 0,             // dolly steps from the buttons (+1 in, -1 out), consumed by the camera rig
  follow: true,
  birdsUp: 0,
  dogPet: 0,
  island: 0,           // index of the island the hero is on
};

type Prox = null | { id: string; label: string };
type UI = {
  loaded: number; total: number; ready: boolean;
  welcome: boolean; menu: boolean; work: boolean; passport: boolean;
  panel: null | string; prox: Prox; dusk: boolean; sound: boolean; view: 'hero' | 'world';
  toast: string; tick: number; content: any;
  set: (p: Partial<UI>) => void;
};
export const useUI = create<UI>()(set => ({
  loaded: 0, total: 1, ready: false,
  welcome: false, menu: false, work: false, passport: false,
  panel: null, prox: null, dusk: false, sound: false, view: 'world',
  toast: '', tick: 0, content: null,
  set: p => set(p),
}));

let toastT = 0;
export function toast(msg: string, ms = 2600) {
  useUI.getState().set({ toast: msg }); clearTimeout(toastT);
  toastT = window.setTimeout(() => useUI.getState().set({ toast: '' }), ms);
}
export function award(kind: 'stamp' | 'task', id: string, label: string) {
  const bag = kind === 'stamp' ? st.stamps : st.tasks;
  if (bag[id]) return;
  bag[id] = Date.now(); save(); A.play('stamp'); vib([12, 40, 12]);
  const pr = K.progress(st);
  toast(`${kind === 'stamp' ? 'Stamped' : 'Done'}: ${label} · ${pr.done}/${pr.total}`);
  useUI.getState().set({ tick: Date.now() });
  if (pr.complete && !st.completeSeen) { st.completeSeen = true; save(); setTimeout(() => useUI.getState().set({ passport: true }), 1400); }
}
export const task = (id: string) => { const t = C.tasks.find((t: any) => t.id === id); if (t) award('task', id, t.label); };

// ---------------------------------------------------------------- world data from island.json (schema in island/ASSETS.md)
// Chain: islands[] {id,name,glb,cx,cy,hx,hy,r,frame}, bridges[] {path,width}, walk[], ramps[], colliders[], spots, start.
// Without islands[] (stage-1 file) the single plinth is island 0 with a pier.
export type Island = { id: string; name: string; c: [number, number]; plinth: [number, number, number]; top: number; glb: string; frame?: any };
type Path = { pts: number[][]; w: number };
export let WORLD: {
  islands: Island[]; paths: Path[]; boxes: { x0: number; x1: number; y0: number; y1: number; z: number }[];
  ramps: { x0: number; x1: number; y0: number; y1: number; z0: number; z1: number; up: string }[];
  colliders: number[][]; places: any; trees: number[][]; pier: boolean; dog: [number, number]; start: number;
} = null as any;
export function setWorld(j: any) {
  const base = '/city-src/island/assets/', top = j.top ?? 1;
  const islands: Island[] = j.islands
    ? j.islands.map((i: any) => ({ id: i.id, name: i.name, c: [i.cx, i.cy], plinth: [i.hx, i.hy, i.r], top, glb: base + i.glb, frame: i.frame }))
    : [{ id: 'studio', name: 'My Studio', c: [0, 0], plinth: j.plinth, top, glb: base + 'island.glb' }];
  const walk = j.walk || [];
  const paths: Path[] = [
    ...(j.bridges || []).map((b: any) => ({ pts: b.path, w: b.width })),
    ...walk.filter((w: any) => w.path).map((w: any) => ({ pts: w.path, w: w.width })),
    ...(j.ramps || []).filter((r: any) => r.path).map((r: any) => ({ pts: r.path, w: r.width })),
  ];
  if (!j.islands) { const hy = j.plinth[1]; paths.push({ pts: [[0, -hy + 1, top - 0.08], [0, -hy - 8, top - 0.08]], w: 2.4 }); }   // stage-1 pier
  const boxes = walk.filter((w: any) => w.x0 != null).map((w: any) => ({ x0: w.x0, x1: w.x1, y0: w.y0, y1: w.y1, z: w.z }));
  const ramps = (j.ramps || []).filter((r: any) => r.x0 != null);
  const start = Math.max(0, islands.findIndex(i => i.id === j.start));
  const d = j.spots && j.spots.dog;
  WORLD = { islands, paths, boxes, ramps, colliders: j.colliders || [], places: j.places || {}, trees: j.trees || [], pier: !j.islands,
    dog: d ? [d.x ?? d[0], d.y ?? d[1]] : [5.5, -4.5], start };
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
// floor height (Blender z) under (x, y), or null for water. Highest floor wins (terraces over the plinth; bridges arch).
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
