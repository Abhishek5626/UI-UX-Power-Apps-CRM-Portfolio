// Tap-to-walk path finding: 0.5 m grid over the whole chain (floorAt = walkable, island.json colliders = blocked), 8-way A*,
// then string-pulled to a few waypoints. Built in idle slices after load (warmPath), or at once on first use.
import { WORLD, G, floorAt } from './store';

const CELL = 0.5, PAD = 0.55;   // PAD >= our capsule radius 0.5 (hero scaled up)
let grid: Uint8Array | null = null, FZ: Float32Array, X0 = 0, Y0 = 0, NX = 0, NY = 0;

let row = 0, ci = 0, cols: any[] = [];
function start() {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const i of WORLD.islands) { x0 = Math.min(x0, i.c[0] - i.plinth[0]); x1 = Math.max(x1, i.c[0] + i.plinth[0]); y0 = Math.min(y0, i.c[1] - i.plinth[1]); y1 = Math.max(y1, i.c[1] + i.plinth[1]); }
  X0 = x0 - 12; Y0 = y0 - 12; NX = Math.ceil((x1 - x0 + 24) / CELL); NY = Math.ceil((y1 - y0 + 24) / CELL);
  grid = new Uint8Array(NX * NY); FZ = new Float32Array(NX * NY); row = ci = 0;
  cols = WORLD.colliders.map(c => ({ cx: c[0], cy: c[1], z0: c[2] - c[5], z1: c[2] + c[5], hx: c[3] + PAD, hy: c[4] + PAD, co: Math.cos(c[6] || 0), si: Math.sin(c[6] || 0), r: Math.hypot(c[3], c[4]) + PAD }));
}
// floor heights row by row (the slow part: floorAt per cell), then each collider blocks only the cells in its own square
function step(until: number) {
  for (; row < NY && performance.now() < until; row++) for (let i = 0; i < NX; i++) {
    const f = floorAt(X0 + (i + 0.5) * CELL, Y0 + (row + 0.5) * CELL);
    if (f !== null) { FZ[row * NX + i] = f; grid![row * NX + i] = 1; }
  }
  if (row < NY) return false;
  for (; ci < cols.length && performance.now() < until; ci++) {
    const c = cols[ci];
    const i0 = Math.max(0, Math.floor((c.cx - c.r - X0) / CELL)), i1 = Math.min(NX - 1, Math.floor((c.cx + c.r - X0) / CELL));
    const j0 = Math.max(0, Math.floor((c.cy - c.r - Y0) / CELL)), j1 = Math.min(NY - 1, Math.floor((c.cy + c.r - Y0) / CELL));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const k = j * NX + i; if (!grid![k]) continue;
      const dx = X0 + (i + 0.5) * CELL - c.cx, dy = Y0 + (j + 0.5) * CELL - c.cy, f = FZ[k]; if (dx * dx + dy * dy > c.r * c.r) continue;
      if (c.z1 < f + 0.3 || c.z0 > f + 2.7) continue;   // kerbs you step over (autostep 0.3); the capsule reaches 2.65 m up
      const lx = dx * c.co + dy * c.si, ly = -dx * c.si + dy * c.co;
      if (Math.abs(lx) < c.hx && Math.abs(ly) < c.hy) grid![k] = 0;
    }
  }
  return ci >= cols.length;
}
let done = false;
function build() { if (!grid) start(); done = step(Infinity); }
// after load: build the grid in small idle slices so the first tap only runs the search (it was a ~450 ms phone hitch);
// paused while the hero moves so a slice never lands in a walk or ride frame
export function warmPath() {
  if (!grid) start();
  const ric = (window as any).requestIdleCallback || ((f: any) => setTimeout(f, 50));
  const go = (d?: any) => {
    if (done) return;
    if (!G.path && Math.hypot(G.hero.vx, G.hero.vy) < 0.05) done = step(performance.now() + Math.max(5, Math.min(12, d?.timeRemaining?.() || 0)));
    if (!done) ric(go, { timeout: 60 });
  };
  go();
}
const idx = (x: number, y: number) => { const i = Math.floor((x - X0) / CELL), j = Math.floor((y - Y0) / CELL); return i < 0 || j < 0 || i >= NX || j >= NY ? -1 : j * NX + i; };
const free = (k: number) => k >= 0 && grid![k] === 1;
export const walkable = (x: number, y: number) => { if (!done) build(); return free(idx(x, y)); };

function nearestFree(k: number) {   // a tap on a wall or tree: walk to the closest free cell instead
  if (free(k)) return k;
  const ci = k % NX, cj = (k / NX) | 0;
  for (let r = 1; r < 8; r++) for (let dj = -r; dj <= r; dj++) for (let di = -r; di <= r; di++) {
    if (Math.max(Math.abs(di), Math.abs(dj)) !== r) continue;
    const i = ci + di, j = cj + dj; if (i >= 0 && j >= 0 && i < NX && j < NY && grid![j * NX + i]) return j * NX + i;
  }
  return -1;
}
function los(ax: number, ay: number, bx: number, by: number) {
  const n = Math.ceil(Math.hypot(bx - ax, by - ay) / (CELL * 0.5));
  let z = FZ[idx(ax, ay)];
  for (let s = 1; s < n; s++) { const k = idx(ax + (bx - ax) * s / n, ay + (by - ay) * s / n); if (!free(k) || Math.abs(FZ[k] - z) > 0.3) return false; z = FZ[k]; }
  return true;
}
// [[x, y], ...] from a to b (Blender metres), or null when b cannot be reached
export function findPath(a: [number, number], b: [number, number]): number[][] | null {
  if (!done) build();
  let s = idx(a[0], a[1]), g = nearestFree(idx(b[0], b[1]));
  if (s < 0 || g < 0) return null;
  if (!free(s)) s = nearestFree(s); if (s < 0) return null;
  const N = NX * NY, gs = new Float32Array(N).fill(Infinity), from = new Int32Array(N).fill(-1), shut = new Uint8Array(N);
  const gi = g % NX, gj = (g / NX) | 0;
  const h = (k: number) => { const dx = Math.abs(k % NX - gi), dy = Math.abs(((k / NX) | 0) - gj); return Math.max(dx, dy) + 0.4142 * Math.min(dx, dy); };
  const heap: number[] = [], f = new Float32Array(N);
  const push = (k: number) => { heap.push(k); let i = heap.length - 1; while (i) { const p = (i - 1) >> 1; if (f[heap[p]] <= f[k]) break; heap[i] = heap[p]; i = p; } heap[i] = k; };
  const pop = () => { const top = heap[0], last = heap.pop()!; if (heap.length) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && f[heap[c + 1]] < f[heap[c]]) c++; if (f[heap[c]] >= f[last]) break; heap[i] = heap[c]; i = c; } heap[i] = last; } return top; };
  gs[s] = 0; f[s] = h(s); push(s);
  while (heap.length) {
    const k = pop(); if (k === g) break; if (shut[k]) continue; shut[k] = 1;
    const ki = k % NX, kj = (k / NX) | 0;
    for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
      if (!di && !dj) continue;
      const i = ki + di, j = kj + dj; if (i < 0 || j < 0 || i >= NX || j >= NY) continue;
      const n = j * NX + i; if (!grid![n] || shut[n] || Math.abs(FZ[n] - FZ[k]) > 0.3) continue;   // autostep 0.3: terrace edges are walls
      if (di && dj && (!grid![kj * NX + i] || !grid![j * NX + ki])) continue;   // no corner cutting
      const c = gs[k] + (di && dj ? 1.4142 : 1);
      if (c < gs[n]) { gs[n] = c; from[n] = k; f[n] = c + h(n); push(n); }
    }
  }
  if (from[g] < 0 && g !== s) return null;
  const cells: number[][] = [];
  for (let k = g; k >= 0; k = from[k]) cells.push([X0 + (k % NX + 0.5) * CELL, Y0 + (((k / NX) | 0) + 0.5) * CELL]);
  cells.reverse(); cells[cells.length - 1] = free(idx(b[0], b[1])) ? [b[0], b[1]] : cells[cells.length - 1];
  const out = [cells[0]]; let at = 0;   // string pull: keep only the turns
  for (let i = 2; i < cells.length; i++) if (!los(cells[at][0], cells[at][1], cells[i][0], cells[i][1])) { out.push(cells[i - 1]); at = i - 1; }
  out.push(cells[cells.length - 1]);
  return out;
}
// self-check (window.__rt.pathTest()): every island reaches the next across its bridge
export function pathTest() {
  const r = WORLD.islands.slice(1).map((isl, n) => { const a = WORLD.islands[n]; const p = findPath([a.c[0], a.c[1] - a.plinth[1] * 0.6], [isl.c[0], isl.c[1] - isl.plinth[1] * 0.6]); return { from: a.id, to: isl.id, ok: !!p, pts: p ? p.length : 0 }; });
  console.assert(r.every(x => x.ok), 'path: an island is cut off', r);
  return r;
}
