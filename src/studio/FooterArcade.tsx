import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'

/* Footer, variation 3: the flow of simile.com's footer, step for step, with our own town and Glint.
   At rest: a dark bar (copyright, logo, links) with a thin slot of the game showing under it and a button to open it.
   Opening: the page slides up, the logo rises to the top and a TV-style screen grows out of the slot.
   The game: a top-down pixel town. The player is the user himself (a pixel Abhishek); tap anywhere and he finds a path there (roads only at crosswalks), the camera follows,
   Glints in different hoods wander as the townsfolk, and signs, flags and buildings tell the story. Escape or Close puts everything back.
   The screen sits in a pocket console drawn in CSS (own design): D-pad walks, A talks / feeds the dog / opens a stop's link, B whistles for the dog.
   Arrow keys or WASD walk, Z / Space / Enter = A, X = B. Art: code-drawn plus a CC0 pack (public/studio/arcade/CREDITS.txt); nothing is taken from their game. */

import { createGame, loadArt, LINKEDIN, INSTAGRAM, type Spot } from './arcadeGame'
import type { createHandheld } from './handheld3d'

export function FooterArcade() {
  const [phase, setPhase] = useState<'idle' | 'launching' | 'active' | 'returning'>('idle')
  const [from, setFrom] = useState(true)       // true = the screen sits in its slot, the layer hugs the footer
  const [say, setSay] = useState<Spot | null>(null), [muted, setMuted] = useState(true), [moved, setMoved] = useState(false), [stamps, setStamps] = useState(0)
  const foot = useRef<HTMLDivElement>(null), slot = useRef<HTMLDivElement>(null), logo = useRef<HTMLSpanElement>(null), layer = useRef<HTMLDivElement>(null), cv = useRef<HTMLCanvasElement>(null), labels = useRef<HTMLDivElement>(null), sayEl = useRef<HTMLDivElement>(null)
  const game = useRef<ReturnType<typeof createGame> | null>(null)
  const mutedRef = useRef(true); mutedRef.current = muted
  const timer = useRef(0)

  useEffect(() => { // the game itself lives in arcadeGame.ts; it runs only while the screen is open
    let gm: ReturnType<typeof createGame> | null = null, dead = false
    loadArt().then(() => {
      if (dead || !cv.current || !labels.current) return
      gm = createGame(cv.current, labels.current, { say: setSay, moved: () => setMoved(true), muted: () => mutedRef.current, stamps: setStamps })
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
    document.documentElement.style.overflow = 'hidden'; setFrom(true); setPhase('launching'); console3d()
    requestAnimationFrame(() => requestAnimationFrame(() => { setFrom(false); if (p && !still) { p.style.transition = 'transform 1.1s cubic-bezier(.455,.03,.515,.955)'; p.style.transform = `translateY(${-top}px)` } }))
    timer.current = window.setTimeout(() => { setPhase('active'); game.current?.run(true); cv.current?.focus() }, still ? 0 : 1250)
  }
  const close = () => {
    if (phase !== 'active' && phase !== 'launching') return
    clearTimeout(timer.current); game.current?.run(false); setSay(null); setPhase('returning'); setFrom(true); turn(0, 0)
    const p = page(); if (p) p.style.transform = ''
    timer.current = window.setTimeout(() => { setPhase('idle'); document.documentElement.style.overflow = ''; if (p) p.style.transition = '' }, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1150)
  }
  useEffect(() => {
    if (phase === 'idle') return
    const DIRS: Record<string, number[]> = { arrowup: [0, -1], w: [0, -1], arrowdown: [0, 1], s: [0, 1], arrowleft: [-1, 0], a: [-1, 0], arrowright: [1, 0], d: [1, 0] }
    const k = (e: KeyboardEvent) => {
      if (e.key === 'Escape') return close()
      if (phase !== 'active' || e.metaKey || e.ctrlKey || e.altKey) return
      const key = e.key.toLowerCase(), d = DIRS[key]
      if (d) { e.preventDefault(); return game.current?.hold(d[0], d[1]) }
      if ((key === ' ' || key === 'enter') && (e.target as HTMLElement).closest?.('button, a')) return // a focused button handles its own press
      if (key === ' ' || key === 'enter' || key === 'z') { e.preventDefault(); pressA() } else if (key === 'x') pressB()
    }
    const u = (e: KeyboardEvent) => { if (DIRS[e.key.toLowerCase()]) game.current?.hold(0, 0) }
    addEventListener('keydown', k); addEventListener('keyup', u); return () => { removeEventListener('keydown', k); removeEventListener('keyup', u) }
  })
  // A: press the open message's button if it has one, else talk / feed / read the nearest thing. B: put the message away, else whistle for the dog.
  const pressA = () => { const b = say && sayEl.current?.querySelector<HTMLElement>('a, button'); if (b) b.click(); else game.current?.act() }
  const pressB = () => { if (say) setSay(null); else game.current?.whistle() }
  // The console is a real 3D model (handheld3d.ts) drawn on a WebGL canvas behind the game's screen. Dragging its shell turns it (any angle,
  // back included); the screen is rotated by CSS with the same angles so it stays on the lens. Double-click the shell to face it forward.
  const gl = useRef<HTMLCanvasElement>(null), hh = useRef<ReturnType<typeof createHandheld> | null>(null), rot = useRef({ x: 0, y: 0 })
  const turn = (x: number, y: number) => { const r = rot.current, st = layer.current?.style; r.x = Math.max(-85, Math.min(85, x)); r.y = y; st?.setProperty('--rx', `${r.x.toFixed(2)}deg`); st?.setProperty('--ry', `${r.y.toFixed(2)}deg`); hh.current?.rot(r.x, r.y) }
  const place = () => { // one size rule for both the model and the screen: body width, and how far down it sits (its bottom may run off the window)
    const w = innerWidth, h = innerHeight, cw = Math.min(640, w * .94, (h - 96) / 1.45), top = Math.max(76, Math.min(h - cw * 1.644 + 30, h - cw * 1.45))
    layer.current?.style.setProperty('--cw', `${cw}px`); layer.current?.style.setProperty('--top', `${top}px`); hh.current?.layout(w, h, cw, top)
  }
  const act = useRef({ a: () => {}, b: () => {}, sound: () => {}, exit: () => {} }) // the model's buttons call whatever these are on the latest render
  const console3d = () => {
    place(); if (hh.current || !gl.current) return
    import('./handheld3d').then(m => {
      if (hh.current || !gl.current) return
      hh.current = m.createHandheld(gl.current, { dir: (dx, dy) => game.current?.hold(dx, dy), a: () => act.current.a(), b: () => act.current.b(), sound: () => act.current.sound(), exit: () => act.current.exit(), drag: (dx, dy) => turn(rot.current.x - dy * .4, rot.current.y + dx * .4), reset: () => turn(0, 0) })
      place(); turn(rot.current.x, rot.current.y)
    })
  }
  useEffect(() => { addEventListener('resize', place); return () => { removeEventListener('resize', place); hh.current?.destroy(); hh.current = null } }, [])
  act.current = { a: pressA, b: pressB, sound: () => setMuted(m => !m), exit: close }
  const dpad = (dx: number, dy: number, name: string, label: string) => (
    <button type="button" className={`fa-d fa-d-${name}`} aria-label={label} tabIndex={-1} onContextMenu={e => e.preventDefault()}
      onPointerDown={e => { e.currentTarget.setPointerCapture(e.pointerId); game.current?.hold(dx, dy) }} onPointerUp={() => game.current?.hold(0, 0)} onPointerCancel={() => game.current?.hold(0, 0)} />
  )
  useEffect(() => () => { clearTimeout(timer.current); document.documentElement.style.overflow = ''; const p = page(); if (p) { p.style.transform = ''; p.style.transition = '' } }, [])

  const Mark = <><svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="29" fill="#8fc4f7" /><circle cx="33" cy="34" r="21.5" fill="#f4dcf8" /><ellipse cx="28" cy="33" rx="3.6" ry="5.2" fill="#1d1733" /><ellipse cx="42" cy="33" rx="3.6" ry="5.2" fill="#1d1733" /><path d="M30 43q5 4 10 0" fill="none" stroke="#1d1733" strokeWidth="2" strokeLinecap="round" /></svg>Abhishek Kashid</>
  return (
    <div className="fa" ref={foot} data-phase={phase}>
      <div className="fa-left">
        <span className="fa-logo" ref={logo}>{Mark}</span>
        <div className="fa-lines">
          <p>Measured, routed and shipped</p>
          <p>by Abhishek Kashid at</p>
          <p><span className="fa-pill">Mumbai</span> with <span className="fa-pill">Claude Code</span></p>
          <p>from every session</p>
          <span className="fa-dots" aria-hidden="true">{Array.from({ length: 7 }, (_, i) => <i key={i} style={{ '--i': i } as Record<string, number>} />)}</span>
          <p>to every token</p>
        </div>
      </div>
      <div className="fa-center">
        <div className="fa-slot" ref={slot} aria-hidden="true" />
        <button type="button" className="fa-open" onClick={open}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor" /></svg>Play</button>
      </div>
      <div className="fa-right">
        <nav className="fa-soc" aria-label="Social links">
          <a href={LINKEDIN} target="_blank" rel="noreferrer" aria-label="LinkedIn"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 10v7M7.5 6.9v.1M11.5 17v-4a2.5 2.5 0 0 1 5 0v4M11.5 10v7" /></svg></a>
          <a href="https://github.com/Abhishek5626" target="_blank" rel="noreferrer" aria-label="GitHub"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.5 18.5c-3.5 1-3.5-2-5-2.3M14.5 20v-3.2a2.6 2.6 0 0 0-.7-2c2.4-.3 4.9-1.200 4.9-5.300a4.100 4.100 0 0 0-1.100-2.900 3.800 3.800 0 0 0-.1-2.900s-.9-.3-3 1.100a10.300 10.300 0 0 0-5.400 0c-2.100-1.400-3-1.100-3-1.100a3.800 3.800 0 0 0-.1 2.900 4.100 4.100 0 0 0-1.100 2.900c0 4.100 2.500 5 4.900 5.300a2.600 2.600 0 0 0-.7 2V20" /></svg></a>
          {INSTAGRAM && <a href={INSTAGRAM} target="_blank" rel="noreferrer" aria-label="Instagram"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="4" /><circle cx="12" cy="12" r="3.2" /><path d="M16.2 7.800v.1" /></svg></a>}
          <a href="/resume.pdf" aria-label="Resume"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 4.500h6l3.500 3.500v11.500h-9.500zM14 4.500v3.500h3.500M10.500 12.500h4.500M10.500 15.500h4.500" /></svg></a>
        </nav>
        <p className="fa-copy">© 2026 Abhishek’s Agency</p>
      </div>
      {createPortal(
        <div className="fa-layer" ref={layer} data-phase={phase} data-from={from} role="dialog" aria-label="Footer game: walk around a small town" aria-hidden={phase === 'idle'}>
          <span className="fa-logo fa-logo-top">{Mark}</span>
          <button type="button" className="fa-close" onClick={close} tabIndex={phase === 'active' ? 0 : -1}>Close</button>
          <canvas className="fa-gl" ref={gl} aria-hidden="true" />
          <div className="fa-cab">
            <span className="fa-depth" aria-hidden="true">{Array.from({ length: 22 }, (_, i) => <i key={i} style={{ '--i': i + 1 } as Record<string, number>} />)}</span>
            <div className="fa-screen">
              <canvas ref={cv} tabIndex={-1} aria-label="A pixel town. Tap a place or a person to walk there. Arrow keys walk, Z talks, X whistles."
                onClick={e => phase === 'active' && game.current?.tap(e.clientX, e.clientY)} />
              <div className="fa-labels" ref={labels} aria-hidden="true" />
              <span className="fa-hud">Stamps {stamps}/5</span>
              <p className="fa-hint" data-on={phase === 'active' && !moved}>D-pad or tap to walk. A to talk.</p>
              <div className="fa-say" ref={sayEl} role="status" data-on={!!say}>{say && <><p>{say.say}</p>{say.href ? <a href={say.href} target="_blank" rel="noreferrer">{say.cta}</a> : say.cta ? <button type="button" onClick={() => { close(); setTimeout(() => document.querySelector('.sv.ct')?.scrollIntoView({ behavior: 'smooth' }), 1200) }}>{say.cta}</button> : null}</>}</div>
              <span className="fa-lcd" aria-hidden="true" />
              <span className="fa-crt" aria-hidden="true" />
              <svg className="fa-defs" aria-hidden="true"><filter id="fa-8bit" colorInterpolationFilters="sRGB"><feComponentTransfer><feFuncR type="discrete" tableValues="0 .14 .29 .43 .57 .71 .86 1" /><feFuncG type="discrete" tableValues="0 .14 .29 .43 .57 .71 .86 1" /><feFuncB type="discrete" tableValues="0 .33 .67 1" /></feComponentTransfer></filter></svg>
            </div>
            <span className="fa-cap" aria-hidden="true"><i />8-bit colour · pocket town<i /></span>
            <span className="fa-pwr" aria-hidden="true">Power</span>
            <div className="fa-pad">
              <span className="fa-brand">Pocket<em>TOWN</em></span>
              <div className="fa-dpad">{dpad(0, -1, 'u', 'Walk up')}{dpad(-1, 0, 'l', 'Walk left')}<i />{dpad(1, 0, 'r', 'Walk right')}{dpad(0, 1, 'd', 'Walk down')}</div>
              <div className="fa-ab">
                <button type="button" className="fa-b" onClick={pressB} tabIndex={phase === 'active' ? 0 : -1} aria-label="B: whistle for the dog, or put a message away">B</button>
                <button type="button" className="fa-a" onClick={pressA} tabIndex={phase === 'active' ? 0 : -1} aria-label="A: talk, feed the dog, or open">A</button>
              </div>
              <div className="fa-mid">
                <button type="button" aria-pressed={!muted} onClick={() => setMuted(m => !m)} tabIndex={phase === 'active' ? 0 : -1}><span>{muted ? 'Sound off' : 'Sound on'}</span></button>
                <button type="button" onClick={close} tabIndex={phase === 'active' ? 0 : -1}><span>Exit</span></button>
              </div>
            </div>
          </div>
        </div>, document.body)}
    </div>
  )
}
