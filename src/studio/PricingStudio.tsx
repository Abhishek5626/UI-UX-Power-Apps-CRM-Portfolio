import { useRef, useState, type CSSProperties } from 'react'
import { LINKEDIN } from '../components/mascot/mascotLines.ts'
import { Particles, Sparkle } from './HeroStudio.tsx'
import './pricing-studio.css'

// Draft copy. Prices are placeholders (tinted on the page) until Abhishek sets them.
type Plan = { name: string; head: [string, string]; pill: string; line: string; unit: string; cta: string; feats: string[] }
const MODES: { key: string; label: string; note: string; plans: [Plan, Plan] }[] = [
  // The main offer: a design subscription (flat monthly fee, a queue of requests, pause or stop any month).
  { key: 'sub', label: 'Subscription', note: 'One flat monthly fee. Queue as many requests as you like. Pause or stop any month.', plans: [
    { name: 'One at a time', head: ['One request at a time.', 'A steady flow of design.'], pill: 'Pause any month', line: 'A steady flow of design, one request after another', unit: '/ month', cta: 'Start a subscription', feats: ['Unlimited requests in your queue', 'One active request at a time', 'Unlimited revisions', 'Requests and updates in writing, no meetings needed', 'Figma files are yours', 'Pause or stop any month'] },
    { name: 'Two at a time', head: ['Design and code,', 'moving in parallel.'], pill: 'Design + front end', line: 'Design and front-end code, moving in parallel', unit: '/ month', cta: 'Start a subscription', feats: ['Everything in One at a time', 'Two active requests in parallel', 'Front-end code for what I design', 'A design system kept up to date', 'AI skills set up for your team', 'Pause or stop any month'] },
  ] },
  { key: 'project', label: 'One project', note: 'Fixed scope and price. A good way to try working together first.', plans: [
    { name: 'Design', head: ['One flow or page.', 'Designed, ready to build.'], pill: 'Fixed price', line: 'One flow or page, designed and ready to build', unit: '/ project', cta: 'Start a project', feats: ['One user flow or landing page', 'Clickable Figma prototype', 'Two review rounds', 'Figma file handed over', 'Updates in writing, no meetings needed'] },
    { name: 'Design + Build', head: ['Designed, then built', 'in a real front end.'], pill: 'Design + front end', line: 'Designed, then built in a real front end', unit: '/ project', cta: 'Start a build', feats: ['Everything in Design', 'Built in React, ready for your developers', 'A starter design system in code', 'Research and checks sped up with my AI assistant', 'A live preview link to share', 'Fixes for two weeks after handover'] },
  ] },
  { key: 'house', label: 'In-house', note: 'Thinking of hiring? Start with a trial month, or talk about a role.', plans: [
    { name: 'Trial month', head: ['A paid trial month', 'before you decide.'], pill: 'No commitment', line: 'Work together for a month before you decide', unit: '/ month', cta: 'Start a trial', feats: ['One month, paid, on your real work', 'On your tools and your hours', 'A written handover at the end', 'No commitment after the month'] },
    { name: 'Full-time role', head: ['A product designer', 'on your team.'], pill: 'Open to roles', line: 'Join your team as a product designer', unit: 'salary', cta: 'Talk about a role', feats: ['UI/UX and product design', 'AI experience design', 'Front-end code for what I design', 'Design systems and team set-up', 'Ex-KPMG, now independent', 'Remote, or relocation by agreement'] },
  ] },
]

/* The cards follow the user's reference (23 Dec): a tinted shell, an inner panel with the plan's name, a status pill, a two-line headline,
   the price, the button and a small person card; the features sit below the panel in two columns. The second card is the dark one.
   The person card is not a testimonial (there are none to quote yet): it says who you work with. */
export function PricingStudio() {
  const [mode, setMode] = useState(0)
  const [open, setOpen] = useState([false, false])
  const [sel, setSel] = useState(0)                    // the plan whose pass is open
  const dlg = useRef<HTMLDialogElement>(null)
  const show = (i: number, from: HTMLElement) => { // the pass flies out of its pocket: start where the pocket is
    const d = dlg.current, r = from.getBoundingClientRect(); if (!d) return
    d.style.setProperty('--fx', `${r.left + r.width / 2 - innerWidth / 2}px`); d.style.setProperty('--fy', `${r.top + r.height / 2 - innerHeight / 2}px`)
    setSel(i); d.classList.remove('is-out'); d.showModal()
  }
  const shut = () => dlg.current?.classList.add('is-out') // plays the way back, then closes (onAnimationEnd)
  const tilt = (e: React.PointerEvent<HTMLElement>) => { const r = e.currentTarget.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, c = e.currentTarget.style; c.setProperty('--ry', `${(x - 0.5) * 12}deg`); c.setProperty('--rx', `${(0.5 - y) * 9}deg`); c.setProperty('--sx', `${15 + x * 70}%`) }
  const m = MODES[mode]
  const big = m.plans[sel]
  return (
    <section className="sv pr" aria-labelledby="pr-h">
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">Plans</span></p>
        <h2 className="sv-h2" id="pr-h">Pricing</h2>
        <p className="sv-body">A monthly subscription, a single project, <br />or a designer on your team.</p>
      </div>
      <div className="pr-seg" role="tablist" aria-label="How you would work with me" style={{ '--i': mode, '--n': MODES.length } as CSSProperties}>
        <i className="pr-thumb" aria-hidden="true" />
        {MODES.map((x, i) => <button key={x.key} type="button" role="tab" aria-selected={mode === i} onClick={() => setMode(i)}>{x.label}</button>)}
      </div>
      <div className="pr-cards">
        {m.plans.map((p, i) => (
          <article key={m.key + i} className={`pr-card${i ? ' is-dark' : ''}`}>
            <div className="pr-panel">
              <p className="pr-row"><span className="pr-name">{p.name}</span><span className="pr-pill">{p.pill}</span></p>
              <h3 className="pr-head">{p.head[0]}<br /><span>{p.head[1]}</span></h3>
              <div className="pr-buy">
                <div>
                  <p className="pr-price">{p.unit === 'salary' ? 'Let’s talk' : <><sup>$</sup>0,000<small>{p.unit === '/ month' ? '/mo' : p.unit}</small></>}</p>
                  <button type="button" className="pr-more" aria-expanded={open[i]} aria-controls={`pr-f${i}`} onClick={() => setOpen(o => o.map((v, k) => k === i ? !v : v))}>{open[i] ? 'View less' : 'View more'}<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg></button>
                </div>
              </div>
              <button type="button" className={`pr-tuck ${i ? 'is-gold' : 'is-kraft'}`} onClick={e => show(i, e.currentTarget)} aria-haspopup="dialog" aria-label={`Open the ${p.name} pass`}>
                <span className="pr-pass">
                  <span className="pr-pass-top"><span>Design pass</span>{i ? <Sparkle /> : <i />}</span>
                  <span className="pr-pass-name">{p.name}</span>
                  <span className="pr-pass-sub">{m.label}</span>
                </span>
              </button>
            </div>
            <ul className="pr-feats" id={`pr-f${i}`} data-open={open[i]}>{p.feats.map(f => <li key={f}>{f}</li>)}</ul>
            <div className="pr-foot">
              {i ? <a className="hs-wiza pr-wiza" href={LINKEDIN} target="_blank" rel="noreferrer"><i className="hs-wiza-ring" /><i className="hs-wiza-cover" /><i className="hs-wiza-glow" /><span className="hs-wiza-fx"><Particles /></span><span className="hs-wiza-label">{p.cta}</span></a>
                : <a className="pr-cta is-plain" href={LINKEDIN} target="_blank" rel="noreferrer">{p.cta}</a>}
            </div>
          </article>
        ))}
      </div>
      <p className="pr-note" key={m.key}>{m.note}</p>
      <dialog className="pr-dlg" ref={dlg} aria-label={`${big.name} pass`} onClick={e => { if (e.target === e.currentTarget) shut() }} onCancel={e => { e.preventDefault(); shut() }}
        onAnimationEnd={e => { if (e.animationName === 'pr-fly-out') { e.currentTarget.close(); e.currentTarget.classList.remove('is-out') } }}>
        <div className="pr-fly">
          <div className={`pr-big ${sel ? 'is-gold' : 'is-kraft'}`} onPointerMove={tilt} onPointerLeave={e => e.currentTarget.removeAttribute('style')}>
            <p className="pr-pass-top"><span>Design pass · {m.label}</span>{sel ? <Sparkle /> : <i />}</p>
            <h3 className="pr-big-name">{big.name}</h3>
            <p className="pr-big-line">{big.head[0]} {big.head[1]}</p>
            <ul className="pr-big-list">{big.feats.map(f => <li key={f}>{f}</li>)}</ul>
            <div className="pr-big-foot">
              <p className="pr-big-price">{big.unit === 'salary' ? 'Let’s talk' : <>$0,000<small>{big.unit === '/ month' ? '/mo' : big.unit}</small></>}</p>
              <a className="pr-big-cta" href={LINKEDIN} target="_blank" rel="noreferrer">{big.cta}</a>
            </div>
            <p className="pr-big-sign"><span>Abhishek Kashid</span><span>One Man Design Agency</span></p>
          </div>
          <button type="button" className="pr-x" onClick={shut}>Close</button>
        </div>
      </dialog>
    </section>
  )
}
