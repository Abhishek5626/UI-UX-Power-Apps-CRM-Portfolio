import { ChipIcon } from './ChipIcon.tsx'
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import './about-studio.css'
import { chromeBall } from './chromeBall.ts'

/* About me, played the way adamperlis.com plays its statement (measured there): a small chrome ball sits on the first word, then hops
   word to word at about four words a second and each word lights as it lands; a finished line dims to half, the next line appears;
   after the last word it hops off to the upper right and the link card rises in.
   It plays once when the section is in view (the reference also pins the page while it plays; that is left out on purpose). */
const CAL = 'https://cal.com/abhishek-kashid-nqthrz/15min' // the same booking link the main portfolio's Ask dock uses
const LINES = ['I’m Abhishek, a UX/UI designer and design engineer.', 'I worked at KPMG, and now design and build products as a freelancer and contractor.', 'Tell me what you’re building.'].map(l => l.split(' '))
const N = LINES.flat().length
const STEP = 260, LINE = 900, WAIT = 2000 // measured on the reference: ms per word, ms before the first word of a new line, ms for his drop-in before reading starts
const FIRST = new Set(LINES.reduce<number[]>((a, l) => [...a, a[a.length - 1] + l.length], [0]))

export function AboutStudio({ photo }: { photo: string }) {
  const wrap = useRef<HTMLDivElement>(null), ball = useRef<HTMLCanvasElement>(null)
  useEffect(() => chromeBall(ball.current!, wrap.current!.closest('section')!), [])
  const [s, setS] = useState(-1) // -1 waiting on the first word, 0..N-1 the word he is on, N finished
  const [pos, setPos] = useState({ x: 0, y: 0 })
  const [seen, setSeen] = useState(false) // the section has come into view: he drops in
  useEffect(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { setS(N); setSeen(true); return }
    let t = 0
    const next = (v: number) => { setS(v); if (v < N) t = window.setTimeout(() => next(v + 1), v + 1 < N && FIRST.has(v + 1) ? LINE : STEP) }
    // starts when the section's top passes 70% of the screen, as on the reference
    const io = new IntersectionObserver(([e]) => { if (!e.isIntersecting) return; io.disconnect(); setSeen(true); t = window.setTimeout(() => next(0), WAIT) }, { rootMargin: '0px 0px -30% 0px' })
    io.observe(wrap.current!.closest('section')!)
    return () => { io.disconnect(); clearTimeout(t) }
  }, [])
  useLayoutEffect(() => {
    const place = () => {
      const w = wrap.current!, words = w.querySelectorAll<HTMLElement>('.ab-w'), b = w.getBoundingClientRect(), r = words[Math.min(Math.max(s, 0), N - 1)].getBoundingClientRect()
      setPos(s >= N ? { x: Math.min(r.right - b.left + 40, b.width + 20), y: words[0].getBoundingClientRect().top - b.top + 3 } : { x: r.left - b.left + r.width / 2, y: r.top - b.top + 3 })
    }
    place(); addEventListener('resize', place); return () => removeEventListener('resize', place)
  }, [s])
  const done = s >= N
  let n = 0
  return <section className="sv ab" id="about" aria-label="About me" data-done={done} data-in={seen}>
    <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><ChipIcon k="about" /></span></span><span className="hs-chip-text">About me</span></p>
    <div className="ab-wrap" ref={wrap}>
      <span className={`ab-hop${s > 0 && s < N && FIRST.has(s) ? ' is-line' : ''}`} style={{ translate: `${pos.x}px ${pos.y}px` }} aria-hidden="true"><span className={s < 0 ? '' : s % 2 ? 'is-a' : 'is-b'}><canvas className="ab-ball-gl" ref={ball} /><i className="ab-ball" /></span></span>
      <p className="ab-say">{LINES.map((l, k) => { const first = n, cur = done ? -1 : Math.max(s, 0); return <span key={k} data-at={done || cur >= first + l.length ? 'past' : cur >= first ? 'now' : 'next'}>{l.map(w => <span className="ab-w" key={n} data-on={n++ <= s}>{w} </span>)}</span> })}</p>
    </div>
    <a className="ab-card" href={CAL} target="_blank" rel="noreferrer">
      <img src={photo} alt="" loading="lazy" />
      <span><b>Book a 15-minute call</b><small>Pick a time on cal.com <svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 9l6-6M4 3h5v5" /></svg></small></span>
    </a>
  </section>
}
