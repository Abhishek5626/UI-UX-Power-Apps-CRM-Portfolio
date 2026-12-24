import { ChipIcon } from './ChipIcon.tsx'
import { useEffect, useRef, useState } from 'react'
import { Sparkle } from './HeroStudio.tsx'
import { SERVICES, Ft } from './ServicesStudio.tsx'
import './services-flow.css'

// Services as a flow (board 1154 × 560). Pill tabs sit above the board; inside it the five services send a line
// into Glint, Glint hands it to me, and I send the result into your team's chat on the right. One service runs at a time:
// ph 0 the brief flows to Glint · 1–4 his steps tick · 5 I review · 6 the files land in the chat · 7 settled.
const J = 280, CY = (i: number) => 60 + i * 90 + 40
const IN = (i: number) => `M308 ${CY(i)}C350 ${CY(i)} 342 ${J} 384 ${J}`
const MID = `M476 ${J}H512`, OUT = `M604 ${J}H632`
const SHORT = ['Business & Product', 'UI/UX', 'AI Experience', 'Design Engineering', 'Design Ops & AI'] // tab labels
// Service icons: one line weight, with one softly filled part each.
const ICONS = [
  <><circle cx="12" cy="12" r="8.5" /><path className="f" d="M15.4 8.6l-1.9 4.9-4.9 1.9 1.9-4.9z" /></>, // compass: direction
  <><rect x="3.5" y="4.5" width="17" height="15" rx="3" /><path d="M3.5 9.5h17" /><rect className="f" x="6.5" y="12.2" width="5" height="4.6" rx="1.2" /><path d="M14.5 13h3M14.5 16h2" /></>, // screen
  <><path className="f" d="M11 4.5l1.6 4.4 4.4 1.6-4.4 1.6L11 16.5l-1.6-4.4L5 10.5l4.4-1.6z" /><path d="M18 14.5l.7 1.8 1.8.7-1.8.7-.7 1.8-.7-1.8-1.8-.7 1.8-.7z" /></>, // sparks: AI
  <><rect className="f" x="3.5" y="4.5" width="17" height="15" rx="3" /><path d="M9.5 9.5L7 12l2.5 2.5M14.5 9.5L17 12l-2.5 2.5M12.800 8.5l-1.600 7" /></>, // code
  <><path className="f" d="M12 4l8.5 4.300L12 12.600 3.5 8.300z" /><path d="M3.5 12.300L12 16.600l8.5-4.300M3.5 16.100L12 20.400l8.5-4.300" /></>, // layers: systems
]
const ME = '/landing/about-me-portrait.webp'
const Tick = ({ on }: { on: boolean }) => <svg className={`sf-tick${on ? ' is-on' : ''}`} viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="6" /><path d="M4.2 7.2l1.9 1.9 3.7-4" /></svg>
// Light on a line: a wide faint stroke, a narrower one and a bright core, all in the aurora colours (no blur filter: it made the motion stutter).
const Flow = ({ d, short = false }: { d: string; short?: boolean }) => <g className={`sf-flow${short ? ' is-short' : ''}`}><path d={d} pathLength={1} /><path d={d} pathLength={1} /><path d={d} pathLength={1} /></g>
// Particles that drift off a box while light is arriving at it. Angles and distances are fixed so they never reshuffle.
const Sparks = () => <b className="sf-sparks" aria-hidden="true">{Array.from({ length: 14 }, (_, k) => <i key={k} style={{ '--a': `${(k * 137) % 360}deg`, '--d': `${26 + (k * 7) % 22}px`, '--s': `${2 + (k % 3)}px`, '--t': `${1.8 + (k % 4) * 0.35}s`, animationDelay: `${-k * 0.31}s` } as React.CSSProperties} />)}</b>

export function ServicesFlow() {
  const skin = 'e' // Frosted, the picked card design
  const [sel, setSel] = useState(0), [ph, setPh] = useState(-1), [again, setAgain] = useState(0)
  const root = useRef<HTMLElement>(null), list = useRef<HTMLDivElement>(null), tabsEl = useRef<HTMLDivElement>(null), fit = useRef<HTMLDivElement>(null), board = useRef<HTMLDivElement>(null)
  const seen = useRef(false), auto = useRef(true), started = useRef(false)
  const s = SERVICES[sel]
  const [mob, setMob] = useState<{ w: number; h: number; a: string; b: string; c: string } | null>(null) // phone connector paths, measured from the stacked layout
  const look = (el: Element | null | undefined) => { const r = el?.getBoundingClientRect(); if (r) dispatchEvent(new CustomEvent('glint-key', { detail: { x: r.left + r.width / 2, y: r.top + r.height / 2 } })) }

  // Drawn at its design size and shrunk as one piece on narrower desktops; phones get their own stacked layout.
  useEffect(() => {
    const f = fit.current!, b = board.current!
    const size = () => {
      b.style.zoom = innerWidth < 768 ? '' : String(Math.min(1, f.clientWidth / 1154))
      if (innerWidth >= 768) return setMob(null)
      // Phone: card down to Glint, Glint across to me, me round the status pill and down into the chat window.
      const R = b.getBoundingClientRect(), bx = [...b.querySelectorAll('.sf-box')].map(e => e.getBoundingClientRect()), cr = b.querySelector('.sf-card')?.getBoundingClientRect(), wr = b.querySelector('.sf-win')?.getBoundingClientRect()
      if (bx.length < 2 || !cr || !wr) return
      const r = Math.round, y = r(bx[0].top + bx[0].height / 2 - R.top)
      const next = { w: r(R.width), h: r(R.height), a: `M${r(bx[0].left + bx[0].width / 2 - R.left)} ${r(cr.bottom - R.top)}V${r(bx[0].top - R.top)}`, b: `M${r(bx[0].right - R.left)} ${y}H${r(bx[1].left - R.left)}`, c: `M${r(bx[1].right - R.left)} ${y}h8q16 0 16 16V${r(wr.top - R.top)}` }
      setMob(p => p && p.w === next.w && p.h === next.h && p.a === next.a && p.c === next.c ? p : next)
    }
    const ro = new ResizeObserver(size); ro.observe(f); ro.observe(b); size()
    return () => ro.disconnect()
  }, [])
  // The first run waits until the section is on screen.
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => { seen.current = e.isIntersecting; if (e.isIntersecting && !started.current) { started.current = true; setAgain(a => a + 1) } }, { threshold: 0.4 })
    io.observe(root.current!); return () => io.disconnect()
  }, [])
  // One run: the phases step forward on a clock, then the next service takes its turn (until the visitor picks one).
  useEffect(() => {
    if (!started.current) return
    setPh(0); look(board.current?.querySelectorAll('.sf-card')[sel])
    const at = [1300, 1900, 2500, 3100, 3900, 4900, 6900], ids = at.map((ms, k) => setTimeout(() => { setPh(k + 1); if (k === 5) look(board.current?.querySelector('.sf-msg.is-me')) }, ms))
    ids.push(setTimeout(function next() { if (auto.current && seen.current && !document.hidden) setSel(i => (i + 1) % SERVICES.length); else if (auto.current) ids.push(setTimeout(next, 1500)) }, 9400))
    return () => ids.forEach(clearTimeout)
  }, [sel, again])
  // Phones: the cards are a swipe row. The chosen card and its pill slide to the middle; a swipe that settles on another card picks it.
  const mid = (row: HTMLElement | null, i: number) => { const c = row?.children[i] as HTMLElement | undefined; if (row && c) row.scrollTo({ left: c.offsetLeft - (row.clientWidth - c.offsetWidth) / 2, behavior: 'smooth' }) }
  useEffect(() => { mid(list.current, sel); mid(tabsEl.current, sel) }, [sel])
  const settle = useRef(0)
  const onSwipe = () => {
    clearTimeout(settle.current)
    settle.current = window.setTimeout(() => {
      const row = list.current; if (!row || innerWidth >= 768) return
      const at = row.scrollLeft + row.clientWidth / 2, near = [...row.children].map((c, i) => [Math.abs((c as HTMLElement).offsetLeft + (c as HTMLElement).offsetWidth / 2 - at), i]).sort((a, b) => a[0] - b[0])[0][1]
      if (near !== sel) pick(near)
    }, 140)
  }
  // The two middle boxes are solid slabs: they lean towards the pointer, and a press pushes them down and runs the service again.
  const tilt = (e: React.PointerEvent<HTMLDivElement>) => { const b = e.currentTarget, r = b.getBoundingClientRect(); b.style.setProperty('--ry', `${((e.clientX - r.left) / r.width - 0.5) * 22}deg`); b.style.setProperty('--rx', `${(0.5 - (e.clientY - r.top) / r.height) * 22}deg`) }
  const flat = (e: React.PointerEvent<HTMLDivElement>) => { e.currentTarget.style.removeProperty('--rx'); e.currentTarget.style.removeProperty('--ry') }
  const slab = { onPointerMove: tilt, onPointerLeave: flat, onClick: () => pick(sel), title: 'Run again' }
  const pick = (i: number) => { auto.current = false; started.current = true; if (i === sel) setAgain(a => a + 1); else setSel(i) }
  const status = ph < 0 ? 'Ready' : ph === 0 ? 'Reading your brief' : ph <= 4 ? 'Glint is working' : ph === 5 ? 'Abhishek reviews' : 'Sent to your project'
  const inOn = ph >= 0 && ph <= 4, midOn = ph === 5, outOn = ph === 6

  return (
    <section className="sv sf" ref={root} aria-labelledby="sf-h">
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><ChipIcon k="do" /></span></span><span className="hs-chip-text">What I do</span></p>
        <h2 className="sv-h2" id="sf-h">Services I Offer</h2>
        <p className="sv-body">Product design, websites and front-end code. <br />Pick a service to see how the work moves.</p>
      </div>
      {/* Small pill tabs: the obvious control. The cards on the board do the same thing. */}
      <div className="sf-tabs" ref={tabsEl} role="tablist" aria-label="Services">
        {SERVICES.map((x, i) => <button key={x.name} type="button" role="tab" id={`sf-tab-${i}`} aria-selected={sel === i} aria-controls="sf-panel" className="sf-tab" onClick={() => pick(i)}>{SHORT[i]}</button>)}
      </div>
      <div className="sf-fit" ref={fit}>
        <div className="sf-board" ref={board} data-ph={ph} data-look={skin}>
          <svg className="sf-lines" viewBox="0 0 1154 560" aria-hidden="true">
            <defs>
              <linearGradient id="sf-aur" gradientUnits="userSpaceOnUse" x1="308" y1="0" x2="632" y2="0"><stop offset="0" stopColor="#7c5cff" /><stop offset=".55" stopColor="#4fc8e8" /><stop offset="1" stopColor="#ff8fcf" /></linearGradient>
            </defs>
            {SERVICES.map((_, i) => <path key={i} d={IN(i)} className={i === sel ? 'is-on' : ''} />)}<path d={MID} className={ph >= 5 ? 'is-on' : ''} /><path d={OUT} className={ph >= 6 ? 'is-on' : ''} />
            {/* Light flows only where work is moving: brief to Glint while he works, Glint to me while I review, me to the chat as the files land. */}
            {inOn && <Flow key={`a${sel}-${again}`} d={IN(sel)} />}
            {midOn && <Flow key={`b${sel}-${again}`} d={MID} short />}
            {outOn && <Flow key={`c${sel}-${again}`} d={OUT} short />}
            <circle className={`sf-node${inOn ? ' is-on' : ''}`} cx="384" cy={J} r="3.5" /><circle className={`sf-node${midOn ? ' is-on' : ''}`} cx="512" cy={J} r="3.5" /><circle className={`sf-node${outOn ? ' is-on' : ''}`} cx="626" cy={J} r="3.5" />
          </svg>
          {mob && <svg className="sf-lines sf-lines-m" viewBox={`0 0 ${mob.w} ${mob.h}`} aria-hidden="true">
            <defs><linearGradient id="sf-aur-m" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2={mob.w} y2="0"><stop offset="0" stopColor="#7c5cff" /><stop offset=".55" stopColor="#4fc8e8" /><stop offset="1" stopColor="#ff8fcf" /></linearGradient></defs>
            <path d={mob.a} className="is-on" /><path d={mob.b} className={ph >= 5 ? 'is-on' : ''} /><path d={mob.c} className={ph >= 6 ? 'is-on' : ''} />
            {inOn && <Flow key={`a${sel}-${again}`} d={mob.a} short />}
            {midOn && <Flow key={`b${sel}-${again}`} d={mob.b} short />}
            {outOn && <Flow key={`c${sel}-${again}`} d={mob.c} />}
          </svg>}

          <div className="sf-list" ref={list} onScroll={onSwipe}>
            {SERVICES.map((x, i) => (
              <button key={x.name} type="button" aria-pressed={sel === i} className="sf-card" style={{ '--p': sel === i ? Math.min(6, Math.max(0, ph)) / 6 : 0 } as React.CSSProperties} onClick={() => pick(i)}>
                <em className="sf-num" aria-hidden="true">0{i + 1}</em><span className="sf-ico"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[i]}</svg></span>
                <span className="sf-txt"><b>{x.name}</b><span>{x.desc}</span></span>
                <i className="sf-port" aria-hidden="true" />
              </button>
            ))}
          </div>

          <div className="sf-core">
            <div className={`sf-box is-ai${inOn ? ' is-lit' : ''}`} {...slab}>{inOn && <Sparks />}<div className="sf-slab"><span><i className="sf-seat" data-glint-stop="" /></span></div><em>Glint · AI</em></div>
            <div className={`sf-box is-me${midOn ? ' is-lit' : ''}`} {...slab}>{midOn && <Sparks />}<div className="sf-slab"><span><img className="sf-photo" src={ME} alt="" loading="lazy" /></span></div><em>Abhishek</em></div>
            <p className="sf-status" data-done={ph >= 6} data-busy={ph >= 0 && ph < 6} aria-live="polite"><i />{status}<span className="sf-pips" aria-hidden="true"><b data-on={ph >= 1} /><b data-on={ph >= 5} /><b data-on={ph >= 6} /></span></p>
          </div>

          {/* Your team's chat: you post the brief, Glint works through it, I review and send. */}
          <div className="sf-win" id="sf-panel" role="tabpanel" aria-labelledby={`sf-tab-${sel}`}>
            <div className="sf-side">
              <p className="sf-proj"><span>Y</span><b>Your team</b></p>
              <p className="sf-sec">Channels</p>
              <p className="sf-item is-cur"><i>#</i>your-project</p><p className="sf-item"><i>#</i>design</p><p className="sf-item"><i>#</i>launch</p>
              <p className="sf-sec">Apps</p>
              <p className="sf-item"><i className="sf-app"><Sparkle /></i>Glint</p>
            </div>
            <div className="sf-main">
              <div className="sf-bar"><b><i>#</i>your-project</b><span>3 members</span></div>
              <div className="sf-msg is-you">
                <span className="sf-av">Y</span>
                <div><p className="sf-who"><b>You</b><time>9:00</time></p><p className="sf-what">Here is the brief.</p>
                  <p className="sf-files"><span className={`sf-prd${ph === 0 ? ' is-scan' : ''}`} key={`p${sel}-${again}`}><Ft name="PRD.md" />PRD.md</span></p></div>
              </div>
              <div className="sf-feed" key={`f${sel}-${again}`}>
                {ph >= 1 && <div className="sf-msg is-ai">
                  <span className="sf-av"><Sparkle /></span>
                  <div><p className="sf-who"><b>Glint</b><i>APP</i><time>9:01</time></p><p className="sf-what"><strong>{s.name}</strong></p>
                    <ul>{s.steps.map((t, k) => <li key={t} className={ph >= k + 2 || ph >= 5 ? 'is-done' : ph === k + 1 ? 'is-now' : ''}><Tick on={ph >= k + 2 || ph >= 5} />{t}</li>)}</ul></div>
                </div>}
                {ph >= 6 && <div className="sf-msg is-me">
                  <span className="sf-av"><img className="sf-photo" src={ME} alt="" /></span>
                  <div><p className="sf-who"><b>Abhishek</b><time>9:40</time></p><p className="sf-what">Reviewed and sent: {s.out}</p>
                    <p className="sf-files">{s.files.map((f, k) => <span key={f} style={{ animationDelay: `${150 + k * 110}ms` }}><Ft name={f} />{f}</span>)}</p></div>
                </div>}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
