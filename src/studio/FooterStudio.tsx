import { useEffect, useRef, useState, type ReactElement } from 'react'
import { FooterArcade } from './FooterArcade'
import './footer-studio.css'

/* Footer, variation 1 (layout after luckyairballoon.com's footer: big stacked links, then a strip of little characters walking about, then small print).
   The characters are flat 2D Glints, one per personality (his outfits). Each wanders to a spot, rests, and sets off again; nearer ones are bigger and in front.
   Tap one and he hops. Their walking code could not be read (sandboxed), so the behaviour here is my own. */
const FACE = '#f4dcf8', INK = '#1d1733'
const CAST: { id: string; hood: string; hat: ReactElement }[] = [
  { id: 'hoodie', hood: '#8fc4f7', hat: <path d="M24 3q8-6 16 0" fill="none" stroke="#6fa9e6" strokeWidth="3" strokeLinecap="round" /> },
  { id: 'dapper', hood: '#3a3352', hat: <><rect x="20" y="-18" width="24" height="20" rx="3" fill={INK} /><rect x="13" y="0" width="38" height="5" rx="2.5" fill={INK} /><rect x="20" y="-4" width="24" height="4" fill="#7c5cff" /></> },
  { id: 'artist', hood: '#f29a7e', hat: <><ellipse cx="30" cy="2" rx="20" ry="8" fill="#e2574c" /><rect x="29" y="-9" width="3" height="6" rx="1.5" fill="#e2574c" /></> },
  { id: 'cool', hood: '#58c98f', hat: <><rect x="17" y="24" width="13" height="9" rx="4" fill={INK} /><rect x="34" y="24" width="13" height="9" rx="4" fill={INK} /><rect x="29" y="26" width="6" height="2.5" fill={INK} /></> },
  { id: 'build', hood: '#f7b23b', hat: <><path d="M14 6a18 16 0 0 1 36 0z" fill="#ffd23f" /><rect x="10" y="4" width="44" height="5" rx="2.5" fill="#f0b90f" /><rect x="29.5" y="-10" width="5" height="14" rx="2" fill="#f0b90f" /></> },
  { id: 'royal', hood: '#a98bff', hat: <path d="M17 6l-3-18 10 9 8-13 8 13 10-9-3 18z" fill="#ffc93c" stroke="#f0a90f" strokeWidth="1.5" strokeLinejoin="round" /> },
  { id: 'wizard', hood: '#6d6ae8', hat: <><path d="M32-26l15 32h-30z" fill="#4b47c9" /><ellipse cx="32" cy="6" rx="24" ry="5" fill="#4b47c9" /><circle cx="34" cy="-8" r="2.2" fill="#ffd257" /></> },
  { id: 'party', hood: '#f58ac0', hat: <><path d="M32-22l11 26h-22z" fill="#ffd257" /><path d="M27-10l10 5M24-2l16 6" stroke="#f0568f" strokeWidth="2.5" strokeLinecap="round" /><circle cx="32" cy="-23" r="3.5" fill="#f0568f" /></> },
]

function Glint2D({ hat }: { hat: ReactElement }) {
  return (
            <svg viewBox="0 -28 64 106" overflow="visible">
              <g className="ft-leg ft-leg-a"><rect x="20" y="52" width="8" height="19" rx="4" fill="currentColor" /><ellipse cx="25.5" cy="72" rx="7" ry="4" fill="currentColor" /></g>
              <g className="ft-leg ft-leg-b"><rect x="36" y="52" width="8" height="19" rx="4" fill="currentColor" /><ellipse cx="41.5" cy="72" rx="7" ry="4" fill="currentColor" /></g>
              <g className="ft-body">
                <circle cx="32" cy="30" r="29" fill="currentColor" />
                <circle cx="33" cy="32" r="21.5" fill={FACE} />
                <g className="ft-eyes"><ellipse cx="28" cy="31" rx="3.6" ry="5.2" fill={INK} /><ellipse cx="42" cy="31" rx="3.6" ry="5.2" fill={INK} /></g>
                <path d="M30 41q5 4 10 0" fill="none" stroke={INK} strokeWidth="2" strokeLinecap="round" />
                <circle cx="21" cy="39" r="3.2" fill="#f7a8c8" opacity=".8" /><circle cx="47" cy="39" r="3.2" fill="#f7a8c8" opacity=".8" />
                {hat}
              </g>
            </svg>
  )
}

/* Footer, variation 2: a small walk-about game in plain view (after simile.com's footer game: a top-down town where you tap a sign and the
   character walks to it; theirs is a Unity build opened from a button). Here it is DOM only. Tap a stop on the map, or its name in the list
   below, and Glint walks there and tells that part of the story: five countries visited, more to explore, and where to reach me for work. */
const F = { viewBox: '0 0 30 20' }
const STOPS: { id: string; label: string; say: string; icon: ReactElement; href?: string; cta?: string; x: number; y: number; px: number; py: number }[] = [
  { id: 'thailand', label: 'Thailand', say: 'Thailand. One of the five countries I have visited so far.', x: 9, y: 22, px: 18, py: 10, icon: <svg {...F}><rect width="30" height="20" fill="#A51931" /><rect y="3.3" width="30" height="13.4" fill="#fff" /><rect y="6.7" width="30" height="6.6" fill="#2D2A4A" /></svg> },
  { id: 'vietnam', label: 'Vietnam', say: 'Vietnam. Two of five.', x: 21, y: 58, px: 50, py: 17, icon: <svg {...F}><rect width="30" height="20" fill="#DA251D" /><path fill="#FFFF00" transform="translate(0 -5)" d="M15 6.8 16.96 12.45 22.86 12.58 18.14 16.16 19.86 21.78 15 18.4 10.14 21.78 11.86 16.16 7.14 12.58 13.04 12.45Z" /></svg> },
  { id: 'azerbaijan', label: 'Azerbaijan', say: 'Azerbaijan. Three of five.', x: 33, y: 22, px: 82, py: 10, icon: <svg {...F}><rect width="30" height="6.7" fill="#00B5E2" /><rect y="6.7" width="30" height="6.6" fill="#EF3340" /><rect y="13.3" width="30" height="6.7" fill="#509E2F" /><circle cx="13" cy="10" r="2.6" fill="#fff" /><circle cx="14" cy="10" r="2.1" fill="#EF3340" /><circle cx="17.4" cy="10" r="1.1" fill="#fff" /></svg> },
  { id: 'india', label: 'India', say: 'India. Four of five.', x: 45, y: 58, px: 20, py: 37, icon: <svg {...F}><rect width="30" height="6.7" fill="#FF9933" /><rect y="6.7" width="30" height="6.6" fill="#fff" /><rect y="13.3" width="30" height="6.7" fill="#138808" /><circle cx="15" cy="10" r="2.4" fill="none" stroke="#000080" strokeWidth=".8" /></svg> },
  { id: 'russia', label: 'Russia', say: 'Russia. Five of five, for now.', x: 57, y: 22, px: 52, py: 44, icon: <svg {...F}><rect width="30" height="6.7" fill="#fff" /><rect y="6.7" width="30" height="6.6" fill="#0039A6" /><rect y="13.3" width="30" height="6.7" fill="#D52B1E" /></svg> },
  { id: 'next', label: 'Next?', say: 'I love exploring. Plenty of the map is still blank.', x: 68, y: 58, px: 84, py: 37, icon: <svg {...F}><rect width="30" height="20" rx="2" fill="#ece7ff" /><path d="M12 7.5a3 3 0 1 1 4.4 2.6c-.9.5-1.4 1-1.4 2M15 15v.4" fill="none" stroke="#5b3fd6" strokeWidth="1.8" strokeLinecap="round" /></svg> },
  { id: 'linkedin', label: 'LinkedIn', say: 'I am open to new work. Find me on LinkedIn.', href: 'https://www.linkedin.com/in/abhishekkkashidd/', cta: 'Open LinkedIn', x: 81, y: 20, px: 20, py: 70, icon: <svg viewBox="0 0 24 24"><rect width="24" height="24" rx="6" fill="#0a66c2" /><path d="M7 10v7M7 7v.2M11 17v-7M11 13c0-4 6-4 6 0v4" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" /></svg> },
  { id: 'resume', label: 'Resume', say: 'My resume, as a PDF.', href: '/resume.pdf', cta: 'Open resume', x: 92, y: 52, px: 52, py: 77, icon: <svg viewBox="0 0 24 24" fill="none" stroke="#5b3fd6" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M7 3h7l4 4v14H7z" /><path d="M14 3v4h4M10 12h5M10 16h5" /></svg> },
  { id: 'contact', label: 'Contact', say: 'Have a project? The ways to reach me are just above.', cta: 'Go to Contact', x: 79, y: 78, px: 82, py: 70, icon: <svg viewBox="0 0 24 24" fill="none" stroke="#5b3fd6" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M4 5h16v11H10l-4 4v-4H4z" /><path d="M8.5 10.5h7" /></svg> },
]

function FooterGame() {
  const map = useRef<HTMLDivElement>(null), timer = useRef(0)
  const [pos, setPos] = useState({ x: 0, y: 0, ms: 0, dir: 1, ready: false })
  const [goal, setGoal] = useState(-1), [at, setAt] = useState(-1)
  const spot = (i: number) => { // beside the stop's tile (on the side with more room), feet level with the tile's base; px inside the map
    const m = map.current, el = m?.querySelector<HTMLElement>(`[data-stop="${i}"]`), g = m?.querySelector<HTMLElement>('.fg-glint'); if (!m || !el) return { x: 0, y: 0 }
    const gw = g?.offsetWidth || 56, side = el.offsetLeft > m.clientWidth - 90 ? -1 : el.offsetLeft < 90 ? 1 : el.offsetLeft < pos.x ? 1 : -1
    return { x: el.offsetLeft + side * (22 + gw / 2 + 6), y: el.offsetTop + 50 - gw * 106 / 64 }
  }
  useEffect(() => { // he starts in the middle; after a resize he snaps back to the stop he is at
    const m = map.current; if (!m) return
    const lay = () => setPos(p => at >= 0 ? { ...p, ...spot(at), ms: 0, ready: true } : goal >= 0 ? p : { x: m.clientWidth / 2, y: m.clientHeight * .52, ms: 0, dir: 1, ready: true })
    lay(); const ro = new ResizeObserver(lay); ro.observe(m); return () => ro.disconnect()
  }, [at, goal])
  useEffect(() => () => clearTimeout(timer.current), [])
  const go = (i: number) => {
    const to = spot(i), d = Math.hypot(to.x - pos.x, to.y - pos.y)
    const ms = matchMedia('(prefers-reduced-motion: reduce)').matches || d < 4 ? 0 : Math.max(300, d / 190 * 1000)
    clearTimeout(timer.current); setAt(-1); setGoal(i); setPos({ ...to, ms, dir: to.x >= pos.x ? 1 : -1, ready: true })
    timer.current = window.setTimeout(() => {
      setGoal(-1); setAt(i)
      const s = STOPS[i] // the page opens by itself only while the browser still counts the tap; the bubble's link is always there
      if (s.href && (navigator as Navigator & { userActivation?: { isActive: boolean } }).userActivation?.isActive) window.open(s.href, '_blank', 'noopener')
    }, ms)
  }
  const s = at >= 0 ? STOPS[at] : null
  return (
    <div className="fg">
      <div className="fg-head"><h2>Walk Glint around</h2><p>Tap a place and he will take you there.</p></div>
      <div className="fg-map" ref={map} onClick={e => { if (!(e.target as Element).closest('.fg-stop, a, .fg-say button')) setAt(-1) }}>{/* a tap on the map or the bubble puts the bubble away, so it never blocks a stop */}
        <span className="fg-zone fg-zone-a">Places I have been</span><span className="fg-zone fg-zone-b">Work with me</span>
        {STOPS.map((st, i) => (
          <button key={st.id} type="button" className="fg-stop" data-stop={i} data-kind={i < 6 ? 'flag' : 'place'} aria-current={at === i} style={{ '--x': st.x, '--y': st.y, '--px': st.px, '--py': st.py } as React.CSSProperties} onClick={() => go(i)}>
            <span className="fg-ico">{st.icon}</span><span className="fg-lab">{st.label}</span>
          </button>
        ))}
        <span className={`fg-glint ft-g${goal >= 0 ? ' is-walk' : ''}`} hidden={!pos.ready} style={{ color: '#8fc4f7', transform: `translate3d(${pos.x}px, ${pos.y}px, 0)`, transitionDuration: `${pos.ms}ms`, '--dir': pos.dir } as React.CSSProperties}>
          <Glint2D hat={CAST[0].hat} />
        </span>
        <div className="fg-say" role="status" data-on={!!s} data-up={pos.y > (map.current?.clientHeight || 0) * .45} style={{ '--gx': `${pos.x}px`, '--gy': `${pos.y}px` } as React.CSSProperties}>
          {s && <><p>{s.say}</p>{s.href ? <a href={s.href} target="_blank" rel="noreferrer">{s.cta}</a> : s.cta ? <button type="button" onClick={() => document.querySelector('.sv.ct')?.scrollIntoView({ behavior: 'smooth' })}>{s.cta}</button> : null}</>}
        </div>
      </div>
      <p className="ft-copy">© 2026 Abhishek Kashid</p>
    </div>
  )
}

export function FooterStudio() {
  const [v, setV] = useState(() => { try { return +(localStorage.getItem('studio-footer') || 3) || 3 } catch { return 3 } })
  const pick = (n: number) => { setV(n); try { localStorage.setItem('studio-footer', String(n)) } catch { /* not kept */ } }
  return (
    <footer className="ft" data-v={v}>
      {/* review control while the footer is being chosen: remove with the losing variation */}
      <div className="ft-pick" role="group" aria-label="Footer variation">{[1, 2, 3].map(n => <button key={n} type="button" aria-pressed={v === n} onClick={() => pick(n)}>Footer {n}</button>)}</div>
      {v === 1 ? <FooterWalkers /> : v === 2 ? <FooterGame /> : <FooterArcade />}
    </footer>
  )
}

function FooterWalkers() {
  const strip = useRef<HTMLDivElement>(null)
  useEffect(() => {
    const box = strip.current; if (!box) return
    const els = [...box.querySelectorAll<HTMLElement>('.ft-g')]
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    // each: x in px, depth 0 (back) to 1 (front), where he is heading, how long he still rests
    const gs = els.map((el, i) => ({ el, x: 0, to: 0, d: ((i * 5) % els.length) / (els.length - 1), rest: 400 + i * 350, sp: 26 + ((i * 7) % 5) * 5, blink: 1500 + i * 700 }))
    let W = 0, raf = 0, last = 0, on = false
    const size = (d: number) => (W < 600 ? 54 : 72) * (.78 + .34 * d)
    const place = (g: (typeof gs)[number], dir?: number) => {
      const s = size(g.d)
      g.el.style.width = `${s}px`; g.el.style.zIndex = String(Math.round(g.d * 10)); g.el.style.bottom = `${(1 - g.d) * 34}%`
      g.el.style.transform = `translate3d(${g.x}px,0,0)`; if (dir) g.el.style.setProperty('--dir', String(dir))
    }
    const lay = () => { const w = box.clientWidth; if (!w || w === W) return; const first = !W; W = w; gs.forEach((g, i) => { g.x = first ? (i + .5) / gs.length * (W - size(g.d)) : Math.min(g.x, W - size(g.d)); g.to = g.x; place(g) }) }
    const tick = (now: number) => {
      raf = 0; const dt = Math.min(now - last, 50); last = now
      for (const g of gs) {
        g.blink -= dt; if (g.blink < 0) { g.el.classList.toggle('is-blink'); g.blink = g.el.classList.contains('is-blink') ? 130 : 2200 + Math.random() * 3800 }
        if (g.rest > 0) { g.rest -= dt; if (g.rest <= 0) { g.to = Math.random() * (W - size(g.d)); g.el.classList.add('is-walk'); place(g, g.to > g.x ? 1 : -1) } continue }
        const step = g.sp * (.8 + .4 * g.d) * dt / 1000, left = g.to - g.x
        if (Math.abs(left) <= step) { g.x = g.to; g.rest = 900 + Math.random() * 3200; g.el.classList.remove('is-walk') } else g.x += Math.sign(left) * step
        place(g)
      }
      if (on) raf = requestAnimationFrame(tick)
    }
    lay()
    const ro = new ResizeObserver(lay); ro.observe(box)
    const io = new IntersectionObserver(([e]) => { on = e.isIntersecting && !still; if (on && !raf) { last = performance.now(); raf = requestAnimationFrame(tick) } })
    io.observe(box)
    const hop = (e: Event) => { const el = (e.target as Element).closest<HTMLElement>('.ft-g'); if (!el) return; el.classList.remove('is-hop'); void el.offsetWidth; el.classList.add('is-hop') }
    box.addEventListener('click', hop)
    return () => { ro.disconnect(); io.disconnect(); cancelAnimationFrame(raf); box.removeEventListener('click', hop) }
  }, [])
  return (
    <>
      <nav className="ft-links" aria-label="Footer">
        <a href="#/studio">Services</a><a href="#/studio">Pricing</a><a href="#/">Work</a><a href="/resume.pdf">Resume</a><a href="https://www.linkedin.com/in/abhishekkkashidd/" target="_blank" rel="noreferrer">LinkedIn</a>
      </nav>
      <div className="ft-strip" ref={strip} aria-hidden="true">
        {CAST.map(c => (
          <span className="ft-g" key={c.id} style={{ color: c.hood }}>
            <Glint2D hat={c.hat} />
          </span>
        ))}
      </div>
      <div className="ft-small">
        <p className="ft-copy">© 2026 Abhishek Kashid</p>
        <p>A one-person design studio. Product design, websites and front-end code, designed and built by the same person.</p>
      </div>
    </>
  )
}
