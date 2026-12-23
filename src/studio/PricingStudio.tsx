import { useState, type CSSProperties } from 'react'
import { LINKEDIN } from '../components/mascot/mascotLines.ts'
import { Sparkle } from './HeroStudio.tsx'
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
const ME = '/landing/about-me-portrait.webp'

/* The cards follow the user's reference (23 Dec): a tinted shell, an inner panel with the plan's name, a status pill, a two-line headline,
   the price, the button and a small person card; the features sit below the panel in two columns. The second card is the dark one.
   The person card is not a testimonial (there are none to quote yet): it says who you work with. */
export function PricingStudio() {
  const [mode, setMode] = useState(0)
  const m = MODES[mode]
  return (
    <section className="sv pr" aria-labelledby="pr-h">
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id="pr-h">Pricing</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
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
                  <p className="pr-price">{p.unit === 'salary' ? <span className="st-ph" title="Placeholder">Let’s talk</span> : <><sup>$</sup><span className="st-ph" title="Placeholder price">0,000</span><small>{p.unit === '/ month' ? '/mo' : p.unit}</small></>}</p>
                  <a className="pr-cta" href={LINKEDIN} target="_blank" rel="noreferrer">{p.cta}<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h9.5M8.5 4l4 4-4 4" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg></a>
                </div>
                <div className="pr-who"><p><img src={ME} alt="" loading="lazy" />Abhishek Kashid</p><p>You work with me directly.</p></div>
              </div>
            </div>
            <ul className="pr-feats">{p.feats.map(f => <li key={f}>{f}</li>)}</ul>
          </article>
        ))}
      </div>
      <p className="pr-note" key={m.key}>{m.note}</p>
    </section>
  )
}
