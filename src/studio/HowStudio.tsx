import { useEffect, useRef, useState } from 'react'
import { Sparkle } from './HeroStudio.tsx'
import './how-studio.css'

// "How I Work", built from the Figma frame (1154 × 923 board). Four step cards send a line into Glint's box,
// Glint passes it to my box, and my box sends it down to the design: I design with AI.
// Step copy is from the case study's "Inside the payment prototype" section; step 3's "You bring / You get" are drafts (cut off in the reference).
const STEPS = [
  { name: 'Research', tag: '', lead: 'The reviewer opens the bank app to check the account.', body: 'I ask which record they trust. AI groups repeated checks across sample invoices. I put both accounts side by side.', bring: 'A reviewer and sample invoices.', get: 'A map of lost time and the checks worth keeping.' },
  { name: 'Decision rules', tag: '', lead: 'A changed account puts the payment on hold.', body: 'AI reads the invoice. Your policy owner and I decide who verifies a change and when to involve finance.', bring: 'A policy owner and supplier records.', get: 'Approval rules and test cases for each outcome.' },
  { name: 'Code and test', tag: '', lead: 'I test whether reviewers catch a false "verified" message.', body: 'I build a working prototype with live AI and sample data. I add a false "verified" message and watch for an unprompted check.', bring: 'A few reviewers for a short test.', get: 'What reviewers caught and what they missed.' },
  { name: 'Production UI', tag: 'Optional add-on', lead: 'I turn the tested prototype into finished screens in your design system.', body: 'I design each state, from a matched account to a failed check. AI flags gaps. I specify what users can do next and how to recover.', bring: 'Your design system or Figma library.', get: 'Figma screens for all 4 states and interaction notes for your developers.' },
]
// Board geometry per version, in board px: card row tops and height, top of the two boxes, top of the design, board height.
// 'full' is the Figma frame (rows sit lower than the frame's because the real copy runs longer); 'heads' keeps only each step's heading.
const GEO = { full: { ys: [30, 358], ch: 294, core: 212, design: 690, h: 1037 }, heads: { ys: [46, 148], ch: 64, core: 26, design: 292, h: 640 } }
const VERS: [keyof typeof GEO, string][] = [['heads', 'Headings only'], ['full', 'Full cards']]
const Doc = ({ s }: { s: number }) => <svg className="hw-doc" width={s} height={s} viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M6.04 2.29h6.25l3.75 3.75v9.59a2.08 2.08 0 0 1-2.08 2.08H6.04a2.08 2.08 0 0 1-2.08-2.08V4.38a2.08 2.08 0 0 1 2.08-2.09Z" /><path d="M12.29 2.29v2.5a1.25 1.25 0 0 0 1.25 1.25h2.5M6.46 6.67h4.58M6.46 9.79h2.29M6.46 12.29h2.29M6.46 14.79h2.29M11.25 9.79h2.29M11.25 12.29h2.29M11.25 14.79h2.29" /></svg>
const Dots = () => <span className="hw-dots" aria-hidden="true"><i /><i /><i /><i /></span>

export function HowStudio() {
  const [step, setStep] = useState(0), [run, setRun] = useState(0) // run restarts the line animation
  const [ver, setVer] = useState<keyof typeof GEO>('heads') // for picking
  const g = GEO[ver], cy = (i: number) => g.ys[i >> 1] + g.ch / 2, ay = g.core + 46
  // One line per card into Glint's box: left cards enter his left side, right cards his right side.
  const LINES = [0, 1, 2, 3].map(i => i % 2 ? `M711 ${cy(i)}C662 ${cy(i)} 672 ${ay} 623 ${ay}` : `M443 ${cy(i)}C492 ${cy(i)} 482 ${ay} 531 ${ay}`)
  const down = [`M577 ${g.core + 92}V${g.core + 114}`, `M577 ${g.core + 206}V${g.design}`]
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
      <div className="sv-pick"><div className="sv-looks" role="group" aria-label="Card version (for picking)"><span>Cards</span>{VERS.map(([k, n]) => <button key={k} type="button" aria-pressed={ver === k} onClick={() => setVer(k)}>{n}</button>)}</div></div>
      <div className="hw-fit" ref={fit}>
        <div className="hw-board" ref={board} data-run={run % 2} data-ver={ver} style={{ height: g.h }}>
          <i className="hw-glow" aria-hidden="true" />
          <svg className="hw-lines" viewBox={`0 0 1154 ${g.h}`} aria-hidden="true">
            {LINES.map((d, i) => <path key={i} d={d} />)}<path d={down[0]} /><path d={down[1]} />
            {/* The travelling light: the active step's line, then Glint to me, then me to the design. */}
            <g key={run}><path className="hw-beam is-a" d={LINES[step]} pathLength={1} /><path className="hw-beam is-b" d={down[0]} pathLength={1} /><path className="hw-beam is-c" d={down[1]} pathLength={1} /></g>
          </svg>
          {STEPS.map((s, i) => (
            <article key={s.name} className={`hw-card is-${i + 1}${step === i ? ' is-on' : ''}`} style={{ top: g.ys[i >> 1], minHeight: g.ch }} onMouseEnter={() => { held.current = true; if (step !== i) go(i) }} onMouseLeave={() => { held.current = false }}>
              <span className="hw-tab">0{i + 1}</span>
              <div className="hw-top">
                <div className="hw-title"><h3>{s.name}</h3>{s.tag && <span className="hw-tag">{s.tag}</span>}</div>
                {ver === 'full' && <><p className="hw-lead">{s.lead}</p><p className="hw-text">{s.body}</p></>}
              </div>
              {ver === 'full' && <div className="hw-io"><div><b>You bring</b><p>{s.bring}</p></div><div><b>You get</b><p>{s.get}</p></div></div>}
            </article>
          ))}
          <div className="hw-core" style={{ top: g.core }}>
            <div className="hw-box is-ai"><span><i className="hw-seat" data-glint-stop="" /></span></div>
            <div className="hw-box is-me"><span><img src="/case-study-1/avatar-abhishek.webp" alt="Abhishek" width="80" height="80" loading="lazy" /></span></div>
          </div>
          <div className="hw-design" style={{ top: g.design }}>
            <span className="hw-tab"><Doc s={14} /></span>
            <div className="hw-d-bar"><span className="hw-d-name"><Doc s={20} />Invoice 842</span><span className="hw-d-nav">1 of 4<span><i><svg viewBox="0 0 26 26" aria-hidden="true"><path d="M14.5 10l-3 3 3 3" /></svg></i><i><svg viewBox="0 0 26 26" aria-hidden="true"><path d="M11.5 10l3 3-3 3" /></svg></i></span></span></div>
            <div className="hw-d-body">
              <div className="hw-d-row"><strong>Northline Supply</strong><span className="hw-hold"><i />On hold</span></div>
              <div className="hw-d-acc">
                <div><span><Doc s={16} />Saved account</span><p><Dots />3182</p></div>
                <div><span><Doc s={16} />On this invoice</span><p><Dots /><em>7</em>182</p></div>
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
