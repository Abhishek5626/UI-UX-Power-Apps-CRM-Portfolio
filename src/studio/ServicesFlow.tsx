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
// 3D icons: 3dicons.co (CC0), premium style.
// shortcut: hot-linked from the set's own storage while the icons are being picked; copy the five files into /public once approved.
const ICONS = ['49b6f4-target', '66b0f8-pencil', '3d005d-star', '5f20be-computer', '7e47be-setting'].map(n => `https://bvconuycpdvgzbvbkijl.supabase.co/storage/v1/object/public/sizes/${n}/dynamic/200/premium.webp`)
const ME = '/landing/about-me-portrait.webp'
const Tick = ({ on }: { on: boolean }) => <svg className={`sf-tick${on ? ' is-on' : ''}`} viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="6" /><path d="M4.2 7.2l1.9 1.9 3.7-4" /></svg>
// A pulse of light with a fading tail: four strokes of the same path whose heads stay together.
const Comet = ({ d, fast = false }: { d: string; fast?: boolean }) => <g className={`sf-comet${fast ? ' is-fast' : ''}`}>{[0.28, 0.17, 0.08, 0.025].map((l, k) => <path key={k} d={d} pathLength={1} style={{ '--l': l } as React.CSSProperties} />)}</g>

export function ServicesFlow() {
  const [sel, setSel] = useState(0), [ph, setPh] = useState(-1), [again, setAgain] = useState(0)
  const root = useRef<HTMLElement>(null), list = useRef<HTMLDivElement>(null), tabsEl = useRef<HTMLDivElement>(null), fit = useRef<HTMLDivElement>(null), board = useRef<HTMLDivElement>(null)
  const seen = useRef(false), auto = useRef(true), started = useRef(false)
  const s = SERVICES[sel]
  const look = (el: Element | null | undefined) => { const r = el?.getBoundingClientRect(); if (r) dispatchEvent(new CustomEvent('glint-key', { detail: { x: r.left + r.width / 2, y: r.top + r.height / 2 } })) }

  // Drawn at its design size and shrunk as one piece on narrower desktops; phones get their own stacked layout.
  useEffect(() => {
    const f = fit.current!, b = board.current!
    const size = () => { b.style.zoom = innerWidth < 768 ? '' : String(Math.min(1, f.clientWidth / 1154)) }
    const ro = new ResizeObserver(size); ro.observe(f); size()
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
  const pick = (i: number) => { auto.current = false; started.current = true; if (i === sel) setAgain(a => a + 1); else setSel(i) }
  const status = ph < 0 ? 'Ready' : ph === 0 ? 'Reading your brief' : ph <= 4 ? 'Glint is working' : ph === 5 ? 'Abhishek reviews' : 'Sent to your project'
  const inOn = ph >= 0 && ph <= 4, midOn = ph === 5, outOn = ph === 6

  return (
    <section className="sv sf" ref={root} aria-labelledby="sf-h">
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id="sf-h">Services I Offer</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
      </div>
      {/* Small pill tabs: the obvious control. The cards on the board do the same thing. */}
      <div className="sf-tabs" ref={tabsEl} role="tablist" aria-label="Services">
        {SERVICES.map((x, i) => <button key={x.name} type="button" role="tab" id={`sf-tab-${i}`} aria-selected={sel === i} aria-controls="sf-panel" className="sf-tab" onClick={() => pick(i)}>{SHORT[i]}</button>)}
      </div>
      <div className="sf-fit" ref={fit}>
        <div className="sf-board" ref={board} data-ph={ph}>
          <svg className="sf-lines" viewBox="0 0 1154 560" aria-hidden="true">
            {SERVICES.map((_, i) => <path key={i} d={IN(i)} className={i === sel ? 'is-on' : ''} />)}<path d={MID} className={ph >= 5 ? 'is-on' : ''} /><path d={OUT} className={ph >= 6 ? 'is-on' : ''} />
            {/* Light flows only where work is moving: brief to Glint while he works, Glint to me while I review, me to the chat as the files land. */}
            {inOn && <Comet key={`a${sel}-${again}`} d={IN(sel)} />}
            {midOn && <Comet key={`b${sel}-${again}`} d={MID} fast />}
            {outOn && <Comet key={`c${sel}-${again}`} d={OUT} fast />}
            <circle className={`sf-node${inOn ? ' is-on' : ''}`} cx="384" cy={J} r="3.5" /><circle className={`sf-node${midOn ? ' is-on' : ''}`} cx="512" cy={J} r="3.5" /><circle className={`sf-node${outOn ? ' is-on' : ''}`} cx="626" cy={J} r="3.5" />
          </svg>

          <div className="sf-list" ref={list} onScroll={onSwipe}>
            {SERVICES.map((x, i) => (
              <button key={x.name} type="button" aria-pressed={sel === i} className="sf-card" style={{ '--p': sel === i ? Math.min(6, Math.max(0, ph)) / 6 : 0 } as React.CSSProperties} onClick={() => pick(i)}>
                <span className="sf-ico"><img src={ICONS[i]} alt="" width="200" height="200" loading="lazy" decoding="async" /></span>
                <span className="sf-txt"><b>{x.name}</b><span>{x.desc}</span></span>
                <i className="sf-port" aria-hidden="true" />
              </button>
            ))}
          </div>

          <div className="sf-core">
            <div className={`sf-box is-ai${ph >= 1 && ph <= 4 ? ' is-lit' : ''}`}><span><i className="sf-seat" data-glint-stop="" /></span><em>Glint · AI</em></div>
            <div className={`sf-box is-me${ph === 5 ? ' is-lit' : ''}`}><span><img className="sf-photo" src={ME} alt="" loading="lazy" /></span><em>Abhishek</em></div>
            <p className="sf-status" data-done={ph >= 6} aria-live="polite"><i />{status}</p>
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
