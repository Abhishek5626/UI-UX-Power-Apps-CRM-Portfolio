import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Sparkle } from './HeroStudio.tsx'
import { SERVICES, Ft } from './ServicesStudio.tsx'
import { serviceIcons } from './icons3d.ts'
import './services-flow.css'

// Services as a flow (board 1154 × 560): the five services on the left send a line into Glint, Glint hands it to me,
// and I send the result into your project on the right. One service runs at a time:
// ph 0 the light leaves the card and Glint reads the brief · 1–4 his steps tick · 5 I review · 6 the files land in the project.
const CY = (i: number) => 46 + i * 96 + 42
const IN = (i: number) => `M308 ${CY(i)}C350 ${CY(i)} 342 280 384 280`
const Tick = ({ on }: { on: boolean }) => <svg className={`sf-tick${on ? ' is-on' : ''}`} viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="6" /><path d="M4.2 7.2l1.9 1.9 3.7-4" /></svg>

export function ServicesFlow({ extra }: { extra?: ReactNode }) {
  const [sel, setSel] = useState(0), [ph, setPh] = useState(-1), [again, setAgain] = useState(0), [hot, setHot] = useState('')
  const [ico, setIco] = useState<{ ink: string[]; glass: string[] } | null>(null)
  const root = useRef<HTMLElement>(null), fit = useRef<HTMLDivElement>(null), board = useRef<HTMLDivElement>(null)
  const seen = useRef(false), auto = useRef(true), started = useRef(false)
  const s = SERVICES[sel]
  const look = (el: Element | null | undefined) => { const r = el?.getBoundingClientRect(); if (r) dispatchEvent(new CustomEvent('glint-key', { detail: { x: r.left + r.width / 2, y: r.top + r.height / 2 } })) }

  useEffect(() => { let live = true; serviceIcons().then(v => { if (live) setIco(v) }); return () => { live = false } }, [])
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
    const at = [1000, 1500, 2000, 2500, 3200, 4000], ids = at.map((ms, k) => setTimeout(() => { setPh(k + 1); if (k === 5) look(board.current?.querySelector('.sf-msg.is-me')) }, ms))
    ids.push(setTimeout(function next() { if (auto.current && seen.current && !document.hidden) setSel(i => (i + 1) % SERVICES.length); else if (auto.current) ids.push(setTimeout(next, 1500)) }, 8200))
    return () => ids.forEach(clearTimeout)
  }, [sel, again])
  const pick = (i: number) => { auto.current = false; started.current = true; if (i === sel) setAgain(a => a + 1); else setSel(i) }
  const status = ph < 0 ? 'Ready' : ph === 0 ? 'Reading your brief' : ph <= 4 ? 'Glint is working' : ph === 5 ? 'Abhishek reviews' : 'Sent to your project'

  return (
    <section className="sv sf" ref={root} aria-labelledby="sv-h">
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id="sv-h">Services I Offer</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
      </div>
      {extra && <div className="sv-pick">{extra}</div>}
      <div className="sf-fit" ref={fit}>
        <div className="sf-board" ref={board} data-ph={ph}>
          <svg className="sf-lines" viewBox="0 0 1154 560" aria-hidden="true">
            {SERVICES.map((_, i) => <path key={i} d={IN(i)} className={i === sel ? 'is-on' : ''} />)}<path d="M476 280H512" /><path d="M604 280H632" />
            {ph >= 0 && <path key={`a${sel}-${again}`} className="sf-beam" d={IN(sel)} pathLength={1} />}
            {ph >= 5 && <path key={`b${sel}-${again}`} className="sf-beam is-b" d="M476 280H512" pathLength={1} />}
            {ph >= 6 && <path key={`c${sel}-${again}`} className="sf-beam is-b" d="M604 280H632" pathLength={1} />}
          </svg>

          <div className="sf-list" role="tablist" aria-label="Services" aria-orientation="vertical">
            {SERVICES.map((x, i) => (
              <button key={x.name} type="button" role="tab" aria-selected={sel === i} aria-controls="sf-panel" className="sf-card" style={{ '--p': sel === i ? Math.max(0, ph) / 6 : 0 } as React.CSSProperties} onClick={() => pick(i)}>
                <span className="sf-ico">{ico && <><img src={ico.ink[i]} alt="" /><img className="is-on" src={ico.glass[i]} alt="" /></>}</span>
                <span className="sf-txt"><b>{x.name}</b><span>{x.desc}</span></span>
                <i className="sf-port" aria-hidden="true" />
              </button>
            ))}
          </div>

          <div className="sf-core">
            <div className={`sf-box is-ai${ph >= 1 && ph <= 4 ? ' is-lit' : ''}`}><span><i className="sf-seat" data-glint-stop="" /></span><em>Glint · AI</em></div>
            <div className={`sf-box is-me${ph === 5 ? ' is-lit' : ''}`}><span><img src="/case-study-1/avatar-abhishek.webp" alt="" width="80" height="80" loading="lazy" /></span><em>Abhishek</em></div>
            <p className="sf-status" data-done={ph >= 6} aria-live="polite"><i />{status}</p>
          </div>

          {/* Your project: the brief you bring, then what comes back. */}
          <div className="sf-win" id="sf-panel" role="tabpanel">
            <div className="sf-side">
              <p className="sf-proj"><span /><b>Your project</b></p>
              <p className="sf-sec">Brief</p>
              <p className="sf-item is-cur"><Ft name="PRD.md" />PRD.md</p>
              <p className="sf-sec">Delivered<i>{ph >= 6 ? s.files.length : 0}</i></p>
              <div key={`s${sel}`}>{s.files.map((f, k) => <p key={f} className={`sf-item${ph >= 6 ? ' is-in' : ''}${hot === f ? ' is-hot' : ''}`} style={{ transitionDelay: `${k * 90}ms` }} onMouseEnter={() => setHot(f)} onMouseLeave={() => setHot('')}><Ft name={f} /><span>{f}</span></p>)}</div>
            </div>
            <div className="sf-main">
              <div className="sf-bar"><Ft name="PRD.md" /><b>PRD.md</b><span>from you</span></div>
              <div className={`sf-prd${ph === 0 ? ' is-scan' : ''}`} key={`p${sel}-${again}`}>
                {[['Goal', 'What should change for your users'], ['Users', 'Who it is for'], ['Scope', 'What is in, and what is out']].map(([l, t]) => <p key={l}><b>{l}</b><span>{t}</span></p>)}
              </div>
              <div className="sf-feed" key={`f${sel}-${again}`}>
                {ph >= 1 && <div className="sf-msg is-ai">
                  <span className="sf-av"><Sparkle /></span>
                  <div><p className="sf-who"><b>Glint</b><i>AI</i></p><p className="sf-what">{s.name}</p>
                    <ul>{s.steps.map((t, k) => <li key={t} className={ph >= k + 2 || ph >= 5 ? 'is-done' : ph === k + 1 ? 'is-now' : ''}><Tick on={ph >= k + 2 || ph >= 5} />{t}</li>)}</ul></div>
                </div>}
                {ph >= 6 && <div className="sf-msg is-me">
                  <span className="sf-av"><img src="/case-study-1/avatar-abhishek.webp" alt="" /></span>
                  <div><p className="sf-who"><b>Abhishek</b></p><p className="sf-what">Reviewed and sent: {s.out}</p>
                    <p className="sf-files">{s.files.map((f, k) => <span key={f} className={hot === f ? 'is-hot' : ''} style={{ animationDelay: `${150 + k * 110}ms` }} onMouseEnter={() => setHot(f)} onMouseLeave={() => setHot('')}><Ft name={f} />{f}</span>)}</p></div>
                </div>}
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
