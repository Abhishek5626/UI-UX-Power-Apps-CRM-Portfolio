import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { Sparkle } from './HeroStudio.tsx'
import './about-studio.css'

/* About me, played the way adamperlis.com plays its statement (measured there): a tiny Glint sits on the first word, then hops
   word to word at about four words a second and each word lights as he lands; a finished line dims to half, the next line appears;
   after the last word he hops off to the upper right, the link card rises in, and the big Glint says his line.
   It plays once when the section is in view (the reference also pins the page while it plays; that is left out on purpose).
   Both Glints are passed in, so the mascot code stays untouched. */
const CAL = 'https://cal.com/abhishek-kashid-nqthrz/15min' // the same booking link the main portfolio's Ask dock uses
const LINES = ['I’m Abhishek, a UX/UI designer and design engineer.', 'I worked at KPMG, and now design and build products as a freelancer and contractor.', 'Tell me what you’re building.'].map(l => l.split(' '))
const N = LINES.flat().length
const SAY = 'His words. Short, because he’d rather show you. The call is fifteen minutes and I’ll be here when you get back.'.split(' ')
const STEP = 240 // ms per hop

export function AboutStudio({ glint, mini, photo }: { glint: ReactNode; mini: ReactNode; photo: string }) {
  const wrap = useRef<HTMLDivElement>(null)
  const [s, setS] = useState(-1) // -1 waiting on the first word, 0..N-1 the word he is on, N finished
  const [pos, setPos] = useState({ x: 0, y: 0 })
  useEffect(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { setS(N); return }
    let t = 0
    const io = new IntersectionObserver(([e]) => { if (!e.isIntersecting) return; io.disconnect(); t = window.setInterval(() => setS(v => { if (v >= N - 1) clearInterval(t); return v + 1 }), STEP) }, { threshold: .9 })
    io.observe(wrap.current!.querySelector('.ab-say')!)
    return () => { io.disconnect(); clearInterval(t) }
  }, [])
  useLayoutEffect(() => {
    const place = () => {
      const w = wrap.current!, words = w.querySelectorAll<HTMLElement>('.ab-w'), b = w.getBoundingClientRect(), r = words[Math.min(Math.max(s, 0), N - 1)].getBoundingClientRect()
      setPos(s >= N ? { x: Math.min(r.right - b.left + 26, b.width - 12), y: r.top - b.top - 44 } : { x: r.left - b.left + r.width / 2, y: r.top - b.top + 3 })
    }
    place(); addEventListener('resize', place); return () => removeEventListener('resize', place)
  }, [s])
  const done = s >= N
  let n = 0
  return <section className="sv ab" id="about" aria-label="About me" data-done={done}>
    <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">About me</span></p>
    <div className="ab-wrap" ref={wrap}>
      <span className="ab-hop" style={{ translate: `${pos.x}px ${pos.y}px` }} aria-hidden="true"><span className={s < 0 ? '' : s % 2 ? 'is-a' : 'is-b'}>{mini}</span></span>
      <p className="ab-say">{LINES.map((l, k) => { const first = n, cur = done ? -1 : Math.max(s, 0); return <span key={k} data-at={done || cur >= first + l.length ? 'past' : cur >= first ? 'now' : 'next'}>{l.map(w => <span className="ab-w" key={n} data-on={n++ <= s}>{w} </span>)}</span> })}</p>
    </div>
    <a className="ab-card" href={CAL} target="_blank" rel="noreferrer">
      <img src={photo} alt="" loading="lazy" />
      <span><b>Book a 15-minute call</b><small>Pick a time on cal.com <svg viewBox="0 0 12 12" aria-hidden="true"><path d="M3 9l6-6M4 3h5v5" /></svg></small></span>
    </a>
    <div className="ab-glint">{glint}<p aria-label={SAY.join(' ')}>{SAY.map((w, k) => <span key={k} aria-hidden="true" style={{ transitionDelay: `${done ? 500 + k * 45 : 0}ms` }}>{w} </span>)}</p></div>
  </section>
}
