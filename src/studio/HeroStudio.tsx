import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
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
}
type Box = { x: number; y: number; w: number; h: number; r: number; s: number; rot: number }
type Track = { keys: (keyof Box)[]; to: Partial<Box>; t0: number; dur: number; ease: (t: number) => number; from?: Partial<Box> }

const Sparkle = () => (
  <svg viewBox="3 3.5 18.5 17" width="13" height="12" aria-hidden="true">
    <defs><linearGradient id="hs-spark" x1="3" y1="20" x2="21.5" y2="20.0025" gradientUnits="userSpaceOnUse"><stop stopColor="#E59CFF" /><stop offset=".5" stopColor="#BA9CFF" /><stop offset="1" stopColor="#9CB2FF" /></linearGradient></defs>
    <g fill="url(#hs-spark)">
      <path d="M9 6.5C9 6.32741 8.86009 6.1875 8.6875 6.1875C7.65196 6.1875 6.8125 5.34804 6.8125 4.3125C6.8125 4.13991 6.67259 4 6.5 4C6.32741 4 6.1875 4.13991 6.1875 4.3125C6.1875 5.34804 5.34804 6.1875 4.3125 6.1875C4.13991 6.1875 4 6.32741 4 6.5C4 6.67259 4.13991 6.8125 4.3125 6.8125C5.34804 6.8125 6.1875 7.65196 6.1875 8.6875C6.1875 8.86009 6.32741 9 6.5 9C6.67259 9 6.8125 8.86009 6.8125 8.6875C6.8125 7.65196 7.65196 6.8125 8.6875 6.8125C8.86009 6.8125 9 6.67259 9 6.5Z" />
      <path d="M16.5 6C16.5 5.72386 16.2761 5.5 16 5.5C15.7239 5.5 15.5 5.72386 15.5 6C15.5 8.48488 13.4852 10.5 11 10.5C10.7239 10.5 10.5 10.7239 10.5 11C10.5 11.2761 10.7239 11.5 11 11.5C13.4853 11.5 15.5 13.5142 15.5 16C15.5 16.2761 15.7239 16.5 16 16.5C16.2761 16.5 16.5 16.2761 16.5 16C16.5 13.5141 18.5141 11.5 21 11.5C21.2761 11.5 21.5 11.2761 21.5 11C21.5 10.7239 21.2761 10.5 21 10.5C18.5142 10.5 16.5 8.48492 16.5 6Z" />
      <path d="M7.5 12.5C7.5 12.2239 7.27614 12 7 12C6.72386 12 6.5 12.2239 6.5 12.5C6.5 14.1569 5.15686 15.5 3.5 15.5C3.22386 15.5 3 15.7239 3 16C3 16.2761 3.22386 16.5 3.5 16.5C5.15686 16.5 6.5 17.8431 6.5 19.5C6.5 19.7761 6.72386 20 7 20C7.27614 20 7.5 19.7761 7.5 19.5C7.5 17.8431 8.84314 16.5 10.5 16.5C10.7761 16.5 11 16.2761 11 16C11 15.7239 10.7761 15.5 10.5 15.5C8.84314 15.5 7.5 14.1569 7.5 12.5Z" />
    </g>
  </svg>
)
const FigmaMark = ({ mono = false }: { mono?: boolean }) => (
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
  { name: 'Glint', cls: 'is-glint', face: null, ghost: <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeWidth="1.5" /><circle cx="9" cy="11" r="1.2" fill="currentColor" /><circle cx="15" cy="11" r="1.2" fill="currentColor" /><path d="M9.5 14.5q2.5 2 5 0" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" /></svg> },
]

// Wiza's floating particles: about 9 dots a layer (two layers), 1–2px, white at 10–70%, drifting and fading.
function Particles() {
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

type Dock = 'drop' | 'click' | 'chip' | 'deal' | 'drag' | 'headline'
const DOCKS: { k: Dock; label: string; hint?: string }[] = [
  { k: 'drop', label: '1 · Drop in' },
  { k: 'click', label: '2 · Click to dock', hint: 'Click anywhere to dock the stack' },
  { k: 'chip', label: '3 · From the chip' },
  { k: 'deal', label: '4 · Glint deals' },
  { k: 'drag', label: '5 · Drag to dock', hint: 'Drag each tool into its slot' },
  { k: 'headline', label: '6 · From the headline' },
]
// Where the tiles wait in "Click" and "Drag": in the empty margins beside the headline (x from the centre, y from the top; size × tile).
const SCATTER = [{ x: -470, y: 190, k: 0.62, r: -12 }, { x: 470, y: 170, k: 0.62, r: 10 }, { x: -430, y: 420, k: 0.58, r: 9 }, { x: 445, y: 400, k: 0.58, r: -8 }, { x: 330, y: 470, k: 0.52, r: 6 }]
// Butter's readout: elapsed with hundredths in white, the total in whole seconds in grey ("00:01.25 / 00:12").
const whole = (ms: number) => `00:${String(Math.ceil(ms / 1000)).padStart(2, '0')}`
const clock = (ms: number) => { const s = Math.max(0, ms) / 1000; return `00:${String(Math.floor(s)).padStart(2, '0')}.${String(Math.floor((s % 1) * 100)).padStart(2, '0')}` }

export function HeroStudio() {
  const root = useRef<HTMLElement>(null)
  const card = useRef<HTMLDivElement>(null)
  const say = useRef<HTMLParagraphElement>(null)
  const seat = useRef<HTMLDivElement>(null)
  const time = useRef<HTMLSpanElement>(null)
  const head = useRef<Head | null>(null)
  const [dock, setDock] = useState<Dock>(() => {
    const k = new URLSearchParams(location.hash.split('?')[1] ?? '').get('dock')
    return DOCKS.some(d => d.k === k) ? (k as Dock) : 'drop'
  })
  const api = useRef<{ start: (d: Dock) => void } | null>(null)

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
    const el = root.current!, cardEl = card.current!, bubble = say.current!, clockEl = time.current!
    const tiles = [...el.querySelectorAll<HTMLElement>('.hs-tile')]
    const wells = [...el.querySelectorAll<HTMLElement>('.hs-cslot')]
    const minis = [...el.querySelectorAll<HTMLElement>('.hs-chip-stack i')]
    const slots = [...el.querySelectorAll<HTMLElement>('.hs-slot')]
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
    const cur: Box[] = tiles.map(() => ({ x: 0, y: 0, w: 0, h: 0, r: 0, s: 1, rot: 0 }))
    const tracks: Track[][] = tiles.map(() => [])
    const docked = tiles.map(() => false)
    let mode: Dock = 'drop', T = 1, raf = 0, sayTimer = 0, t0 = 0, total = 0, live = false
    const timers: number[] = []
    const later = (fn: () => void, ms: number) => timers.push(window.setTimeout(fn, ms))

    const rel = (n: HTMLElement) => { const a = n.getBoundingClientRect(), o = el.getBoundingClientRect(); return { x: a.left - o.left, y: a.top - o.top, w: a.width, h: a.height } }
    const well = (i: number): Box => { const b = rel(wells[i]); return { ...b, r: 0.26 * b.w, s: 1, rot: 0 } }
    const square = (b: { x: number; y: number; w: number; h: number }, rot = 0): Box => ({ ...b, r: 0.26 * Math.min(b.w, b.h), s: 1, rot })
    const phone = () => el.clientWidth < 768
    // Each version's waiting pose.
    const start = (i: number): Box => {
      const m = phone() ? 'drop' : mode
      if (m === 'click' || m === 'drag') { const p = SCATTER[i], w = T * p.k; return square({ x: el.clientWidth / 2 + p.x - w / 2, y: p.y - w / 2, w, h: w }, p.r) }
      if (m === 'chip') return square(rel(minis[i]))
      if (m === 'headline') { const b = rel(slots[Math.min(i, slots.length - 1)]); return { ...b, r: parseFloat(getComputedStyle(slots[0]).borderTopLeftRadius), s: 0, rot: 0, ...(i >= slots.length ? { y: -el.getBoundingClientRect().top - b.h - 24 } : {}) } }
      if (m === 'deal' && i < 4) return well(4)
      const b = well(i); return { ...b, y: -el.getBoundingClientRect().top - b.h - 24 } // just above the top edge of the screen
    }
    const paint = (i: number) => {
      const b = cur[i], t = tiles[i], k = Math.min(b.w, b.h) / T
      t.style.transform = `translate(${b.x}px, ${b.y}px) rotate(${b.rot}deg)`
      t.style.width = `${b.w}px`
      t.style.height = `${b.h}px`
      const skin = t.firstElementChild as HTMLElement
      skin.style.clipPath = squircle(b.w, b.h, b.r, b.s)
      skin.style.boxShadow = `inset 0 0 ${0.03 * innerWidth * k}px #fff` // Butter: blur = 0.15 × min(20vw, 280/1400 vw)
      ;(skin.firstElementChild as HTMLElement).style.transform = `translate(-50%, -50%) scale(${k})`
    }
    const talk = (on: boolean) => {
      clearTimeout(sayTimer)
      bubble.classList.toggle('is-on', on)
      head.current?.setTalking(on)
      if (on) sayTimer = window.setTimeout(() => head.current?.setTalking(false), 1400)
    }
    const checkAll = () => { if (docked.every(Boolean) && !el.classList.contains('is-landed')) { el.classList.add('is-landed'); talk(true) } }
    const frame = (now: number) => {
      let busy = false
      tiles.forEach((_, i) => {
        tracks[i] = tracks[i].filter(tr => {
          if (now < tr.t0) { busy = true; return true }
          tr.from ??= Object.fromEntries(tr.keys.map(k => [k, cur[i][k]]))
          const p = Math.min(1, (now - tr.t0) / tr.dur), e = tr.ease(p)
          for (const k of tr.keys) cur[i][k] = tr.from[k]! + (tr.to[k]! - tr.from[k]!) * e
          if (p < 1) busy = true
          return p < 1
        })
        paint(i)
      })
      if (live) clockEl.innerHTML = `${clock(Math.min(total, now - t0))} <i>/ ${whole(total)}</i>`
      if (!busy) live = false
      raf = busy || drag ? requestAnimationFrame(frame) : 0
    }
    const run = () => { if (!raf) raf = requestAnimationFrame(frame) }
    // Butter's flight into a tile's well.
    const fly = (i: number, delay: number, dur = 1500) => {
      const s0 = performance.now() + delay
      tracks[i] = [
        { keys: ['x', 'y', 'w', 'h', 'r', 's'], to: well(i), t0: s0, dur, ease: EASE.inOut },
        { keys: ['rot'], to: { rot: 15 * (2 * Math.random() - 1) }, t0: s0, dur: dur / 2, ease: EASE.in },
        { keys: ['rot'], to: { rot: 0 }, t0: s0 + dur / 2, dur: dur / 2, ease: EASE.out },
      ]
      later(() => { docked[i] = true; checkAll() }, delay + dur)
      run()
    }
    const clockStart = (ms: number) => { t0 = performance.now(); total = ms; live = true; run() }
    const dockAll = (order: number[], gap: number) => {
      if (reduced) { tiles.forEach((_, i) => { cur[i] = well(i); docked[i] = true; paint(i) }); checkAll(); return }
      clockStart(1500 + gap * (order.length - 1))
      order.forEach((i, n) => fly(i, n * gap))
    }
    const place = () => tiles.forEach((_, i) => { tracks[i] = []; cur[i] = docked[i] ? well(i) : start(i); paint(i) })
    let waiting = false
    const begin = (d: Dock) => {
      mode = d
      timers.splice(0).forEach(clearTimeout)
      docked.fill(false)
      el.classList.remove('is-landed')
      el.dataset.dock = phone() ? 'drop' : d
      talk(false)
      cancelAnimationFrame(raf); raf = 0
      clockEl.innerHTML = `${clock(0)} <i>/ ${whole(1900)}</i>`
      tiles.forEach(t => { t.style.zIndex = '' })
      place()
      waiting = false
      const m = phone() ? 'drop' : d
      if (m === 'drop' || m === 'headline') later(() => dockAll([0, 1, 2, 3, 4], 100), m === 'drop' ? 200 : 900)
      if (m === 'chip') later(() => dockAll([0, 1, 2, 3, 4], 120), 900)
      if (m === 'click' || m === 'drag') waiting = true
      if (m === 'deal') {
        tiles[4].style.zIndex = '2'
        clockStart(1500 + 400 + 3 * 350 + 1500)
        fly(4, 200)
        ;[3, 2, 1, 0].forEach((i, n) => later(() => fly(i, 0), 200 + 1500 + 200 + n * 350))
      }
    }
    api.current = { start: begin }

    // 2 · Click: a click anywhere docks the stack.
    const onClick = (e: PointerEvent) => {
      if (mode !== 'click' || !waiting || (e.target as HTMLElement).closest('.hs-pick, .hs-pause')) return
      waiting = false
      dockAll([0, 1, 2, 3, 4], 100)
    }
    // 5 · Drag: pick a tile up, drop it near its slot and it docks; anywhere else it floats back.
    let drag: { i: number; dx: number; dy: number } | null = null
    const onDown = (e: PointerEvent) => {
      const t = (e.target as HTMLElement).closest<HTMLElement>('.hs-tile')
      if (mode !== 'drag' || !t || phone()) return
      const i = tiles.indexOf(t)
      if (docked[i]) return
      e.preventDefault()
      const o = el.getBoundingClientRect()
      const w = well(i).w
      tracks[i] = [{ keys: ['w', 'h', 'r', 'rot'], to: { w, h: w, r: 0.26 * w, rot: 0 }, t0: performance.now(), dur: 250, ease: EASE.out }]
      drag = { i, dx: e.clientX - o.left - cur[i].x - cur[i].w / 2, dy: e.clientY - o.top - cur[i].y - cur[i].h / 2 }
      t.classList.add('is-held')
      run()
    }
    const onMove = (e: PointerEvent) => {
      if (!drag) return
      const o = el.getBoundingClientRect(), b = cur[drag.i]
      b.x = e.clientX - o.left - drag.dx - b.w / 2
      b.y = e.clientY - o.top - drag.dy - b.h / 2
    }
    const onUp = () => {
      if (!drag) return
      const { i } = drag, b = cur[i], w = well(i)
      drag = null
      tiles[i].classList.remove('is-held')
      const near = Math.hypot(b.x + b.w / 2 - (w.x + w.w / 2), b.y + b.h / 2 - (w.y + w.h / 2)) < w.w * 0.9
      if (near) { tracks[i] = [{ keys: ['x', 'y', 'w', 'h', 'r', 's', 'rot'], to: w, t0: performance.now(), dur: 450, ease: EASE.out }]; later(() => { docked[i] = true; checkAll() }, 450) }
      else tracks[i] = [{ keys: ['x', 'y', 'w', 'h', 'r', 's', 'rot'], to: start(i), t0: performance.now(), dur: 600, ease: EASE.inOut }]
      run()
    }
    // Butter's pause button plays the dock again.
    const onReplay = () => begin(mode)
    const pause = el.querySelector<HTMLElement>('.hs-pause')!
    pause.addEventListener('click', onReplay)
    addEventListener('pointerdown', onClick)
    el.addEventListener('pointerdown', onDown)
    addEventListener('pointermove', onMove)
    addEventListener('pointerup', onUp)

    const snap = () => {
      // Figma sizes a text box without the last letter's tracking, rounded up: match it so the 8px gaps land where Figma has them.
      for (const w of el.querySelectorAll<HTMLElement>('.hs-row > span')) {
        w.style.width = ''
        w.style.width = `${Math.ceil(w.getBoundingClientRect().width - (parseFloat(getComputedStyle(w).letterSpacing) || 0))}px`
      }
      T = wells[0].getBoundingClientRect().width || 1
      el.style.setProperty('--hs-t', `${T}px`)
      wells.forEach(w => { w.style.clipPath = squircle(w.offsetWidth, w.offsetHeight, 0.26 * w.offsetWidth, 1) })
      if (!raf) place()
      // Glint's line: in the controls row, right-aligned over tile 5.
      const b = rel(wells[4]), c = rel(cardEl); bubble.style.left = `${b.x + b.w}px`; bubble.style.top = `${c.y + c.w * 0.012}px`
    }
    let lastW = 0
    const ro = new ResizeObserver(() => { if (el.clientWidth !== lastW) { lastW = el.clientWidth; snap() } })
    ro.observe(el)
    void document.fonts.ready.then(() => { snap(); begin(mode) })
    return () => {
      cancelAnimationFrame(raf); clearTimeout(sayTimer); timers.forEach(clearTimeout); ro.disconnect()
      pause.removeEventListener('click', onReplay); removeEventListener('pointerdown', onClick); el.removeEventListener('pointerdown', onDown)
      removeEventListener('pointermove', onMove); removeEventListener('pointerup', onUp)
    }
  }, [])

  const choose = (d: Dock) => { setDock(d); api.current?.start(d) }
  const hint = DOCKS.find(d => d.k === dock)?.hint
  const slot = <i className="hs-slot" />
  return (
    <section className="hs" ref={root} data-dock={dock}>
      <div className="hs-text">
        <p className="hs-chip">
          <span className="hs-chip-dot"><Sparkle /></span>
          <span className="hs-chip-stack" aria-hidden="true">{STACK.map(s => <i key={s.name} />)}</span>
          One Man Design Agency
        </p>
        <div className="hs-copy">
          <h1 className="hs-h1" aria-label="This is the Header 1 with nice Images">
            <span className="hs-row" aria-hidden="true"><span>This</span>{slot}<span>is</span><span>the</span>{slot}<span>Header</span><span className="hs-one">1</span></span>
            <span className="hs-row" aria-hidden="true"><span>with</span>{slot}<span>nice</span><span>Images</span></span>
          </h1>
          <p className="hs-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
        </div>
        <a className="hs-wiza" href="#/studio">
          <i className="hs-wiza-ring" /><i className="hs-wiza-cover" /><i className="hs-wiza-glow" />
          <span className="hs-wiza-fx"><Particles /></span>
          <span className="hs-wiza-label">Start a project</span>
        </a>
      </div>
      {/* Butter's timeline panel, 1:1 (sizes in 1/1372 of its width). */}
      <div className="hs-card" ref={card}>
        <button className="hs-pause" type="button" aria-label="Play the dock again"><i /><i /></button>
        <span className="hs-time" ref={time}>00:00.00 <i>/ 00:02</i></span>
        <i className="hs-div" aria-hidden="true" />
        <span className="hs-dur">Stack <b>5</b> tools</span>
        {hint && <span className="hs-hint">{hint}</span>}
        <div className="hs-ruler" aria-hidden="true">
          {Array.from({ length: 7 }, (_, n) => <span className="hs-sec" key={n} style={{ left: `calc(var(--u) * ${27.5 + n * 219.4})` }}>{n}s</span>)}
          {Array.from({ length: 6 }, (_, n) => [-2, -1, 0, 1, 2].map(k => <i className="hs-tick" key={`${n}${k}`} style={{ left: `calc(var(--u) * ${137.2 + n * 219.4 + k * 34.25})` }} />))}
          <i className="hs-range" />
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
