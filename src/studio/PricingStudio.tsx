import { useState, type CSSProperties } from 'react'
import { LINKEDIN } from '../components/mascot/mascotLines.ts'
import { Sparkle } from './HeroStudio.tsx'
import './pricing-studio.css'

// Draft copy. Prices are placeholders (tinted on the page) until Abhishek sets them.
type Plan = { name: string; line: string; unit: string; cta: string; feats: string[] }
const MODES: { key: string; label: string; note: string; plans: [Plan, Plan] }[] = [
  { key: 'free', label: 'Freelancer', note: 'One project, fixed scope and price.', plans: [
    { name: 'Design', line: 'One flow or page, designed and ready to build', unit: '/ project', cta: 'Start a project', feats: ['One user flow or landing page', 'Clickable Figma prototype', 'Two review rounds', 'Figma file handed over', 'Updates in writing, no meetings needed'] },
    { name: 'Design + Build', line: 'Designed, then built in a real front end', unit: '/ project', cta: 'Start a build', feats: ['Everything in Design', 'Built in React, ready for your developers', 'A starter design system in code', 'Research and checks sped up with my AI assistant', 'A live preview link to share', 'Fixes for two weeks after handover'] },
  ] },
  { key: 'contract', label: 'Contractor', note: 'A monthly seat on your team. Pause or stop any month.', plans: [
    { name: 'Part-time', line: 'About half the week on your product', unit: '/ month', cta: 'Book part-time', feats: ['Around 20 hours a week', 'Design requests in a shared board', 'One weekly call', 'Figma files kept tidy for your team', 'Pause or stop any month'] },
    { name: 'Full-time', line: 'A full-time designer who also ships front end', unit: '/ month', cta: 'Book full-time', feats: ['Around 40 hours a week', 'In your stand-ups and your Slack', 'Design and front-end code together', 'Your design system kept up to date', 'AI skills set up for your team', 'Pause or stop any month'] },
  ] },
  { key: 'house', label: 'In-house', note: 'Thinking of hiring? Start with a trial, or talk about a role.', plans: [
    { name: 'Trial month', line: 'Work together for a month before you decide', unit: '/ month', cta: 'Start a trial', feats: ['One month, paid, on your real work', 'On your tools and your hours', 'A written handover at the end', 'No commitment after the month'] },
    { name: 'Full-time role', line: 'Join your team as a product designer', unit: 'salary', cta: 'Talk about a role', feats: ['UI/UX and product design', 'AI experience design', 'Front-end code for what I design', 'Design systems and team set-up', 'Ex-KPMG, now independent', 'Remote, or relocation by agreement'] },
  ] },
]
const Tick = () => <svg className="pr-tick" viewBox="0 0 18 18" aria-hidden="true"><circle cx="9" cy="9" r="9" /><path d="M5.4 9.3l2.4 2.4 4.8-5" fill="none" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" /></svg>
const ICON = [
  <path key="a" d="M5 19l4-1 9-9-3-3-9 9-1 4zM13.5 7.5l3 3" />,
  <path key="b" d="M8 8l-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14" />,
]

export function PricingStudio() {
  const [mode, setMode] = useState(0)
  const m = MODES[mode]
  // the live card: its light follows the pointer
  const glow = (e: React.PointerEvent<HTMLElement>) => { const r = e.currentTarget.getBoundingClientRect(); e.currentTarget.style.setProperty('--mx', `${e.clientX - r.left}px`); e.currentTarget.style.setProperty('--my', `${e.clientY - r.top}px`) }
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
      <p className="pr-note" key={m.key}>{m.note}</p>
      <div className="pr-cards">
        {m.plans.map((p, i) => (
          <article key={i} className={`pr-card${i ? ' is-pro' : ''}`} onPointerMove={i ? glow : undefined}>
            {i === 1 && <div className="pr-live" aria-hidden="true"><b /><b /><b />{Array.from({ length: 14 }, (_, k) => <i key={k} style={{ '--x': `${(k * 37 + 11) % 100}%`, '--d': `${-(k * 0.83) % 9}s`, '--t': `${7 + (k % 5) * 1.3}s`, '--s': `${2 + (k % 3)}px` } as CSSProperties} />)}</div>}
            <h3 className="pr-name">{p.name}</h3>
            <div className="pr-panel" key={m.key}>
              <span className="pr-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{ICON[i]}</svg></span>
              <p className="pr-line">{p.line}</p>
              <p className="pr-price"><span className="st-ph" title="Placeholder price">{p.unit === 'salary' ? 'Let’s talk' : '$0,000'}</span>{p.unit !== 'salary' && <small>{p.unit}</small>}</p>
              <a className="pr-cta" href={LINKEDIN} target="_blank" rel="noreferrer">{p.cta}</a>
              <ul className="pr-feats">{p.feats.map(f => <li key={f}><Tick />{f}</li>)}</ul>
            </div>
          </article>
        ))}
      </div>
    </section>
  )
}
