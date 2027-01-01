import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import type { Head } from '../components/mascot/buddyHead.ts'
import { CLAUDE, GITHUB, OPENAI } from './stackIcons.ts'
import './hero-studio.css'

/* Studio hero, built 1:1 from the user's Figma frame "Design As a Service - Hero" (22 Dec).
   Headline: Cal.com-style inline image slots (the user's images go there). Chip: Reflect's star.
   CTA: Framer University's Wiza button. Card: Butter's timeline panel rebuilt 1:1 from timeline.png
   (1372 × 408 units); the stack tiles dock into its wells with Butter's flight (chunk 894: 1.5s
   power2.inOut, 0.1s stagger, random ±15° tilt in 0.75s power2.in then back in 0.75s power2.out).
   Six dock versions are on a switcher for the user to pick from. */

// Figma corner smoothing as a px path (the figma-squircle maths Butter uses, preserveSmoothing on).
function squircle(w: number, h: number, r: number, s: number) {
  const rad = (deg: number) => (deg * Math.PI) / 180
  const budget = Math.min(w, h) / 2
  r = Math.min(r, budget)
  let p = (1 + s) * r
  const arcMeasure = 90 * (1 - s)
  const arc = Math.sin(rad(arcMeasure / 2)) * r * Math.SQRT2
  const tan = r * Math.tan(rad((90 - arcMeasure) / 4))
  const c = tan * Math.cos(rad(45 * s))
  const d = c * Math.tan(rad(45 * s))
  let b = (p - arc - c - d) / 3
  let a = 2 * b
  if (p > budget) {
    const max = budget - d - arc - c
    b = Math.min(b, max - max / 6)
    a = max - b
    p = budget
  }
  const n = (v: number) => Math.round(v * 100) / 100
  const [A, B, C, D, R, P, X] = [a, b, c, d, r, p, arc].map(n)
  const ab = n(A + B), abc = n(A + B + C), bc = n(B + C)
  return `path('M ${n(w - P)} 0 c ${A} 0 ${ab} 0 ${abc} ${D} a ${R} ${R} 0 0 1 ${X} ${X} c ${D} ${C} ${D} ${bc} ${D} ${abc} L ${n(w)} ${n(h - P)} c 0 ${A} 0 ${ab} ${-D} ${abc} a ${R} ${R} 0 0 1 ${-X} ${X} c ${-C} ${D} ${-bc} ${D} ${-abc} ${D} L ${P} ${n(h)} c ${-A} 0 ${-ab} 0 ${-abc} ${-D} a ${R} ${R} 0 0 1 ${-X} ${-X} c ${-D} ${-C} ${-D} ${-bc} ${-D} ${-abc} L 0 ${P} c 0 ${-A} 0 ${-ab} ${D} ${-abc} a ${R} ${R} 0 0 1 ${X} ${-X} c ${C} ${-D} ${bc} ${-D} ${abc} ${-D} Z')`
}

// GSAP's own ease curves.
const EASE = {
  in: (t: number) => t * t * t,
  out: (t: number) => 1 - (1 - t) ** 3,
  inOut: (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2),
  out1: (t: number) => 1 - (1 - t) ** 2,
  // GSAP's elastic.out(1, 0.3)
  elastic: (t: number) => (t === 0 || t === 1 ? t : 2 ** (-10 * t) * Math.sin(((t * 10 - 0.75) * 2 * Math.PI) / 3) + 1),
}
type Box = { x: number; y: number; w: number; h: number; r: number; s: number; rot: number }
type Track = { keys: (keyof Box)[]; to: Partial<Box>; t0: number; dur: number; ease: (t: number) => number; from?: Partial<Box> }

export const Sparkle = () => (
  <svg viewBox="3 3.5 18.5 17" width="13" height="12" aria-hidden="true">
    <defs><linearGradient id="hs-spark" x1="3" y1="20" x2="21.5" y2="20.0025" gradientUnits="userSpaceOnUse"><stop stopColor="#E59CFF" /><stop offset=".5" stopColor="#BA9CFF" /><stop offset="1" stopColor="#9CB2FF" /></linearGradient></defs>
    <g fill="url(#hs-spark)">
      <path className="hs-star" style={{ "--n": 0 } as CSSProperties} d="M9 6.5C9 6.32741 8.86009 6.1875 8.6875 6.1875C7.65196 6.1875 6.8125 5.34804 6.8125 4.3125C6.8125 4.13991 6.67259 4 6.5 4C6.32741 4 6.1875 4.13991 6.1875 4.3125C6.1875 5.34804 5.34804 6.1875 4.3125 6.1875C4.13991 6.1875 4 6.32741 4 6.5C4 6.67259 4.13991 6.8125 4.3125 6.8125C5.34804 6.8125 6.1875 7.65196 6.1875 8.6875C6.1875 8.86009 6.32741 9 6.5 9C6.67259 9 6.8125 8.86009 6.8125 8.6875C6.8125 7.65196 7.65196 6.8125 8.6875 6.8125C8.86009 6.8125 9 6.67259 9 6.5Z" />
      <path className="hs-star" style={{ "--n": 1 } as CSSProperties} d="M16.5 6C16.5 5.72386 16.2761 5.5 16 5.5C15.7239 5.5 15.5 5.72386 15.5 6C15.5 8.48488 13.4852 10.5 11 10.5C10.7239 10.5 10.5 10.7239 10.5 11C10.5 11.2761 10.7239 11.5 11 11.5C13.4853 11.5 15.5 13.5142 15.5 16C15.5 16.2761 15.7239 16.5 16 16.5C16.2761 16.5 16.5 16.2761 16.5 16C16.5 13.5141 18.5141 11.5 21 11.5C21.2761 11.5 21.5 11.2761 21.5 11C21.5 10.7239 21.2761 10.5 21 10.5C18.5142 10.5 16.5 8.48492 16.5 6Z" />
      <path className="hs-star" style={{ "--n": 2 } as CSSProperties} d="M7.5 12.5C7.5 12.2239 7.27614 12 7 12C6.72386 12 6.5 12.2239 6.5 12.5C6.5 14.1569 5.15686 15.5 3.5 15.5C3.22386 15.5 3 15.7239 3 16C3 16.2761 3.22386 16.5 3.5 16.5C5.15686 16.5 6.5 17.8431 6.5 19.5C6.5 19.7761 6.72386 20 7 20C7.27614 20 7.5 19.7761 7.5 19.5C7.5 17.8431 8.84314 16.5 10.5 16.5C10.7761 16.5 11 16.2761 11 16C11 15.7239 10.7761 15.5 10.5 15.5C8.84314 15.5 7.5 14.1569 7.5 12.5Z" />
    </g>
  </svg>
)
export const FigmaMark = ({ mono = false }: { mono?: boolean }) => (
  <svg viewBox="0 0 38 57" aria-hidden="true" className={mono ? 'is-mono' : undefined}>
    <path fill="#1ABCFE" d="M19 28.5a9.5 9.5 0 1 1 19 0 9.5 9.5 0 0 1-19 0z" />
    <path fill="#0ACF83" d="M0 47.5A9.5 9.5 0 0 1 9.5 38H19v9.5a9.5 9.5 0 1 1-19 0z" />
    <path fill="#FF7262" d="M19 0v19h9.5a9.5 9.5 0 1 0 0-19H19z" />
    <path fill="#F24E1E" d="M0 9.5A9.5 9.5 0 0 0 9.5 19H19V0H9.5A9.5 9.5 0 0 0 0 9.5z" />
    <path fill="#A259FF" d="M0 28.5A9.5 9.5 0 0 0 9.5 38H19V19H9.5A9.5 9.5 0 0 0 0 28.5z" />
  </svg>
)
const Mark = ({ d }: { d: string }) => <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d={d} /></svg>

const STACK: { name: string; cls: string; face: ReactNode; ghost: ReactNode }[] = [
  { name: 'Claude', cls: 'is-claude', face: <Mark d={CLAUDE} />, ghost: <Mark d={CLAUDE} /> },
  { name: 'Figma', cls: 'is-figma', face: <FigmaMark />, ghost: <FigmaMark mono /> },
  { name: 'GitHub', cls: 'is-github', face: <Mark d={GITHUB} />, ghost: <Mark d={GITHUB} /> },
  { name: 'ChatGPT', cls: 'is-gpt', face: <Mark d={OPENAI} />, ghost: <Mark d={OPENAI} /> },
  { name: 'Ann', cls: 'is-glint', face: null, ghost: <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeWidth="1.5" /><circle cx="9" cy="11" r="1.2" fill="currentColor" /><circle cx="15" cy="11" r="1.2" fill="currentColor" /><path d="M9.5 14.5q2.5 2 5 0" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" /></svg> },
]

type Rect4 = { x: number; y: number; w: number; h: number }
// Wiza's floating particles: about 9 dots a layer (two layers), 1–2px, white at 10–70%, drifting and fading.
export function Particles() {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const c = ref.current!, g = c.getContext('2d')!
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches, dpr = Math.min(2, devicePixelRatio || 1)
    let w = 0, h = 0, raf = 0, last = 0, on = true
    const size = () => { w = c.clientWidth; h = c.clientHeight; c.width = w * dpr; c.height = h * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0) }
    const spawn = () => ({ x: Math.random() * w, y: Math.random() * h, vx: (Math.random() - 0.5) * 8, vy: (Math.random() - 0.5) * 8, r: 0.5 + Math.random() * 0.6, a: 0.1 + Math.random() * 0.6, t: 0, life: 1 + Math.random() * 1.5 })
    size()
    const ps = Array.from({ length: 18 }, () => { const p = spawn(); p.t = Math.random() * p.life; return p })
    const draw = (now: number) => {
      const dt = Math.min(0.05, (now - (last || now)) / 1000)
      last = now
      g.clearRect(0, 0, w, h)
      g.fillStyle = '#fff'
      ps.forEach((p, i) => {
        p.t += dt
        if (p.t > p.life) { ps[i] = spawn(); return }
        p.x += p.vx * dt; p.y += p.vy * dt
        g.globalAlpha = p.a * Math.sin((Math.PI * p.t) / p.life)
        g.beginPath(); g.arc(p.x, p.y, p.r, 0, 7); g.fill()
      })
      if (on && !reduced) raf = requestAnimationFrame(draw)
    }
    raf = requestAnimationFrame(draw)
    const io = new IntersectionObserver(([e]) => { on = e.isIntersecting; cancelAnimationFrame(raf); if (on && !reduced) { last = 0; raf = requestAnimationFrame(draw) } })
    io.observe(c)
    const ro = new ResizeObserver(size)
    ro.observe(c)
    return () => { cancelAnimationFrame(raf); io.disconnect(); ro.disconnect() }
  }, [])
  return <canvas className="hs-wiza-dots" ref={ref} aria-hidden="true" />
}

// Every version starts with the five tools packed in the badge above the headline.
type Dock = 'chip' | 'pop' | 'arc' | 'tap'
const DOCKS: { k: Dock; label: string; hint?: string }[] = [
  { k: 'chip', label: '1 · From the chip' },
  { k: 'pop', label: '2 · One by one' },
  { k: 'arc', label: '3 · Swing out' },
  { k: 'tap', label: '4 · Tap the badge', hint: 'Tap the badge to unpack my stack' },
]
const clock = (ms: number) => { const s = Math.max(0, ms) / 1000; return `00:${String(Math.floor(s)).padStart(2, '0')}.${String(Math.floor((s % 1) * 100)).padStart(2, '0')}` }
const DockIcon = ({ out }: { out: boolean }) => (
  <svg viewBox="0 0 24 24" width="50%" height="50%" aria-hidden="true" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    {out ? <><path d="M12 15V4" /><path d="M7.5 8.5 12 4l4.5 4.5" /><path d="M5 20h14" /></> : <><path d="M12 4v11" /><path d="M7.5 10.5 12 15l4.5-4.5" /><path d="M5 20h14" /></>}
  </svg>
)

export function HeroStudio() {
  const root = useRef<HTMLElement>(null)
  const card = useRef<HTMLDivElement>(null)
  const say = useRef<HTMLParagraphElement>(null)
  const seat = useRef<HTMLDivElement>(null)
  const time = useRef<HTMLSpanElement>(null)
  const chip = useRef<HTMLParagraphElement>(null)
  const head = useRef<Head | null>(null)
  const [dock, setDock] = useState<Dock>(() => {
    const k = new URLSearchParams(location.hash.split('?')[1] ?? '').get('dock')
    return DOCKS.some(d => d.k === k) ? (k as Dock) : 'chip'
  })
  const [isIn, setIsIn] = useState(false)
  const api = useRef<{ start: (d: Dock) => void; toggle: () => void } | null>(null)

  // Glint in tile 5, in the freelancer hoodie.
  useEffect(() => {
    let off = false
    void Promise.all([import('../components/mascot/buddyHead.ts'), import('../components/mascot/chrome.ts')]).then(([{ mountHead }, { SKIN }]) => {
      if (off || !seat.current) return
      head.current = mountHead(seat.current, () => null, matchMedia('(prefers-reduced-motion: reduce)').matches, SKIN)
      head.current.spin('hoodie')
    })
    return () => { off = true; head.current?.dispose(); head.current = null }
  }, [])

  useLayoutEffect(() => {
    const el = root.current!, bubble = say.current!, clockEl = time.current!, chipEl = chip.current!
    const tiles = [...el.querySelectorAll<HTMLElement>('.hs-tile')]
    const wells = [...el.querySelectorAll<HTMLElement>('.hs-cslot')]
    const minis = [...el.querySelectorAll<HTMLElement>('.hs-chip-stack i')]
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
    const cur: Box[] = tiles.map(() => ({ x: 0, y: 0, w: 0, h: 0, r: 0, s: 1, rot: 0 }))
    const tracks: Track[][] = tiles.map(() => [])
    let mode: Dock = 'chip', T = 1, raf = 0, sayTimer = 0, t0 = 0, total = 0, live = false, docked = false, gen = 0
    const timers: number[] = []
    const later = (fn: () => void, ms: number) => { const g = gen; timers.push(window.setTimeout(() => { if (g === gen) fn() }, ms)) }

    const rel = (n: HTMLElement) => { const a = n.getBoundingClientRect(), o = el.getBoundingClientRect(); return { x: a.left - o.left, y: a.top - o.top, w: a.width, h: a.height } }
    const well = (i: number): Box => { const b = rel(wells[i]); return { ...b, r: 0.26 * b.w, s: 1, rot: 0 } }
    const sq = (x: number, y: number, w: number, rot = 0): Box => ({ x, y, w, h: w, r: 0.26 * w, s: 1, rot })
    const m = () => mode
    const home = tiles.map(() => true) // tile is packed in the badge
    let followUntil = 0
    // A packed tile sits on its spot in the badge's stack (and follows it while the badge springs).
    const start = (i: number): Box => { const c = rel(minis[i]); return sq(c.x, c.y, c.w) }
    // Real 3D for the four tool tiles and the card (stack3d.ts). It loads after first paint; without WebGL the flat tiles stay.
    let gl: { layout: (card: Rect4, wells: Rect4[], top: number) => void; tile: (i: number, b: Box, f: number) => void; dispose: () => void } | null = null, gone = false
    // Whirl: on top of its eased line each tile rides a loop that opens and closes (sin πp), and spins once. Kept out of cur so tracks stay clean.
    const sw: ({ t0: number; dur: number; R: number; th: number; turns: number; spin: number } | null)[] = tiles.map(() => null)
    const whirl = (i: number, now: number) => {
      const w = sw[i]
      if (!w || now < w.t0) return { x: 0, y: 0, rot: 0 }
      const p = Math.min(1, (now - w.t0) / w.dur), e = EASE.inOut(p), a = w.th + w.turns * 2 * Math.PI * e, k = w.R * Math.sin(Math.PI * p)
      if (p >= 1) sw[i] = null
      return { x: k * Math.cos(a), y: k * Math.sin(a), rot: 360 * w.spin * (1 - e) * (p < 1 ? 1 : 0) }
    }
    const shuffled = () => { const a = [0, 1, 2, 3]; for (let n = 3; n > 0; n--) { const j = Math.floor(Math.random() * (n + 1)); [a[n], a[j]] = [a[j], a[n]] } return [...a, 4] } // Glint always last: he speaks when he lands
    // Glint's trip: with the stack docked, scrolling carries him from his pocket to each [data-glint-stop] in page order
    // (an iframe stop gives its own .glint seat). leg = the stop he last left (0 = the pocket), trip = 0…1 on the way to the next.
    let leg = 0, trip = 0, lastOy = 0, tripRaf = 0, wasFlying = false, lastY = 0, gx = 0, gy = 0, vx = 0, vy = 0, vel = 0, spd = 0, bob = 0, lastT = 0, lastMove = 0, peeked = false, under = false, out = 0
    const stopEls = () => [...document.querySelectorAll<HTMLElement>('[data-glint-stop]')].filter(s => !(s instanceof HTMLIFrameElement) || s.contentDocument?.querySelector('.glint')) // the phone work section has no seat for him: skip it, or no later stop is reached
    const seat = (s: HTMLElement) => { // in client px
      if (s.hasAttribute('data-glint-fixed')) { const g = document.querySelector('.tg')?.getBoundingClientRect(); return g ? { x: g.left - 10 - g.height, y: g.top, w: g.height } : null } // the dock: just left of the theme switch, as tall as it
      const r = s.getBoundingClientRect()
      if (!(s instanceof HTMLIFrameElement)) return r.width ? { x: r.left, y: r.top, w: Math.min(r.width, r.height) } : null
      const g = s.contentDocument?.querySelector('.glint')?.getBoundingClientRect()
      return g?.width ? { x: r.left + g.left, y: r.top + g.top, w: g.width } : null
    }
    const away = () => leg > 0 || trip > 0
    const onTrip = (i: number, b: Box): Box => {
      if (i !== 4) return b
      if (!away()) { tiles[4].classList.remove('is-dock'); return b }
      const S = stopEls(), o = el.getBoundingClientRect()
      const at = (k: number) => { if (k === 0) return { x: b.x, y: b.y, w: b.w }; const q = S[k - 1] && seat(S[k - 1]); return q ? { x: q.x - o.left, y: q.y - o.top, w: q.w } : null }
      const back = trip === 0 && !!S[leg - 1]?.hasAttribute('data-glint-fixed'), L = back ? leg - 1 : leg, tt = back ? 1 : trip // about to leave the dock: still on it
      const A = at(L), B = at(L + 1), dock = tt === 1 && !!S[L]?.hasAttribute('data-glint-fixed') // on the dock by the theme switch
      if (!dock) tiles[4].classList.remove('is-dock')
      if (!A) return b
      if (!B) return { ...b, x: A.x, y: A.y, w: A.w, h: A.w }
      // He flies it with a cape, and with depth. Route: off his seat to the side of the page nearest both seats, then he tucks half BEHIND the
      // panels' edge and slides down it (in full view in the gaps between sections), comes back out and flies onto the next seat.
      // The scroll only sets where he should be; he gets there on a speed-limited spring, so no scroll speed can make him dart or snap.
      // He changes layer (in front / behind) only while fully clear of the panels, so the change is never seen.
      const t = tt, W = innerWidth, now = performance.now(), ease = (v: number) => v * v * (3 - 2 * v), cl = (v: number) => Math.max(0, Math.min(1, v))
      const m = W < 768 ? 30 : 40, w = Math.max(A.w + (B.w - A.w) * t, Math.min(56, A.w, B.w)) * (W >= 768 ? 1 - 0.2 * Math.sin(Math.PI * cl((t - 0.2) / 0.6)) : 1) // smaller while he is round the back: further away
      const ax = A.x + A.w / 2 + o.left, bx = B.x + B.w / 2 + o.left
      const edge = Math.abs(ax - m) + Math.abs(bx - m) < Math.abs(ax - W + m) + Math.abs(bx - W + m) ? m : W - m, far = W - edge // far = the opposite margin: he goes behind the cards at one side of the page and comes out at the other
      const mid = W >= 768 && t > 0.2 && t < 0.8, sx = gx + o.left, clear = Math.abs(sx - edge) < 14 || Math.abs(sx - far) < 14 // phones have no margin to tuck into: he stays in front
      const idle = t > 0.1 && t < 0.9 && now - lastMove > 260
      const near = Math.abs(sx - edge) < Math.abs(sx - far) ? edge : far // the side of the page he is at now
      if (!under && mid && clear) under = true
      else if (under && !mid && (clear || t === 0 || t === 1)) under = false
      if (under || t < 0.2) out = near // he flies on to the next seat from the side he actually came out at
      const tx = under ? (mid && !idle ? edge + (far - edge) * ease((t - 0.2) / 0.6) : near) // behind the cards he crosses the page; stopped, he slides out at the nearer side and peeks
        : t <= 0.2 ? ax + (edge - ax) * ease(t / 0.2) : t >= 0.8 ? out + (bx - out) * ease((t - 0.8) / 0.2) : near
      const ty = A.y + A.w / 2 + (B.y + B.w / 2 - A.y - A.w / 2) * t - Math.sin(Math.PI * cl(t / 0.2)) * 22 - Math.sin(Math.PI * cl((1 - t) / 0.2)) * 22
      // page space: a seat does not move in the page, so he settles on it exactly and scrolling never drags him off it
      const fly = cl(t / 0.06) * cl((1 - t) / 0.06), dt = now - lastT, px0 = tx - o.left
      if (dock) gy += lastOy - o.top // the dock is fixed to the screen: hold him where he is on screen, not on the page, as it scrolls
      lastOy = o.top
      if (!lastT || dt > 300) { gx = px0; gy = ty; vx = vy = vel = 0; lastT = now } // the loop was asleep (he was in the hero): start on the target
      else if (dt >= 4) {
        const h = Math.min(dt, 34) / 1000, om = 6, top = 1300 // critically damped, capped at 1300 px/s
        vx += (om * om * (px0 - gx) - 2 * om * vx) * h; vy += (om * om * (ty - gy) - 2 * om * vy) * h
        const sp = Math.hypot(vx, vy); if (sp > top) { vx *= top / sp; vy *= top / sp }
        gx += vx * h; gy += vy * h
        vel += (vx / 60 - vel) * (1 - Math.exp(-dt / 220))
        spd += ((now - lastMove < 140 ? 1 : 0) - spd) * (1 - Math.exp(-dt / 200))
        bob += ((idle ? 1 : 0) - bob) * (1 - Math.exp(-dt / 300))
        lastT = now
      }
      if (dock && Math.hypot(px0 - gx, ty - gy) < 0.5) { // settled on the dock: fixed to the screen like it, so no scroll can lag or drift him
        gx = px0; gy = ty; vx = vy = vel = 0
        tiles[4].classList.add('is-dock')
        return { ...b, x: B.x + o.left, y: B.y + o.top, w: B.w, h: B.w }
      }
      if (bob > 0.9 && !peeked) { peeked = true; head.current?.express('wink', 900); head.current?.glance(edge > W / 2 ? -1 : 1, 1200) } else if (bob < 0.2) peeked = false
      const cape = t > 0 && t < 1 ? Math.max(fly, cl(Math.hypot(px0 - gx, ty - gy) / 24), spd) : 0 // out the moment the page moves, and until he has really arrived // the cape stays out until he has really arrived
      const lean = Math.max(-8, Math.min(8, vel * 0.6)) * cape
      document.documentElement.classList.toggle('glint-under', under)
      return { ...b, x: gx - w / 2, y: gy - w / 2 + Math.sin(now / 560) * 5 * bob - 7 * spd * (1 - fly), w, h: w, rot: b.rot * (1 - cape) + lean }
    }
    // The stop positions are in page space, so they only change when the layout does: measure them at most every 300 ms, not on every scroll event.
    let atCache: number[] = [], atTime = -Infinity
    const stopsAt = (S: HTMLElement[]) => {
      const now = performance.now()
      if (atCache.length === S.length + 1 && now - atTime < 300) return atCache
      const max = document.documentElement.scrollHeight - innerHeight
      // He reaches a stop when its seat is at the middle of the screen, and stays put a little before and after it.
      // The dock is fixed to the screen, so its marker's own place in the page says when he gets there.
      const at = [0, ...S.map(s => { const q = seat(s), f = s.closest('[data-glint-frame]')?.getBoundingClientRect(), y = s.hasAttribute('data-glint-fixed') ? s.getBoundingClientRect().top : f ? f.top + f.height / 2 : q && q.y + q.w / 2; return q ? Math.min(max, Math.max(0, y! + scrollY - innerHeight / 2)) : Infinity })]
      for (let k = 1; k < at.length; k++) at[k] = Math.max(at[k], at[k - 1] + 1)
      atCache = at; atTime = now
      return at
    }
    const onResizeAt = () => { atTime = -Infinity }
    addEventListener('resize', onResizeAt)
    const onScroll = () => {
      const S = docked ? stopEls() : [], at = stopsAt(S)
      leg = 0; trip = 0
      for (let k = 0; k < at.length - 1; k++) {
        const span = at[k + 1] - at[k], d = Math.min(innerHeight * 0.2, span / 5), d1 = S[k - 1]?.hasAttribute('data-glint-fixed') ? Math.max(d, span - d - innerHeight) : d // he keeps the dock until the last screen before the next seat
        const p = Number.isFinite(span) ? Math.min(1, Math.max(0, (scrollY - at[k] - d1) / Math.max(1, span - d1 - d))) : 0
        // A short hold round each seat so he is ON it while its section is read; inside the hold he still answers every scroll by lifting off it a little (see onTrip).
        leg = k; trip = p < 0.5 ? 2 * p * p : 1 - 2 * (1 - p) * (1 - p)
        if (trip < 1) break
      }
      el.classList.toggle('is-away', leg > 0 || trip > 0.03)
      S.forEach((st, k) => st.toggleAttribute('data-glint-here', (leg === k + 1 && trip < 0.02) || (leg === k && trip > 0.98))) // his seat presses in under him
      // In flight he looks where he is going (down on the way down, up on the way back), cheers as he sets off and hops when he lands.
      // shortcut: his head only looks at the pointer, so we hand it a pointer position; give Head a look(x, y) when the mascot files are next open.
      const flying = trip > 0.02 && trip < 0.98, down = scrollY >= lastY, g = tiles[4].getBoundingClientRect()
      if (flying || wasFlying) window.dispatchEvent(new PointerEvent('pointermove', { clientX: g.left + g.width / 2, clientY: g.top + g.height * 0.45 + (flying ? (down ? 1 : -1) * innerHeight : 0) }))
      if (flying && !wasFlying && down) head.current?.express('happy', 700)
      if (!flying && wasFlying && trip >= 0.96) { head.current?.hop(); window.dispatchEvent(new CustomEvent('glint-at', { detail: S[leg] })) }
      if (scrollY !== lastY) lastMove = performance.now()
      wasFlying = flying; lastY = scrollY
      paint(4)
      if (away()) trail()
    }
    // While he is away his seat can move (the work section's intro and drag), so follow it every frame while he or the page moves.
    // Once he has held still for 20 frames the loop rests and only checks his seats 5 times a second (phone fps: no restyle every frame).
    let still = 0, lastBox = '', poll = 0, parked = false
    const seats = () => stopEls().map(s => { const q = seat(s); return q ? `${Math.round(q.x)},${Math.round(q.y)},${Math.round(q.w)}` : '' }).join()
    const trail = () => {
      clearTimeout(poll); still = 0
      if (parked) { parked = false; lastT = performance.now() - 16 } // waking from rest: keep the spring going, do not jump to the target
      if (!tripRaf) tripRaf = requestAnimationFrame(follow)
    }
    const follow = () => {
      const b = paint(4), k = [b.x, b.y, b.w, b.rot].map(v => v.toFixed(1)).join()
      still = k === lastBox ? still + 1 : 0; lastBox = k
      tripRaf = away() && still < 20 ? requestAnimationFrame(follow) : 0
      if (tripRaf || !away()) return
      parked = true
      const s0 = seats(), check = () => { if (!away() || tripRaf) return; if (seats() !== s0) trail(); else poll = window.setTimeout(check, 200) }
      poll = window.setTimeout(check, 200)
    }
    const onMsg = (e: MessageEvent) => { if (e.origin === location.origin && e.data === 'glint-speak' && trip > 0.9) { head.current?.setTalking(true); window.setTimeout(() => head.current?.setTalking(false), 1400) } }
    // A section can have him type ('glint-key' per keystroke): his mouth moves and he looks down-left at his keyboard and the window.
    const onKey = (e: Event) => { if (!away() || wasFlying) return; head.current?.word(); const g = tiles[4].getBoundingClientRect(), k = (e as CustomEvent).detail as { x: number; y: number } | null; window.dispatchEvent(new PointerEvent('pointermove', k ? { clientX: g.left + g.width / 2 + (k.x - g.left - g.width / 2) * 6, clientY: g.top + g.height / 2 + (k.y - g.top - g.height / 2) * 6 } : { clientX: g.left - innerWidth * 0.3, clientY: g.top + innerHeight * 0.35 })) }
    addEventListener('glint-key', onKey)
    // One scroll update per frame (scroll events can fire more often), run in the frame.
    let scrollRaf = 0
    const onScrollQ = () => { if (!scrollRaf) scrollRaf = requestAnimationFrame(() => { scrollRaf = 0; onScroll() }) }
    addEventListener('scroll', onScrollQ, { passive: true }); addEventListener('message', onMsg)
    const paint = (i: number, now = performance.now()) => {
      const o = whirl(i, now), c = cur[i], b = onTrip(i, o.x || o.y || o.rot ? { ...c, x: c.x + o.x, y: c.y + o.y, rot: c.rot + o.rot } : c), t = tiles[i], k = Math.min(b.w, b.h) / T
      if (gl && i < 4) gl.tile(i, b, (b.w - 15) / Math.max(1, T - 15)) // a tile grows from 15px in the badge to its well: that is its flight progress
      t.style.transform = `translate(${b.x}px, ${b.y}px) rotate(${b.rot}deg)`
      t.style.width = `${b.w}px`
      t.style.height = `${b.h}px`
      const skin = t.firstElementChild as HTMLElement
      skin.style.clipPath = squircle(b.w, b.h, b.r, b.s)
      if (i < 4) skin.style.boxShadow = `inset 0 0 ${0.03 * innerWidth * k}px #fff` // Butter: blur = 0.15 × min(20vw, 280/1400 vw); Glint has no tile
      ;(skin.firstElementChild as HTMLElement).style.transform = `translate(-50%, -50%) scale(${k})`

      return b
    }
    const talk = (on: boolean) => {
      clearTimeout(sayTimer)
      bubble.classList.toggle('is-on', on)
      head.current?.setTalking(on)
      if (on) sayTimer = window.setTimeout(() => head.current?.setTalking(false), 1400)
    }
    const frame = (now: number) => {
      let busy = false
      tiles.forEach((_, i) => {
        if (home[i] && !tracks[i].length) cur[i] = start(i)
        tracks[i] = tracks[i].filter(tr => {
          if (now < tr.t0) { busy = true; return true }
          tr.from ??= Object.fromEntries(tr.keys.map(k => [k, cur[i][k]]))
          const p = Math.min(1, (now - tr.t0) / tr.dur), e = tr.ease(p)
          for (const k of tr.keys) cur[i][k] = tr.from[k]! + (tr.to[k]! - tr.from[k]!) * e
          if (p < 1) busy = true
          return p < 1
        })
        paint(i, now)
      })
      if (live) { const e = Math.min(1, (now - t0) / total); setP(dir > 0 ? e : 1 - e) }
      if (!busy) live = false
      raf = busy || now < followUntil ? requestAnimationFrame(frame) : 0
    }
    const run = () => { if (!raf) raf = requestAnimationFrame(frame) }
    // Butter's flight (1.5s power2.inOut, ±15° tilt in and out) to a pose. 'arc' splits x and y eases so the path swings out, then down.
    const fly = (i: number, to: Box, delay: number, dur = 1500, curve: 0 | 1 | -1 = 0, spin = false) => {
      const s0 = performance.now() + delay
      const o = whirl(i, performance.now()); cur[i].x += o.x; cur[i].y += o.y; cur[i].rot += o.rot // interrupted mid-whirl: carry on from where it is
      const sgn = Math.random() < 0.5 ? -1 : 1
      sw[i] = spin ? { t0: s0, dur, R: Math.min(130, el.clientWidth * (0.05 + 0.05 * Math.random())), th: Math.random() * 6.28, turns: sgn * (0.9 + 0.5 * Math.random()), spin: i < 4 ? sgn : 0 } : null
      tracks[i] = curve
        ? [{ keys: ['w', 'h', 'r', 's'], to, t0: s0, dur, ease: EASE.inOut },
           { keys: ['x'], to, t0: s0, dur, ease: curve > 0 ? EASE.out1 : EASE.in },
           { keys: ['y'], to, t0: s0, dur, ease: curve > 0 ? EASE.in : EASE.out1 }]
        : [{ keys: ['x', 'y', 'w', 'h', 'r', 's'], to, t0: s0, dur, ease: EASE.inOut }]
      tracks[i].push(...(spin
        ? [{ keys: ['rot'], to: { rot: 0 }, t0: s0, dur, ease: EASE.inOut }] as Track[]
        : [{ keys: ['rot'], to: { rot: 15 * (2 * Math.random() - 1) }, t0: s0, dur: dur / 2, ease: EASE.in },
           { keys: ['rot'], to: { rot: 0 }, t0: s0 + dur / 2, dur: dur / 2, ease: EASE.out }] as Track[]))
      run()
    }
    // The timeline: the dock plays as a 5-second clip. Playhead + filled range run 0s → 5s on the way in and back on the way out;
    // passed seconds light up, and each tool leaves a keyframe at the moment it lands.
    const cardEl = card.current!
    const secs = [...cardEl.querySelectorAll<HTMLElement>('.hs-sec')]
    const keys = [...cardEl.querySelectorAll<HTMLElement>('.hs-key')]
    let dir = 1, keyAt = tiles.map(() => 1)
    const setP = (p: number) => {
      cardEl.style.setProperty('--p', String(p))
      clockEl.innerHTML = `${clock(p * 5000)} <i>/ 00:05</i>`
      secs.forEach((el, n) => el.classList.toggle('is-past', n <= p * 5 + 1e-3))
      keys.forEach((el, i) => el.classList.toggle('is-on', p >= keyAt[i] - 1e-3))
    }
    const placeKeys = (at: number[]) => { keyAt = at; keys.forEach((el, i) => el.style.setProperty('--k', String(at[i]))) }
    const clockRun = (ms: number, d = 1) => { t0 = performance.now(); total = ms; dir = d; live = true; run() }

    // The badge: its lead springs (elastic) to fit the tools still packed in it; empty, it shows Reflect's stars, which fly back in and sparkle.
    const lead = chipEl.querySelector<HTMLElement>('.hs-chip-lead')!
    const sparkle = () => { chipEl.classList.remove('is-sparkle'); void chipEl.offsetWidth; chipEl.classList.add('is-sparkle') }
    const setChip = () => {
      const n = home.filter(Boolean).length
      minis.forEach((mi, i) => { mi.style.display = home[i] ? '' : 'none' })
      lead.style.width = n ? `${15 + 10 * (n - 1)}px` : ''
      const was = chipEl.classList.contains('is-stack')
      chipEl.classList.toggle('is-stack', n > 0)
      chipEl.classList.toggle('is-stars-out', n > 0)
      if (was && !n) later(sparkle, 1000)
      followUntil = performance.now() + 1000
      run()
    }
    const leave = (i: number) => { home[i] = false; setChip() }

    const setIn = (v: boolean) => { docked = v; setIsIn(v); el.classList.toggle('is-landed', v); onScroll() }
    // Forward: out of the badge into the wells.
    const dockIn = () => {
      setIn(true)
      if (reduced) { tiles.forEach((_, i) => { home[i] = false; tracks[i] = []; cur[i] = well(i); paint(i) }); setChip(); setP(1); talk(true); return }
      let end = 0
      const lands: number[] = []
      if (m() === 'pop') {
        // One tool at a time; the badge springs smaller after each one leaves.
        tiles.forEach((_, i) => { later(() => leave(i), i * 420); fly(i, well(i), i * 420, 1300); end = lands[i] = i * 420 + 1300 })
      } else {
        if (m() === 'arc') tiles.forEach((_, i) => { fly(i, well(i), i * 100, 1500, 1); end = lands[i] = i * 100 + 1500 })
        else shuffled().forEach((i, n) => { fly(i, well(i), n * 150, 1750, 0, true); lands[i] = n * 150 + 1750; end = Math.max(end, lands[i]) }) // mixed order, each on its own whirl
        later(() => { tiles.forEach((_, i) => { home[i] = false }); setChip() }, 550)
      }
      placeKeys(lands.map(t => t / end))
      clockRun(end)
      later(() => talk(true), end)
    }
    // Reverse: the badge springs open for all five, then they fly back into it (last one first).
    const dockOut = () => {
      setIn(false)
      talk(false)
      const back = () => { tiles.forEach((_, i) => { home[i] = true }); setChip() }
      if (reduced) { back(); later(() => tiles.forEach((_, i) => { tracks[i] = []; cur[i] = start(i); paint(i) }), 50); return }
      minis.forEach(mi => { mi.style.display = '' })
      lead.style.width = '55px'
      chipEl.classList.add('is-stack', 'is-stars-out')
      later(() => {
        let end = 0
        ;(m() === 'arc' || m() === 'pop' ? [4, 3, 2, 1, 0] : shuffled().reverse()).forEach((i, n) => { const w = m() !== 'arc' && m() !== 'pop'; fly(i, start(i), n * (w ? 110 : 80), w ? 1650 : 1500, m() === 'arc' ? -1 : 0, w); end = n * (w ? 110 : 80) + (w ? 1650 : 1500) })
        later(back, end)
        clockRun(end, -1)
      }, 800)
    }
    const begin = (d: Dock) => {
      mode = d
      gen++
      timers.splice(0).forEach(clearTimeout)
      talk(false)
      cancelAnimationFrame(raf); raf = 0
      el.dataset.dock = d
      chipEl.classList.add('is-still')
      home.fill(true)
      setChip()
      void chipEl.offsetWidth
      chipEl.classList.remove('is-still')
      tiles.forEach((_, i) => { tracks[i] = []; sw[i] = null; cur[i] = start(i); paint(i) })
      setIn(false)
      setP(0)
      if (d !== 'tap') later(dockIn, 900)
    }
    const onChip = () => { if (mode === 'tap' && !docked) { gen++; timers.splice(0).forEach(clearTimeout); dockIn() } else sparkle() }
    chipEl.addEventListener('click', onChip)
    api.current = { start: begin, toggle: () => { gen++; timers.splice(0).forEach(clearTimeout); if (docked) dockOut(); else dockIn() } }

    const snap = () => {
      // Figma sizes a text box without the last letter's tracking, rounded up: match it so the 8px gaps land where Figma has them.
      for (const w of el.querySelectorAll<HTMLElement>('.hs-row > span')) {
        w.style.width = ''
        w.style.width = `${Math.ceil(w.getBoundingClientRect().width - (parseFloat(getComputedStyle(w).letterSpacing) || 0))}px`
      }
      T = wells[0].getBoundingClientRect().width || 1
      el.style.setProperty('--hs-t', `${T}px`)
      wells.forEach(w => { w.style.clipPath = squircle(w.offsetWidth, w.offsetHeight, 0.26 * w.offsetWidth, 1) })
      gl?.layout(rel(cardEl), wells.map(rel), rel(chipEl).y)
      if (!raf) tiles.forEach((_, i) => { tracks[i] = []; cur[i] = docked ? well(i) : start(i); paint(i) })
      // Glint's line floats above him: the tail (10% in from the right) points down at his head.
      const b = rel(wells[4]); const rl = rel(el.querySelector<HTMLElement>('.hs-ruler')!); bubble.style.left = `${b.x + b.w * 0.68}px`; bubble.style.top = `${Math.min(rl.y - 4, b.y)}px` // above the ruler, so the playhead's 5s end and the keyframes stay in view
    }
    let lastW = 0
    const ro = new ResizeObserver(() => { if (el.clientWidth !== lastW) { lastW = el.clientWidth; snap() } })
    ro.observe(el)
    void document.fonts.ready.then(() => { if (gone) return; snap(); begin(mode) }) // an unmounted copy must not start: it kept painting Glint at a stale seat
    void import('./stack3d.ts').then(m => {
      if (gone) return
      try { gl = m.mountStack3D(el) } catch { return }
      el.classList.add('is-3d')
      gl.layout(rel(cardEl), wells.map(rel), rel(chipEl).y)
      tiles.forEach((_, i) => paint(i))
    })
    return () => { removeEventListener('scroll', onScrollQ); cancelAnimationFrame(scrollRaf); removeEventListener('resize', onResizeAt); removeEventListener('message', onMsg); removeEventListener('glint-key', onKey); cancelAnimationFrame(tripRaf); clearTimeout(poll); gone = true; gl?.dispose(); el.classList.remove('is-3d'); chipEl.removeEventListener('click', onChip); gen++; cancelAnimationFrame(raf); clearTimeout(sayTimer); timers.forEach(clearTimeout); ro.disconnect() }
  }, [])

  const choose = (d: Dock) => { setDock(d); api.current?.start(d) }
  const back = 'Send the stack back to the badge'
  const hint = DOCKS.find(d => d.k === dock)?.hint
  return (
    <section className="hs" ref={root} data-dock={dock}>
      <div className="hs-text">
        <p className="hs-chip" ref={chip}>
          <span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span><span className="hs-chip-stack" aria-hidden="true">{STACK.map(s => <i key={s.name} />)}</span></span>
          <span className="hs-chip-text">One Man Design Agency</span>
        </p>
        <div className="hs-copy">
          <h1 className="hs-h1" aria-label="Senior design and code from one person">
            <span className="hs-row" aria-hidden="true"><span>Senior</span><span>design</span><span>and</span><span>code</span></span>
            <span className="hs-row" aria-hidden="true"><span>from</span><span>one</span><span>person</span></span>
          </h1>
          <p className="hs-body">Websites and product UI, designed in Figma <br />and built in code by one person.</p>
        </div>
        <a className="hs-wiza" href="#/studio">
          <i className="hs-wiza-ring" /><i className="hs-wiza-cover" /><i className="hs-wiza-glow" />
          <span className="hs-wiza-fx"><Particles /></span>
          <span className="hs-wiza-label">Start a project</span>
        </a>
      </div>
      {/* Butter's timeline panel, 1:1 (sizes in 1/1372 of its width). */}
      <div className="hs-card" ref={card}>
        <button className="hs-pause" type="button" aria-label={isIn ? back : 'Dock the stack'} title={isIn ? back : 'Dock the stack'} onClick={() => api.current?.toggle()}><DockIcon out={isIn} /></button>
        <span className="hs-time" ref={time}>00:00.00 <i>/ 00:02</i></span>
        <i className="hs-div" aria-hidden="true" />
        <span className="hs-dur">Stack <b>5</b> tools</span>
        {hint && !isIn && <span className="hs-hint">{hint}</span>}
        <div className="hs-ruler" aria-hidden="true">
          {Array.from({ length: 7 }, (_, n) => <span className="hs-sec" key={n} style={{ left: `calc(var(--u) * ${27.5 + n * 219.4})` }}>{n}s</span>)}
          {Array.from({ length: 6 }, (_, n) => [-2, -1, 0, 1, 2].map(k => <i className="hs-tick" key={`${n}${k}`} style={{ left: `calc(var(--u) * ${137.2 + n * 219.4 + k * 34.25})` }} />))}
          <i className="hs-range" />
          {STACK.map(s => <i className={`hs-key ${s.cls}`} key={s.name} title={`${s.name} docked`} />)}
          <i className="hs-head" />
        </div>
        <div className="hs-cslots">
          {STACK.map(s => <span className="hs-cslot" key={s.name}><span className="hs-ghost">{s.ghost}</span><span className="hs-ghost-name">{s.name}</span></span>)}
        </div>
      </div>
      <ul className="hs-tiles" aria-label="My tech stack">
        {STACK.map((s, i) => (
          <li className={`hs-tile ${s.cls}`} key={s.name} aria-label={s.name}>
            <div className="hs-skin"><div className="hs-face">{i === 4 ? <div className="hs-seat" ref={seat} /> : s.face}</div></div>
          </li>
        ))}
      </ul>
      <p className="hs-say" ref={say} aria-live="polite">This is my tech stack</p>
      <div className="hs-pick" role="radiogroup" aria-label="How the stack docks">
        {DOCKS.map(d => <button key={d.k} type="button" role="radio" aria-checked={dock === d.k} onClick={() => choose(d.k)}>{d.label}</button>)}
      </div>
    </section>
  )
}
