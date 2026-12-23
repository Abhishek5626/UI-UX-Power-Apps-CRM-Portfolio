import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'

/* Footer, variation 3: the flow of simile.com's footer, step for step, with our own town and Glint.
   At rest: a dark bar (copyright, logo, links) with a thin slot of the game showing under it and a button to open it.
   Opening: the page slides up, the logo rises to the top and a TV-style screen grows out of the slot.
   The game: a top-down pixel town. The player is the user himself (a pixel Abhishek); tap anywhere and he finds a path there (roads only at crosswalks), the camera follows,
   Glints in different hoods wander as the townsfolk, and signs, flags and buildings tell the story. Escape or Close puts everything back.
   All art is drawn here in code; nothing is taken from their game. */

import { createGame, loadArt, LINKEDIN, type Spot } from './arcadeGame'

export function FooterArcade() {
  const [phase, setPhase] = useState<'idle' | 'launching' | 'active' | 'returning'>('idle')
  const [from, setFrom] = useState(true)       // true = the screen sits in its slot, the layer hugs the footer
  const [say, setSay] = useState<Spot | null>(null), [muted, setMuted] = useState(true), [moved, setMoved] = useState(false)
  const foot = useRef<HTMLDivElement>(null), slot = useRef<HTMLDivElement>(null), logo = useRef<HTMLSpanElement>(null), layer = useRef<HTMLDivElement>(null), cv = useRef<HTMLCanvasElement>(null), labels = useRef<HTMLDivElement>(null)
  const game = useRef<ReturnType<typeof createGame> | null>(null)
  const mutedRef = useRef(true); mutedRef.current = muted
  const timer = useRef(0)

  useEffect(() => { // the game itself lives in arcadeGame.ts; it runs only while the screen is open
    let gm: ReturnType<typeof createGame> | null = null, dead = false
    loadArt().then(() => {
      if (dead || !cv.current || !labels.current) return
      gm = createGame(cv.current, labels.current, { say: setSay, moved: () => setMoved(true), muted: () => mutedRef.current })
      game.current = gm
      if (slot.current) slot.current.style.backgroundImage = `url(${gm.still()})` // the strip of the game that shows in the footer
    })
    return () => { dead = true; gm?.destroy(); game.current = null }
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
