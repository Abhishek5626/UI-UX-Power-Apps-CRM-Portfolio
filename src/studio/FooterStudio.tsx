import { useEffect, useRef, type ReactElement } from 'react'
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

export function FooterStudio() {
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
    <footer className="ft" data-v="1">
      <nav className="ft-links" aria-label="Footer">
        <a href="#/studio">Services</a><a href="#/studio">Pricing</a><a href="#/">Work</a><a href="/resume.pdf">Resume</a><a href="https://www.linkedin.com/in/abhishekkkashidd/" target="_blank" rel="noreferrer">LinkedIn</a>
      </nav>
      <div className="ft-strip" ref={strip} aria-hidden="true">
        {CAST.map(c => (
          <span className="ft-g" key={c.id} style={{ color: c.hood }}>
            <svg viewBox="0 -28 64 106" overflow="visible">
              <g className="ft-leg ft-leg-a"><rect x="20" y="52" width="8" height="19" rx="4" fill="currentColor" /><ellipse cx="25.5" cy="72" rx="7" ry="4" fill="currentColor" /></g>
              <g className="ft-leg ft-leg-b"><rect x="36" y="52" width="8" height="19" rx="4" fill="currentColor" /><ellipse cx="41.5" cy="72" rx="7" ry="4" fill="currentColor" /></g>
              <g className="ft-body">
                <circle cx="32" cy="30" r="29" fill="currentColor" />
                <circle cx="33" cy="32" r="21.5" fill={FACE} />
                <g className="ft-eyes"><ellipse cx="28" cy="31" rx="3.6" ry="5.2" fill={INK} /><ellipse cx="42" cy="31" rx="3.6" ry="5.2" fill={INK} /></g>
                <path d="M30 41q5 4 10 0" fill="none" stroke={INK} strokeWidth="2" strokeLinecap="round" />
                <circle cx="21" cy="39" r="3.2" fill="#f7a8c8" opacity=".8" /><circle cx="47" cy="39" r="3.2" fill="#f7a8c8" opacity=".8" />
                {c.hat}
              </g>
            </svg>
          </span>
        ))}
      </div>
      <div className="ft-small">
        <p className="ft-copy">© 2026 Abhishek Kashid</p>
        <p>A one-person design studio. Product design, websites and front-end code, designed and built by the same person.</p>
      </div>
    </footer>
  )
}
