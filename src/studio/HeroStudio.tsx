import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import type { Head } from '../components/mascot/buddyHead.ts'
import { CLAUDE, GITHUB, OPENAI } from './stackIcons.ts'
import './hero-studio.css'

/* Studio hero, built 1:1 from the user's Figma frame "Design As a Service - Hero" (22 Dec).
   Headline: Cal.com-style inline image slots (the user's images go there). Chip: Reflect's star.
   CTA: Framer University's Wiza button. Card: Butter's timeline panel; the stack tiles drop from the
   top edge into its wells with Butter's flight (chunk 894: 1.5s power2.inOut, 0.1s stagger, random
   ±15° tilt in 0.75s power2.in then back in 0.75s power2.out). */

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
const FigmaMark = () => (
  <svg viewBox="0 0 38 57" aria-hidden="true">
    <path fill="#1ABCFE" d="M19 28.5a9.5 9.5 0 1 1 19 0 9.5 9.5 0 0 1-19 0z" />
    <path fill="#0ACF83" d="M0 47.5A9.5 9.5 0 0 1 9.5 38H19v9.5a9.5 9.5 0 1 1-19 0z" />
    <path fill="#FF7262" d="M19 0v19h9.5a9.5 9.5 0 1 0 0-19H19z" />
    <path fill="#F24E1E" d="M0 9.5A9.5 9.5 0 0 0 9.5 19H19V0H9.5A9.5 9.5 0 0 0 0 9.5z" />
    <path fill="#A259FF" d="M0 28.5A9.5 9.5 0 0 0 9.5 38H19V19H9.5A9.5 9.5 0 0 0 0 28.5z" />
  </svg>
)
const Mark = ({ d }: { d: string }) => <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d={d} /></svg>

const STACK: { name: string; cls: string; face: ReactNode }[] = [
  { name: 'Claude', cls: 'is-claude', face: <Mark d={CLAUDE} /> },
  { name: 'Figma', cls: 'is-figma', face: <FigmaMark /> },
  { name: 'GitHub', cls: 'is-github', face: <Mark d={GITHUB} /> },
  { name: 'ChatGPT', cls: 'is-gpt', face: <Mark d={OPENAI} /> },
  { name: 'Glint', cls: 'is-glint', face: null },
]

// The user's own Claude skills (C:\Users\Kuki\.claude\skills), shown as files.
const SKILLS = ['design-brief', 'design-critique', 'edge-cases', 'unslop', 'live-website-editor']
type StripKind = 'ruler' | 'skills' | 'scrubber'
const STRIPS: { k: StripKind; label: string }[] = [{ k: 'ruler', label: 'A · Figma ruler' }, { k: 'skills', label: 'B · Skill files' }, { k: 'scrubber', label: 'C · Butter scrubber' }]
// Butter's timeline row: each tile 18.41% of the panel width, 1.5% padding, spread edge to edge.
const TILE = 18.41, PAD = 1.5, GAP = (100 - 2 * PAD - 5 * TILE) / 4
const leftOf = (i: number) => PAD + i * (TILE + GAP)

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

// The control strip above the tiles, in three versions for the user to pick from.
function Strip({ kind, sel, cw }: { kind: StripKind; sel: number; cw: number }) {
  const on = sel >= 0, l = leftOf(Math.max(0, sel))
  if (kind === 'skills') return (
    <div className="hs-strip is-skills" aria-label="Claude skills I work with">
      {SKILLS.map(s => <span className="hs-md" key={s}><i aria-hidden="true">MD</i>{s}.md</span>)}
    </div>
  )
  if (kind === 'ruler') {
    const x0 = Math.round((l / 100) * cw), x1 = Math.round(((l + TILE) / 100) * cw)
    const marks = Array.from({ length: Math.floor(cw / 100) }, (_, i) => (i + 1) * 100).filter(m => m < cw - 40)
    return (
      <div className="hs-strip is-ruler" aria-hidden="true">
        <i className="hs-strip-bg" />
        {on && <i className="hs-band" style={{ left: `${l}%`, width: `${TILE}%` }} />}
        {marks.map(m => <span className={`hs-mark${on && Math.abs(m - x0) < 44 || on && Math.abs(m - x1) < 44 ? ' is-hid' : ''}`} key={m} style={{ left: `${(m / cw) * 100}%` }}>{m}</span>)}
        {on && <><b className="hs-edge" style={{ left: `${l}%` }}>{x0}</b><b className="hs-edge" style={{ left: `${l + TILE}%` }}>{x1}</b></>}
      </div>
    )
  }
  const span = (100 - 2 * PAD) / 7
  return (
    <div className="hs-strip is-scrub" aria-hidden="true">
      {Array.from({ length: 36 }, (_, i) => i % 5 ? <i className="hs-tick" key={i} style={{ left: `${PAD + (i / 5) * span}%` }} /> : <span className="hs-sec" key={i} style={{ left: `${PAD + (i / 5) * span}%` }}>{i / 5}s</span>)}
      <i className="hs-range" style={on ? { left: `${l}%`, width: `${TILE}%` } : { left: `${leftOf(1)}%`, width: `${leftOf(3) - leftOf(1)}%` }} />
    </div>
  )
}

export function HeroStudio() {
  const root = useRef<HTMLElement>(null)
  const card = useRef<HTMLDivElement>(null)
  const say = useRef<HTMLParagraphElement>(null)
  const seat = useRef<HTMLDivElement>(null)
  const head = useRef<Head | null>(null)
  const [strip, setStrip] = useState<StripKind>(() => {
    const k = new URLSearchParams(location.hash.split('?')[1] ?? '').get('card')
    return STRIPS.some(s => s.k === k) ? (k as StripKind) : 'ruler'
  })
  const [sel, setSel] = useState(-1)
  const [cw, setCw] = useState(1029)
  const landed = useRef(false)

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
    const el = root.current!, cardEl = card.current!, bubble = say.current!
    const tiles = [...el.querySelectorAll<HTMLElement>('.hs-tile')]
    const wells = [...el.querySelectorAll<HTMLElement>('.hs-cslot')]
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches
    const cur: Box[] = tiles.map(() => ({ x: 0, y: 0, w: 0, h: 0, r: 0, s: 1, rot: 0 }))
    const tracks: Track[][] = tiles.map(() => [])
    let T = 1, raf = 0, sayTimer = 0, landTimer = 0

    const rel = (n: HTMLElement) => { const a = n.getBoundingClientRect(), o = el.getBoundingClientRect(); return { x: a.left - o.left, y: a.top - o.top, w: a.width, h: a.height } }
    const well = (i: number): Box => { const b = rel(wells[i]); return { ...b, r: 0.26 * b.w, s: 1, rot: 0 } }
    // Just above the top edge of the screen, straight over its well.
    const above = (i: number): Box => { const b = well(i); return { ...b, y: -el.getBoundingClientRect().top - b.h - 24 } }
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
    const land = () => { landed.current = true; el.classList.add('is-landed'); talk(true); setSel(4) }
    const snap = () => {
      // Figma sizes a text box without the last letter's tracking, rounded up: match it so the 8px gaps land where Figma has them.
      for (const w of el.querySelectorAll<HTMLElement>('.hs-row > span')) {
        w.style.width = ''
        w.style.width = `${Math.ceil(w.getBoundingClientRect().width - (parseFloat(getComputedStyle(w).letterSpacing) || 0))}px`
      }
      T = wells[0].getBoundingClientRect().width || 1
      el.style.setProperty('--hs-t', `${T}px`)
      setCw(cardEl.clientWidth)
      wells.forEach(w => { w.style.clipPath = squircle(w.offsetWidth, w.offsetHeight, 0.26 * w.offsetWidth, 1) })
      tiles.forEach((_, i) => { tracks[i] = []; cur[i] = landed.current ? well(i) : above(i); paint(i) })
      // In the label row, right-aligned over tile 5, clear of the strip.
      const b = rel(wells[4]), c = rel(cardEl); bubble.style.left = `${b.x + b.w}px`; bubble.style.top = `${c.y + 18}px`
    }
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
      raf = busy ? requestAnimationFrame(frame) : 0
    }
    const drop = () => {
      clearTimeout(landTimer)
      if (reduced) { landed.current = true; snap(); land(); return }
      const now = performance.now()
      tiles.forEach((_, i) => {
        cur[i] = above(i)
        const t0 = now + i * 100
        tracks[i] = [
          { keys: ['x', 'y', 'w', 'h', 'r', 's'], to: well(i), t0, dur: 1500, ease: EASE.inOut },
          { keys: ['rot'], to: { rot: 15 * (2 * Math.random() - 1) }, t0, dur: 750, ease: EASE.in },
          { keys: ['rot'], to: { rot: 0 }, t0: t0 + 750, dur: 750, ease: EASE.out },
        ]
      })
      landTimer = window.setTimeout(land, 1500 + 4 * 100)
      if (!raf) raf = requestAnimationFrame(frame)
    }
    const reset = () => {
      clearTimeout(landTimer)
      landed.current = false
      el.classList.remove('is-landed')
      talk(false)
      setSel(-1)
      cancelAnimationFrame(raf); raf = 0
      tiles.forEach((_, i) => { tracks[i] = []; cur[i] = above(i); paint(i) })
    }

    // The tiles drop in the moment the card comes into view, and go back up once it has left the screen.
    let dropped = false
    const io = new IntersectionObserver(([e]) => {
      if (e.intersectionRatio >= 0.35 && !dropped) { dropped = true; drop() }
      else if (!e.isIntersecting && dropped) { dropped = false; reset() }
    }, { threshold: [0, 0.35] })
    let lastW = 0
    const ro = new ResizeObserver(() => { if (el.clientWidth !== lastW) { lastW = el.clientWidth; snap() } })
    ro.observe(el)
    void document.fonts.ready.then(() => { snap(); io.observe(cardEl) })
    return () => { cancelAnimationFrame(raf); clearTimeout(sayTimer); clearTimeout(landTimer); io.disconnect(); ro.disconnect() }
  }, [])

  const slot = <i className="hs-slot" />
  const pick = (i: number) => () => { if (landed.current) setSel(i) }
  return (
    <section className={`hs is-${strip}`} ref={root}>
      <div className="hs-text">
        <p className="hs-chip"><span className="hs-chip-dot"><Sparkle /></span>One Man Design Agency</p>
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
      <div className="hs-card" ref={card}>
        <span className="hs-pause" aria-hidden="true" />
        <span className="hs-label">My tech stack</span>
        {strip === 'scrubber' && <span className="hs-meta" aria-hidden="true">Stack <b>5</b> tools</span>}
        <Strip kind={strip} sel={sel} cw={cw} />
        <div className="hs-cslots" aria-hidden="true">{STACK.map(s => <span className="hs-cslot" key={s.name} />)}</div>
        {strip === 'ruler' && sel >= 0 && (
          <div className="hs-select" style={{ left: `${leftOf(sel)}%`, width: `${TILE}%`, bottom: `${(PAD / 100) * cw}px` }} aria-hidden="true">
            <i /><i /><i /><i /><b>{Math.round((TILE / 100) * cw)} × {Math.round((TILE / 100) * cw)}</b>
          </div>
        )}
      </div>
      <ul className="hs-tiles" aria-label="My tech stack">
        {STACK.map((s, i) => (
          <li className={`hs-tile ${s.cls}`} key={s.name} aria-label={s.name} onMouseEnter={pick(i)} onMouseLeave={pick(4)}>
            <div className="hs-skin"><div className="hs-face">{i === 4 ? <div className="hs-seat" ref={seat} /> : s.face}</div></div>
          </li>
        ))}
      </ul>
      <p className="hs-say" ref={say} aria-live="polite">This is my tech stack</p>
      <div className="hs-pick" role="radiogroup" aria-label="Card top strip version">
        {STRIPS.map(s => <button key={s.k} type="button" role="radio" aria-checked={strip === s.k} onClick={() => setStrip(s.k)}>{s.label}</button>)}
      </div>
    </section>
  )
}
