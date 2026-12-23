import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'

/* Footer, variation 3: the flow of simile.com's footer, step for step, with our own town and Glint.
   At rest: a dark bar (copyright, logo, links) with a thin slot of the game showing under it and a button to open it.
   Opening: the page slides up, the logo rises to the top and a TV-style screen grows out of the slot.
   The game: a top-down pixel town. The player is the user himself (a pixel Abhishek); tap anywhere and he finds a path there (roads only at crosswalks), the camera follows,
   Glints in different hoods wander as the townsfolk, and signs, flags and buildings tell the story. Escape or Close puts everything back.
   All art is drawn here in code; nothing is taken from their game. */

const T = 16, MW = 44, MH = 30, VW = 240, VH = 174
const GRASS = 0, SAND = 1, PAVE = 2, ROAD = 3, CROSS = 4
type Obj = { k: 'tree' | 'bench' | 'sign' | 'flag' | 'house' | 'flowers' | 'lamp'; x: number; y: number; w?: number; h?: number; c?: string; id?: string; label?: string }
type Spot = { id: string; x: number; y: number; say: string; href?: string; cta?: string; scroll?: boolean }

const LINKEDIN = 'https://www.linkedin.com/in/abhishekkkashidd/'
const OBJS: Obj[] = [
  // the plaza in the middle
  { k: 'sign', x: 15, y: 13, id: 'travels', label: '← Travels' }, { k: 'sign', x: 28, y: 13, id: 'work', label: 'Work →' }, { k: 'sign', x: 20, y: 11, id: 'up', label: '↑ Contact' },
  { k: 'tree', x: 17, y: 12 }, { k: 'tree', x: 26, y: 18 }, { k: 'bench', x: 19, y: 12, w: 2 }, { k: 'bench', x: 23, y: 12, w: 2 }, { k: 'flowers', x: 21, y: 18 }, { k: 'flowers', x: 23, y: 18 }, { k: 'lamp', x: 15, y: 19 }, { k: 'lamp', x: 28, y: 19 },
  // west: places I have been
  { k: 'flag', x: 2, y: 13, id: 'thailand', label: 'Thailand' }, { k: 'flag', x: 4, y: 13, id: 'vietnam', label: 'Vietnam' }, { k: 'flag', x: 6, y: 13, id: 'azerbaijan', label: 'Azerbaijan' }, { k: 'flag', x: 8, y: 13, id: 'india', label: 'India' }, { k: 'flag', x: 10, y: 13, id: 'russia', label: 'Russia' },
  { k: 'sign', x: 6, y: 18, id: 'next', label: 'Next?' }, { k: 'tree', x: 1, y: 18 }, { k: 'tree', x: 11, y: 18 }, { k: 'flowers', x: 3, y: 17 }, { k: 'flowers', x: 9, y: 17 },
  // east: work
  { k: 'house', x: 33, y: 11, w: 5, h: 4, c: '#2f7fd6', id: 'linkedin', label: 'LinkedIn' }, { k: 'house', x: 40, y: 15, w: 2, h: 2, c: '#8f6ff0', id: 'resume', label: 'Resume' }, { k: 'tree', x: 32, y: 18 }, { k: 'bench', x: 34, y: 18, w: 2 }, { k: 'lamp', x: 31, y: 11 },
  // north: contact
  { k: 'house', x: 19, y: 2, w: 6, h: 5, c: '#f0a35e', id: 'contact', label: 'Contact' }, { k: 'tree', x: 16, y: 6 }, { k: 'tree', x: 27, y: 6 },
  // the rest of the town
  { k: 'house', x: 3, y: 2, w: 6, h: 5, c: '#ef8f7a' }, { k: 'house', x: 34, y: 2, w: 6, h: 5, c: '#e9a9c8' }, { k: 'house', x: 3, y: 23, w: 6, h: 4, c: '#63bfa6' }, { k: 'house', x: 34, y: 23, w: 6, h: 4, c: '#f2c14e' },
  { k: 'tree', x: 18, y: 24 }, { k: 'tree', x: 22, y: 26 }, { k: 'tree', x: 25, y: 23 }, { k: 'bench', x: 20, y: 28, w: 2 }, { k: 'flowers', x: 20, y: 24 }, { k: 'flowers', x: 24, y: 27 }, { k: 'tree', x: 11, y: 3 }, { k: 'tree', x: 41, y: 6 }, { k: 'tree', x: 1, y: 27 }, { k: 'tree', x: 42, y: 27 },
]
const SPOTS: Spot[] = [
  { id: 'travels', x: 16, y: 13, say: 'Travels are to the west. Cross at the crosswalk.' }, { id: 'work', x: 27, y: 13, say: 'Work is to the east: LinkedIn and my resume.' }, { id: 'up', x: 21, y: 12, say: 'Contact is the orange building to the north.' },
  { id: 'thailand', x: 2, y: 14, say: 'Thailand. One of the five countries I have visited so far.' }, { id: 'vietnam', x: 4, y: 14, say: 'Vietnam. Two of five.' }, { id: 'azerbaijan', x: 6, y: 14, say: 'Azerbaijan. Three of five.' }, { id: 'india', x: 8, y: 14, say: 'India. Four of five.' }, { id: 'russia', x: 10, y: 14, say: 'Russia. Five of five, for now.' },
  { id: 'next', x: 6, y: 17, say: 'I love exploring. Plenty of the map is still blank.' },
  { id: 'linkedin', x: 35, y: 15, say: 'I am open to new work. Find me on LinkedIn.', href: LINKEDIN, cta: 'Open LinkedIn' },
  { id: 'resume', x: 40, y: 17, say: 'My resume, as a PDF.', href: '/resume.pdf', cta: 'Open resume' },
  { id: 'contact', x: 21, y: 7, say: 'Have a project? The ways to reach me are on the page.', cta: 'Go to Contact', scroll: true },
]
const NPCS = ['#3a3352', '#f29a7e', '#58c98f', '#f7b23b', '#f58ac0', '#a98bff']
const SPRITE = ['....hhhhhh....', '..hhhhhhhhhh..', '.hhhffffffhhh.', '.hhffffffffhh.', 'hhffffffffffhh', 'hhffeffffeffhh', 'hhffeffffeffhh', 'hhfcffffffcfhh', '.hhffffffffhh.', '.hhhffffffhhh.', '..hhhhhhhhhh..', '....hhhhhh....']

function makeWorld() {
  const g = new Uint8Array(MW * MH).fill(PAVE), block = new Uint8Array(MW * MH)
  const rect = (x0: number, y0: number, x1: number, y1: number, t: number) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) g[y * MW + x] = t }
  rect(16, 12, 27, 18, GRASS); rect(16, 14, 27, 16, SAND)                       // plaza
  rect(1, 12, 11, 18, GRASS); rect(1, 14, 11, 16, SAND)                         // flag park
  rect(32, 16, 38, 18, GRASS); rect(16, 23, 27, 28, GRASS); rect(16, 25, 27, 26, SAND); rect(10, 2, 11, 6, GRASS); rect(1, 23, 2, 28, GRASS); rect(41, 23, 42, 28, GRASS)
  for (const x of [13, 14, 29, 30]) rect(x, 0, x, MH - 1, ROAD)
  for (const y of [9, 10, 20, 21]) rect(0, y, MW - 1, y, ROAD)
  for (const y of [4, 14, 15, 25]) for (const x of [13, 14, 29, 30]) g[y * MW + x] = CROSS
  for (const x of [6, 21, 22, 37]) for (const y of [9, 10, 20, 21]) g[y * MW + x] = CROSS
  for (const o of OBJS) { if (o.k === 'flowers') continue; for (let y = o.y; y < o.y + (o.h || 1); y++) for (let x = o.x; x < o.x + (o.w || 1); x++) block[y * MW + x] = 1 }
  const ok = (x: number, y: number) => x >= 0 && y >= 0 && x < MW && y < MH && g[y * MW + x] !== ROAD && !block[y * MW + x]
  const path = (sx: number, sy: number, tx: number, ty: number) => { // breadth-first: the town is 1,320 tiles
    if (!ok(tx, ty)) return null
    const prev = new Int32Array(MW * MH).fill(-1), q = [sy * MW + sx]; prev[q[0]] = q[0]
    for (let h = 0; h < q.length; h++) {
      const c = q[h]; if (c === ty * MW + tx) break
      const cx = c % MW, cy = (c / MW) | 0
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = cx + dx, ny = cy + dy, n = ny * MW + nx; if (ok(nx, ny) && prev[n] < 0) { prev[n] = c; q.push(n) } }
    }
    if (prev[ty * MW + tx] < 0) return null
    const out: number[][] = []; for (let c = ty * MW + tx; c !== sy * MW + sx; c = prev[c]) out.push([c % MW, (c / MW) | 0]); return out.reverse()
  }
  const near = (x: number, y: number) => { for (let r = 0; r < 6; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) if (Math.max(Math.abs(dx), Math.abs(dy)) === r && ok(x + dx, y + dy)) return [x + dx, y + dy]; return null }
  return { g, ok, path, near }
}

function drawGlint(c: CanvasRenderingContext2D, px: number, py: number, hood: string, dir: number, step: number) { // px, py = feet centre
  const x = Math.round(px - 7), y = Math.round(py - 15 - (step ? 1 : 0)), back = dir === 3, shift = dir === 1 ? 1 : dir === 2 ? -1 : 0
  c.fillStyle = 'rgba(40,30,80,.22)'; c.fillRect(x + 2, Math.round(py) - 1, 10, 2)
  c.fillStyle = hood; c.fillRect(x + 4, y + 12, 2, step === 1 ? 2 : 3); c.fillRect(x + 8, y + 12, 2, step === 2 ? 2 : 3)
  for (let r = 0; r < 12; r++) for (let q = 0; q < 14; q++) {
    let ch = SPRITE[r][q]; if (ch === '.') continue
    if (back && ch !== 'h') ch = 'h'
    if (!back && shift && (ch === 'e' || ch === 'c')) ch = 'f'
    c.fillStyle = ch === 'h' ? hood : ch === 'f' ? '#f6dff9' : ch === 'e' ? '#1d1733' : '#f7a8c8'; c.fillRect(x + q, y + r, 1, 1)
  }
  if (!back && shift) { c.fillStyle = '#1d1733'; c.fillRect(x + 4 + shift * 2, y + 5, 1, 2); c.fillRect(x + 9 + shift * 2, y + 5, 1, 2) }
}

// The player is the user himself: dark hair, beard, purple hoodie. px, py = feet centre.
const ME = ['...hhhhhh...', '..hhhhhhhh..', '..hsssssshh.', '..sesssses..', '..ssssssss..', '..sbbbbbbs..', '...bbbbbb...', '..tttttttt..', '.sttttttttS.', '.sttttttttS.', '..tttttttt..']
function drawMe(c: CanvasRenderingContext2D, px: number, py: number, dir: number, step: number) {
  const x = Math.round(px - 6), y = Math.round(py - 15 - (step ? 1 : 0)), back = dir === 3, shift = dir === 1 ? 1 : dir === 2 ? -1 : 0
  c.fillStyle = 'rgba(40,30,80,.22)'; c.fillRect(x + 1, Math.round(py) - 1, 10, 2)
  c.fillStyle = '#2b2a3a'; c.fillRect(x + 3, y + 11, 2, step === 1 ? 2 : 3); c.fillRect(x + 7, y + 11, 2, step === 2 ? 2 : 3)
  c.fillStyle = '#f4f2ee'; c.fillRect(x + 3, y + (step === 1 ? 13 : 14), 2, 1); c.fillRect(x + 7, y + (step === 2 ? 13 : 14), 2, 1)
  for (let r = 0; r < 11; r++) for (let q = 0; q < 12; q++) {
    let ch = ME[r][q]; if (ch === '.') continue
    if (back && r < 7) ch = 'h'
    if (!back && shift && ch === 'e') ch = 's'
    c.fillStyle = ch === 'h' ? '#1f1a17' : ch === 's' || ch === 'S' ? '#c98f66' : ch === 'e' ? '#14100e' : ch === 'b' ? '#2a211c' : '#6d4fe0'; c.fillRect(x + q, y + r, 1, 1)
  }
  if (!back && shift) { c.fillStyle = '#14100e'; c.fillRect(x + 3 + shift * 2, y + 3, 1, 1); c.fillRect(x + 8 + shift * 2, y + 3, 1, 1) }
}

function drawObj(c: CanvasRenderingContext2D, o: Obj) {
  const x = o.x * T, y = o.y * T, R = (col: string, a: number, b: number, w: number, h: number) => { c.fillStyle = col; c.fillRect(x + a, y + b, w, h) }
  if (o.k === 'tree') { R('rgba(40,30,80,.2)', 2, 12, 12, 3); R('#8a5a3c', 7, 6, 2, 8); [[6, -16, 4], [4, -11, 8], [2, -6, 12], [1, -1, 14]].forEach(([a, b, w], i) => { R('#2f8a4e', a, b, w, 6); R(i % 2 ? '#3fa862' : '#49b56d', a + 1, b, w - 3, 4) }) }
  else if (o.k === 'bench') { R('rgba(40,30,80,.18)', 2, 12, 28, 2); R('#a9683a', 1, 2, 30, 4); R('#c98a5a', 1, 7, 30, 4); R('#7d4a27', 3, 11, 2, 3); R('#7d4a27', 27, 11, 2, 3) }
  else if (o.k === 'lamp') { R('rgba(40,30,80,.18)', 5, 13, 6, 2); R('#6e7480', 7, -8, 2, 22); R('#4c515b', 5, -11, 6, 3); R('#ffe9a6', 6, -8, 4, 2) }
  else if (o.k === 'flowers') { [[3, 9], [7, 6], [11, 10], [5, 12]].forEach(([a, b], i) => { R('#3f9b57', a, b + 2, 1, 3); R(i % 2 ? '#ff7fb1' : '#ffd257', a - 1, b, 3, 2) }) }
  else if (o.k === 'sign') { R('rgba(40,30,80,.18)', 5, 13, 6, 2); R('#8a8f98', 7, -8, 2, 22) }
  else if (o.k === 'flag') {
    R('rgba(40,30,80,.18)', 5, 13, 6, 2); R('#9aa0aa', 7, -14, 1, 28); R('#d9dde3', 6, -15, 3, 1)
    const f = (col: string, b: number, h: number) => R(col, 8, -14 + b, 11, h)
    if (o.id === 'thailand') { f('#A51931', 0, 7); f('#fff', 1, 5); f('#2D2A4A', 2, 3) }
    else if (o.id === 'vietnam') { f('#DA251D', 0, 7); R('#FFFF00', 12, -12, 3, 3); R('#FFFF00', 13, -13, 1, 5) }
    else if (o.id === 'azerbaijan') { f('#00B5E2', 0, 2); f('#EF3340', 2, 3); f('#509E2F', 5, 2); R('#fff', 12, -12, 2, 3) }
    else if (o.id === 'india') { f('#FF9933', 0, 2); f('#fff', 2, 3); f('#138808', 5, 2); R('#000080', 13, -11, 1, 1) }
    else { f('#fff', 0, 2); f('#0039A6', 2, 3); f('#D52B1E', 5, 2) }
  } else {
    const w = o.w! * T, h = o.h! * T, col = o.c!
    R('rgba(40,30,80,.2)', 2, h - 2, w, 4); R(col, 0, -8, w, h + 8); R('rgba(0,0,0,.22)', 0, -8, w, 7); R('rgba(255,255,255,.25)', 0, -1, w, 1); R('rgba(0,0,0,.28)', 0, h - 1, w, 1)
    for (let wy = 4; wy + 10 < h - 12; wy += 16) for (let wx = 5; wx + 7 <= w - 4; wx += 13) { R('rgba(0,0,0,.3)', wx - 1, wy - 1, 8, 10); R('#d7ecff', wx, wy, 6, 8); R('rgba(255,255,255,.7)', wx, wy, 6, 2) }
    R('#5a3a26', (w >> 1) - 5, h - 13, 10, 13); R('#7d5236', (w >> 1) - 4, h - 12, 8, 12); R('#ffd257', (w >> 1) + 2, h - 6, 1, 1)
  }
}

export function FooterArcade() {
  const [phase, setPhase] = useState<'idle' | 'launching' | 'active' | 'returning'>('idle')
  const [from, setFrom] = useState(true)       // true = the screen sits in its slot, the layer hugs the footer
  const [say, setSay] = useState<Spot | null>(null), [muted, setMuted] = useState(true), [moved, setMoved] = useState(false)
  const foot = useRef<HTMLDivElement>(null), slot = useRef<HTMLDivElement>(null), logo = useRef<HTMLSpanElement>(null), layer = useRef<HTMLDivElement>(null), cv = useRef<HTMLCanvasElement>(null), labels = useRef<HTMLDivElement>(null)
  const game = useRef<{ tap: (cx: number, cy: number) => void; key: (dx: number, dy: number) => void; run: (on: boolean) => void } | null>(null)
  const mutedRef = useRef(true); mutedRef.current = muted
  const timer = useRef(0)

  useEffect(() => { // the game: world, walkers, drawing. Runs only while the screen is open.
    const c = cv.current, ctx = c?.getContext('2d'), lab = labels.current; if (!c || !ctx || !lab) return
    c.width = VW; c.height = VH; ctx.imageSmoothingEnabled = false
    const W = makeWorld()
    const me = { x: 21, y: 15, dir: 0, path: [] as number[][], t: 0 }
    if (import.meta.env.DEV) for (const sp of SPOTS) console.assert(!!W.path(21, 15, sp.x, sp.y), `footer game: cannot walk to ${sp.id}`) // self-check: every story stop is reachable
    const npcs = NPCS.map((hood, i) => { const p = W.near(4 + i * 7, i % 2 ? 7 : 22)!; return { hood, x: p[0], y: p[1], dir: 0, path: [] as number[][], t: 0, rest: 500 + i * 900 } })
    let audio: AudioContext | null = null
    const beep = (f: number, d: number, v = .035) => { if (mutedRef.current) return; audio ||= new AudioContext(); const o = audio.createOscillator(), g = audio.createGain(); o.type = 'square'; o.frequency.value = f; g.gain.value = v; g.gain.exponentialRampToValueAtTime(.0001, audio.currentTime + d); o.connect(g).connect(audio.destination); o.start(); o.stop(audio.currentTime + d) }
    const tags = OBJS.filter(o => o.label).map(o => { const el = document.createElement('span'); el.className = `fa-tag fa-tag-${o.k}`; el.textContent = o.label!; lab.append(el); return { el, wx: (o.x + (o.w || 1) / 2) * T, wy: o.k === 'house' ? o.y * T - 2 : o.k === 'flag' ? o.y * T + 17 : o.y * T - 10 } })
    const walk = (w: typeof me, dt: number, speed: number) => { // returns true on the frame he arrives
      if (!w.path.length) return false
      const [tx, ty] = w.path[0], dx = tx - w.x, dy = ty - w.y, d = Math.hypot(dx, dy), st = speed * dt / 1000
      w.dir = Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 1 : 2) : dy < 0 ? 3 : 0; w.t += dt
      if (d <= st) { w.x = tx; w.y = ty; w.path.shift(); if (w === me) beep(180, .04); return !w.path.length }
      w.x += dx / d * st; w.y += dy / d * st; return false
    }
    const draw = () => {
      const camX = Math.max(0, Math.min(MW * T - VW, me.x * T + 8 - VW / 2)), camY = Math.max(0, Math.min(MH * T - VH, me.y * T + 8 - VH / 2)), ox = -Math.round(camX), oy = -Math.round(camY)
      ctx.setTransform(1, 0, 0, 1, ox, oy)
      const x0 = Math.floor(camX / T), y0 = Math.floor(camY / T)
      for (let y = y0; y <= y0 + 11 && y < MH; y++) for (let x = x0; x <= x0 + 15 && x < MW; x++) {
        const t = W.g[y * MW + x], X = x * T, Y = y * T, sp = (x * 7 + y * 13) % 5
        if (t === GRASS) { ctx.fillStyle = '#a5d977'; ctx.fillRect(X, Y, T, T); ctx.fillStyle = '#8fc965'; ctx.fillRect(X + sp * 3, Y + 3 + sp, 2, 1); ctx.fillRect(X + 11 - sp, Y + 11, 1, 2) }
        else if (t === SAND) { ctx.fillStyle = '#f6d6a8'; ctx.fillRect(X, Y, T, T); ctx.fillStyle = '#eec690'; ctx.fillRect(X + 2 + sp * 2, Y + 5 + sp, 2, 1) }
        else if (t === PAVE) { ctx.fillStyle = '#f4e9e4'; ctx.fillRect(X, Y, T, T); ctx.fillStyle = '#e4d3cd'; ctx.fillRect(X, Y + 3, T, 1); ctx.fillRect(X, Y + 7, T, 1); ctx.fillRect(X, Y + 11, T, 1); ctx.fillRect(X, Y + 15, T, 1) }
        else { ctx.fillStyle = '#bdbab8'; ctx.fillRect(X, Y, T, T)
          const vert = x === 13 || x === 14 || x === 29 || x === 30, horz = y === 9 || y === 10 || y === 20 || y === 21
          if (t === CROSS) { ctx.fillStyle = '#f7f5f2'; if (vert && !horz) for (let i = 1; i < T; i += 4) ctx.fillRect(X, Y + i, T, 2); else for (let i = 1; i < T; i += 4) ctx.fillRect(X + i, Y, 2, T) }
          else if (vert && !horz && (x === 13 || x === 29)) { ctx.fillStyle = '#f2c94c'; ctx.fillRect(X + 15, Y, 1, T) }
          else if (horz && !vert && (y === 9 || y === 20)) { ctx.fillStyle = '#f2c94c'; ctx.fillRect(X, Y + 15, T, 1) } }
      }
      const things: { y: number; f: () => void }[] = OBJS.map(o => ({ y: (o.y + (o.h || 1)) * T - (o.k === 'flowers' ? 20 : 0), f: () => drawObj(ctx, o) }))
      for (const w of [...npcs, me]) { const st = w.path.length ? 1 + (Math.floor(w.t / 140) % 2) : 0; things.push({ y: w.y * T + 15, f: () => w === me ? drawMe(ctx, w.x * T + 8, w.y * T + 14, w.dir, st) : drawGlint(ctx, w.x * T + 8, w.y * T + 14, (w as (typeof npcs)[number]).hood, w.dir, st) }) }
      things.sort((a, b) => a.y - b.y).forEach(t => t.f())
      const s = c.clientWidth / VW
      for (const t of tags) { const X = (t.wx + ox) * s, Y = (t.wy + oy) * s; t.el.style.transform = `translate(${X}px, ${Y}px) translate(-50%, -100%)`; t.el.hidden = X < -40 || X > c.clientWidth + 40 || Y < 0 || Y > c.clientHeight + 30 }
    }
    let raf = 0, last = 0, on = false
    const frame = (now: number) => {
      raf = 0; const dt = Math.min(now - last, 60); last = now
      if (walk(me, dt, 5.5)) { const sp = SPOTS.find(q => Math.abs(q.x - me.x) + Math.abs(q.y - me.y) < .5); if (sp) { beep(660, .08); setTimeout(() => beep(880, .12), 80); setSay(sp); if (sp.href && (navigator as Navigator & { userActivation?: { isActive: boolean } }).userActivation?.isActive) window.open(sp.href, '_blank', 'noopener') } }
      for (const n of npcs) { if (n.path.length) { if (walk(n as unknown as typeof me, dt, 2.4)) n.rest = 1200 + Math.random() * 3500 } else if ((n.rest -= dt) < 0) { const to = W.near(Math.floor(Math.random() * MW), Math.floor(Math.random() * MH)); n.path = (to && W.path(Math.round(n.x), Math.round(n.y), to[0], to[1])) || []; n.rest = 800 } }
      draw(); if (on) raf = requestAnimationFrame(frame)
    }
    const goTo = (tx: number, ty: number) => {
      const o = OBJS.find(q => q.id && tx >= q.x && tx < q.x + (q.w || 1) && ty >= q.y - (q.k === 'house' ? 0 : 1) && ty < q.y + (q.h || 1)), sp = o && SPOTS.find(q => q.id === o.id)
      const to = sp ? [sp.x, sp.y] : W.near(tx, ty); if (!to) return
      const sx = me.path.length ? me.path[0][0] : Math.round(me.x), sy = me.path.length ? me.path[0][1] : Math.round(me.y)
      const p = W.path(sx, sy, to[0], to[1]); if (!p) return
      me.path = me.path.length ? [me.path[0], ...p] : p; setSay(null); setMoved(true)
      if (!p.length && sp) setSay(sp)
    }
    game.current = {
      tap: (cx, cy) => { const r = c.getBoundingClientRect(), camX = Math.max(0, Math.min(MW * T - VW, me.x * T + 8 - VW / 2)), camY = Math.max(0, Math.min(MH * T - VH, me.y * T + 8 - VH / 2)); goTo(Math.floor(((cx - r.left) / r.width * VW + camX) / T), Math.floor(((cy - r.top) / r.height * VH + camY) / T)) },
      key: (dx, dy) => { if (!me.path.length && W.ok(Math.round(me.x) + dx, Math.round(me.y) + dy)) goTo(Math.round(me.x) + dx, Math.round(me.y) + dy) },
      run: v => { on = v; if (v && !raf) { last = performance.now(); raf = requestAnimationFrame(frame) } },
    }
    draw()
    if (slot.current) slot.current.style.backgroundImage = `url(${c.toDataURL()})` // the strip of the game that shows in the footer
    return () => { cancelAnimationFrame(raf); tags.forEach(t => t.el.remove()); audio?.close(); game.current = null }
  }, [])

  const measure = () => { // where the footer, its logo and its slot are on screen right now: the layer starts exactly on top of them
    const f = foot.current!.closest('.ft')!.getBoundingClientRect(), s = slot.current!.getBoundingClientRect(), l = logo.current!.getBoundingClientRect(), st = layer.current!.style
    st.setProperty('--ft', `${Math.max(0, f.top)}px`); st.setProperty('--fl', `${f.left}px`); st.setProperty('--fr', `${document.documentElement.clientWidth - f.right}px`); st.setProperty('--fb', `${Math.max(0, innerHeight - f.bottom)}px`)
    st.setProperty('--sx', `${s.left}px`); st.setProperty('--sy', `${s.top}px`); st.setProperty('--sw', `${s.width}px`); st.setProperty('--sh', `${s.height}px`); st.setProperty('--lx', `${l.left}px`); st.setProperty('--ly', `${l.top}px`)
    return Math.max(0, f.top)
  }
  const page = () => foot.current?.closest<HTMLElement>('.st-frame')
  const open = () => {
    if (phase !== 'idle') return
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches, top = measure(), p = page()
    document.documentElement.style.overflow = 'hidden'; setFrom(true); setPhase('launching')
    requestAnimationFrame(() => requestAnimationFrame(() => { setFrom(false); if (p && !still) { p.style.transition = 'transform 1.1s cubic-bezier(.455,.03,.515,.955)'; p.style.transform = `translateY(${-top}px)` } }))
    timer.current = window.setTimeout(() => { setPhase('active'); game.current?.run(true); cv.current?.focus() }, still ? 0 : 1250)
  }
  const close = () => {
    if (phase !== 'active' && phase !== 'launching') return
    clearTimeout(timer.current); game.current?.run(false); setSay(null); setPhase('returning'); setFrom(true)
    const p = page(); if (p) p.style.transform = ''
    timer.current = window.setTimeout(() => { setPhase('idle'); document.documentElement.style.overflow = ''; if (p) p.style.transition = '' }, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1150)
  }
  useEffect(() => {
    if (phase === 'idle') return
    const k = (e: KeyboardEvent) => {
      if (e.key === 'Escape') return close()
      const d = ({ ArrowUp: [0, -1], w: [0, -1], ArrowDown: [0, 1], s: [0, 1], ArrowLeft: [-1, 0], a: [-1, 0], ArrowRight: [1, 0], d: [1, 0] } as Record<string, number[]>)[e.key]
      if (d && phase === 'active') { e.preventDefault(); game.current?.key(d[0], d[1]) }
    }
    addEventListener('keydown', k); return () => removeEventListener('keydown', k)
  })
  useEffect(() => () => { clearTimeout(timer.current); document.documentElement.style.overflow = ''; const p = page(); if (p) { p.style.transform = ''; p.style.transition = '' } }, [])

  const Mark = <><svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="29" fill="#8fc4f7" /><circle cx="33" cy="34" r="21.5" fill="#f4dcf8" /><ellipse cx="28" cy="33" rx="3.6" ry="5.2" fill="#1d1733" /><ellipse cx="42" cy="33" rx="3.6" ry="5.2" fill="#1d1733" /><path d="M30 43q5 4 10 0" fill="none" stroke="#1d1733" strokeWidth="2" strokeLinecap="round" /></svg>Abhishek Kashid</>
  return (
    <div className="fa" ref={foot} data-phase={phase}>
      <div className="fa-bar">
        <p className="fa-legal">© 2026 Abhishek Kashid.<br />All rights reserved.</p>
        <span className="fa-logo" ref={logo}>{Mark}</span>
        <nav className="fa-links" aria-label="Footer"><a href={LINKEDIN} target="_blank" rel="noreferrer">LinkedIn</a><a href="/resume.pdf">Resume</a></nav>
      </div>
      <div className="fa-slot" ref={slot} aria-hidden="true" />
      <button type="button" className="fa-open" onClick={open}>Play the footer game</button>
      {createPortal(
        <div className="fa-layer" ref={layer} data-phase={phase} data-from={from} role="dialog" aria-label="Footer game: walk around a small town" aria-hidden={phase === 'idle'}>
          <span className="fa-logo fa-logo-top">{Mark}</span>
          <button type="button" className="fa-close" onClick={close} tabIndex={phase === 'active' ? 0 : -1}>Close</button>
          <div className="fa-cab">
            <div className="fa-screen">
              <canvas ref={cv} tabIndex={-1} aria-label="A pixel town. Tap a place to walk there. Arrow keys also work."
                onClick={e => phase === 'active' && game.current?.tap(e.clientX, e.clientY)} />
              <div className="fa-labels" ref={labels} aria-hidden="true" />
              <button type="button" className="fa-mute" aria-pressed={!muted} aria-label={muted ? 'Turn sound on' : 'Turn sound off'} onClick={() => setMuted(m => !m)} tabIndex={phase === 'active' ? 0 : -1}>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M4 9.5h3l4-3.5v12l-4-3.5H4z" fill="currentColor" />{muted ? <path d="M15.5 9.5l5 5M20.5 9.5l-5 5" /> : <path d="M15.5 9a4.5 4.5 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11" />}</svg>
              </button>
              <p className="fa-hint" data-on={phase === 'active' && !moved}>Tap anywhere to walk. Follow the signs.</p>
              <div className="fa-say" role="status" data-on={!!say}>{say && <><p>{say.say}</p>{say.href ? <a href={say.href} target="_blank" rel="noreferrer">{say.cta}</a> : say.cta ? <button type="button" onClick={() => { close(); setTimeout(() => document.querySelector('.sv.ct')?.scrollIntoView({ behavior: 'smooth' }), 1200) }}>{say.cta}</button> : null}</>}</div>
              <span className="fa-crt" aria-hidden="true" />
            </div>
          </div>
        </div>, document.body)}
    </div>
  )
}
