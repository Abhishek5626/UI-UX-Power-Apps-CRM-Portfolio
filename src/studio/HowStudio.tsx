import { useEffect, useRef, useState } from 'react'
import { Sparkle } from './HeroStudio.tsx'
import './how-studio.css'

// "How I Work", built from the Figma frame (1154 × 923 board). Four step cards send a line into Glint's box,
// Glint passes it to my box, and my box sends it down to the design: I design with AI.
// The step copy below is a draft in the frame's own example (the invoice check); only step 1 is from the frame.
const STEPS = [
  { name: 'Research', lead: 'The reviewer opens the bank app to check the account.', body: 'I ask which record they trust. AI groups repeated checks across sample invoices. I put both accounts side by side.', bring: 'A reviewer and sample invoices.', get: 'A map of lost time and the checks worth keeping.' },
  { name: 'Flows', lead: 'The check moves into the invoice itself.', body: 'I map the steps a reviewer takes today. AI drafts shorter flows. I keep the ones that remove an app switch.', bring: 'Your rules for holding a payment.', get: 'One flow from open invoice to verified.' },
  { name: 'Design', lead: 'Both account numbers sit side by side.', body: 'I design the screen in Figma. AI fills it with realistic invoices, so every state gets tested.', bring: 'Feedback on each round.', get: 'Final screens with every state.' },
  { name: 'Build', lead: 'The design ships as a working front end.', body: 'I build the components with AI and check them against the Figma file on phone and desktop.', bring: 'Access to your repo.', get: 'Code your developers can merge.' },
]
// One line per card into Glint's box, in board px. Left cards enter his left side, right cards his right side.
const LINES = ['M443 147C492 147 482 231 531 231', 'M711 147C662 147 672 231 623 231', 'M443 425C492 425 482 231 531 231', 'M711 425C662 425 672 231 623 231']
const Doc = ({ s }: { s: number }) => <svg className="hw-doc" width={s} height={s} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M6.04 2.29h6.25l3.75 3.75v9.59a2.08 2.08 0 0 1-2.08 2.08H6.04a2.08 2.08 0 0 1-2.08-2.08V4.38a2.08 2.08 0 0 1 2.08-2.09Z" /><path d="M12.29 2.29v2.5a1.25 1.25 0 0 0 1.25 1.25h2.5M6.46 6.67h4.58M6.46 9.79h2.29M6.46 12.29h2.29M6.46 14.79h2.29M11.25 9.79h2.29M11.25 12.29h2.29M11.25 14.79h2.29" /></svg>
const Dots = () => <span className="hw-dots" aria-hidden="true"><i /><i /><i /><i /></span>

export function HowStudio() {
  const [step, setStep] = useState(0), [run, setRun] = useState(0) // run restarts the line animation
  const root = useRef<HTMLElement>(null), fit = useRef<HTMLDivElement>(null), board = useRef<HTMLDivElement>(null)
  const seen = useRef(false), held = useRef(false)
  const go = (i: number) => { setStep(i); setRun(r => r + 1) }

  // The board is drawn at its Figma size and shrunk as one piece on narrower desktops; phones get their own stacked layout.
  useEffect(() => {
    const f = fit.current!, b = board.current!
    const size = () => { b.style.zoom = innerWidth < 768 ? '' : String(Math.min(1, f.clientWidth / 1154)) }
    const ro = new ResizeObserver(size); ro.observe(f); size()
    return () => ro.disconnect()
  }, [])
  // While the section is on screen the steps take turns; pointing at a card holds it.
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => { seen.current = e.isIntersecting }, { threshold: 0.35 }); io.observe(root.current!)
    const id = setInterval(() => { if (seen.current && !held.current && !document.hidden) { setStep(s => (s + 1) % 4); setRun(r => r + 1) } }, 3800)
    return () => { io.disconnect(); clearInterval(id) }
  }, [])

  return (
    <section className="hw" ref={root} aria-labelledby="hw-h">
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id="hw-h">How I Work</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
      </div>
      <div className="hw-fit" ref={fit}>
        <div className="hw-board" ref={board} data-run={run % 2}>
          <i className="hw-glow" aria-hidden="true" />
          <svg className="hw-lines" viewBox="0 0 1154 923" aria-hidden="true">
            {LINES.map((d, i) => <path key={i} d={d} />)}<path d="M577 277V299" /><path d="M577 391V576" />
            {/* The travelling light: the active step's line, then Glint to me, then me to the design. */}
            <g key={run}><path className="hw-beam is-a" d={LINES[step]} pathLength={1} /><path className="hw-beam is-b" d="M577 277V299" pathLength={1} /><path className="hw-beam is-c" d="M577 391V576" pathLength={1} /></g>
          </svg>
          {STEPS.map((s, i) => (
            <article key={s.name} className={`hw-card is-${i + 1}${step === i ? ' is-on' : ''}`} onMouseEnter={() => { held.current = true; if (step !== i) go(i) }} onMouseLeave={() => { held.current = false }}>
              <div className="hw-top">
                <div className="hw-title"><span className="hw-n">{i + 1}</span><h3>{s.name}</h3></div>
                <p className="hw-lead">{s.lead}</p>
                <p className="hw-text">{s.body}</p>
              </div>
              <div className="hw-io"><div><b>You bring</b><p>{s.bring}</p></div><div><b>You get</b><p>{s.get}</p></div></div>
            </article>
          ))}
          <div className="hw-core">
            <div className="hw-box is-ai"><span><i className="hw-seat" data-glint-stop="" /></span></div>
            <div className="hw-box is-me"><span><img src="/case-study-1/avatar-abhishek.webp" alt="Abhishek" width="80" height="80" loading="lazy" /></span></div>
          </div>
          <div className="hw-design">
            <div className="hw-d-bar"><span className="hw-d-name"><Doc s={20} />Invoice 842</span><span className="hw-d-nav">1 of 4<span><i><svg viewBox="0 0 26 26" aria-hidden="true"><path d="M14.5 10l-3 3 3 3" /></svg></i><i><svg viewBox="0 0 26 26" aria-hidden="true"><path d="M11.5 10l3 3-3 3" /></svg></i></span></span></div>
            <div className="hw-d-body">
              <div className="hw-d-row"><strong>Northline Supply</strong><span className="hw-hold"><i />On hold</span></div>
              <div className="hw-d-acc">
                <div><span><Doc s={16} />Saved account</span><p><Dots />3182</p></div>
                <div><span><Doc s={16} />Saved account</span><p><Dots /><em>7</em>182</p></div>
              </div>
              <hr />
              <div className="hw-d-note"><b>The account number has changed.</b><p>Confirm the new details with your supplier before paying.</p></div>
              <div className="hw-d-act"><span>View invoice</span><span className="hw-d-cta">Verify with supplier</span></div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
