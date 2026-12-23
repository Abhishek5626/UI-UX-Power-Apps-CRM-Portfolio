import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { LINKEDIN } from '../components/mascot/mascotLines.ts'
import { Sparkle } from './HeroStudio.tsx'
import './pricing-studio.css'

// Draft copy. Prices are placeholders (tinted on the page) until Abhishek sets them.
type Plan = { name: string; line: string; unit: string; cta: string; feats: string[] }
const MODES: { key: string; label: string; note: string; plans: [Plan, Plan] }[] = [
  // The main offer: a design subscription (flat monthly fee, a queue of requests, pause or stop any month).
  { key: 'sub', label: 'Subscription', note: 'One flat monthly fee. Queue as many requests as you like. Pause or stop any month.', plans: [
    { name: 'One at a time', line: 'A steady flow of design, one request after another', unit: '/ month', cta: 'Start a subscription', feats: ['Unlimited requests in your queue', 'One active request at a time', 'Unlimited revisions', 'Requests and updates in writing, no meetings needed', 'Figma files are yours', 'Pause or stop any month'] },
    { name: 'Two at a time', line: 'Design and front-end code, moving in parallel', unit: '/ month', cta: 'Start a subscription', feats: ['Everything in One at a time', 'Two active requests in parallel', 'Front-end code for what I design', 'A design system kept up to date', 'AI skills set up for your team', 'Pause or stop any month'] },
  ] },
  { key: 'project', label: 'One project', note: 'Fixed scope and price. A good way to try working together first.', plans: [
    { name: 'Design', line: 'One flow or page, designed and ready to build', unit: '/ project', cta: 'Start a project', feats: ['One user flow or landing page', 'Clickable Figma prototype', 'Two review rounds', 'Figma file handed over', 'Updates in writing, no meetings needed'] },
    { name: 'Design + Build', line: 'Designed, then built in a real front end', unit: '/ project', cta: 'Start a build', feats: ['Everything in Design', 'Built in React, ready for your developers', 'A starter design system in code', 'Research and checks sped up with my AI assistant', 'A live preview link to share', 'Fixes for two weeks after handover'] },
  ] },
  { key: 'house', label: 'In-house', note: 'Thinking of hiring? Start with a trial month, or talk about a role.', plans: [
    { name: 'Trial month', line: 'Work together for a month before you decide', unit: '/ month', cta: 'Start a trial', feats: ['One month, paid, on your real work', 'On your tools and your hours', 'A written handover at the end', 'No commitment after the month'] },
    { name: 'Full-time role', line: 'Join your team as a product designer', unit: 'salary', cta: 'Talk about a role', feats: ['UI/UX and product design', 'AI experience design', 'Front-end code for what I design', 'Design systems and team set-up', 'Ex-KPMG, now independent', 'Remote, or relocation by agreement'] },
  ] },
]
const Tick = () => <svg className="pr-tick" viewBox="0 0 18 18" aria-hidden="true"><circle cx="9" cy="9" r="9" /><path d="M5.4 9.3l2.4 2.4 4.8-5" fill="none" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" /></svg>
const Price = ({ p }: { p: Plan }) => <p className="pr-price"><span className="st-ph" title="Placeholder price">{p.unit === 'salary' ? 'Let’s talk' : '$0,000'}</span>{p.unit !== 'salary' && <small>{p.unit}</small>}</p>

/* One metal pass, after the Framer University "metal card" piece: it rests in a sleeve on the chosen plan with its top edge showing.
   Tap it and it lifts out of the sleeve and comes forward, full size, with what the subscription gives you engraved on it.
   Choosing the other plan drops the pass into that plan's sleeve, which switches that plan on. */
export function PricingStudio() {
  const [mode, setMode] = useState(0)
  const [on, setOn] = useState(1)                       // the plan holding the pass
  const [pass, setPass] = useState<'in' | 'open' | 'closing'>('in')
  const m = MODES[mode]
  const metal = useRef<HTMLButtonElement>(null)
  useEffect(() => {
    if (pass !== 'open') return
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') setPass('closing') }
    addEventListener('keydown', esc)
    return () => removeEventListener('keydown', esc)
  }, [pass])
  const toggle = () => {
    const el = metal.current, card = el?.closest('.pr-card')
    if (!el || !card) return
    if (pass === 'in') { // where "forward" is: the middle of its plan card
      const slot = el.parentElement!.getBoundingClientRect(), c = card.getBoundingClientRect()
      el.style.setProperty('--ox', `${c.left + c.width / 2 - 125 - slot.left}px`); el.style.setProperty('--oy', `${Math.max(16, c.height / 2 - 190) + c.top - slot.top}px`)
      setPass('open')
    } else if (pass === 'open') setPass('closing')
  }
  const sheen = (e: React.PointerEvent<HTMLElement>) => { const r = e.currentTarget.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, c = e.currentTarget.style; c.setProperty('--sx', `${x * 100}%`); c.setProperty('--ry', `${(x - 0.5) * 14}deg`); c.setProperty('--rx', `${(0.5 - y) * 10}deg`) }
  const choose = (i: number) => { setPass('in'); setOn(i) }
  return (
    <section className="sv pr" aria-labelledby="pr-h">
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id="pr-h">Pricing</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
      </div>
      <div className="pr-seg" role="tablist" aria-label="How you would work with me" style={{ '--i': mode, '--n': MODES.length } as CSSProperties}>
        <i className="pr-thumb" aria-hidden="true" />
        {MODES.map((x, i) => <button key={x.key} type="button" role="tab" aria-selected={mode === i} onClick={() => { setMode(i); setPass('in') }}>{x.label}</button>)}
      </div>
      <p className="pr-note" key={m.key}>{m.note}</p>
      <div className="pr-cards">
        {m.plans.map((p, i) => (
          <article key={i} className={`pr-card${on === i ? ' is-on' : ''}`} data-pass={on === i ? pass : undefined}>
            <div className="pr-top">
              <div><h3 className="pr-name">{p.name}</h3><p className="pr-line">{p.line}</p></div>
              <div className="pr-sleeve">
                <span className="pr-slot">
                  {on === i && (
                    <button type="button" className="pr-metal" ref={metal} key={m.key + i} onClick={toggle} onPointerMove={sheen} onAnimationEnd={e => { if (e.animationName === 'pr-back') setPass('in') }}
                      aria-expanded={pass === 'open'} aria-label={pass === 'open' ? 'Put the pass back' : `Open your ${m.label.toLowerCase()} pass: ${p.name}`}>
                      <span className="pr-metal-top"><span>Design pass</span><span>{m.label}</span></span>
                      <span className="pr-metal-name">{p.name}</span>
                      <span className="pr-metal-list">{p.feats.slice(0, 5).map(f => <span key={f}>{f}</span>)}</span>
                      <span className="pr-metal-foot"><span>Abhishek Kashid</span><span>One Man Design Agency</span></span>
                    </button>
                  )}
                </span>
                {on === i ? <span className="pr-leather" aria-hidden="true"><Sparkle /></span>
                  : <button type="button" className="pr-leather is-empty" onClick={() => choose(i)} aria-label={`Put the pass in ${p.name}`}><span>Insert pass</span></button>}
              </div>
            </div>
            <div className="pr-panel" key={m.key}>
              <Price p={p} />
              {on === i ? <a className="pr-cta" href={LINKEDIN} target="_blank" rel="noreferrer">{p.cta}</a> : <button type="button" className="pr-cta is-quiet" onClick={() => choose(i)}>Choose this plan</button>}
              <ul className="pr-feats">{p.feats.map(f => <li key={f}><Tick />{f}</li>)}</ul>
            </div>
          </article>
        ))}
      </div>
      <p className="pr-hint">{pass === 'open' ? 'Tap the pass, or press Esc, to put it back.' : 'Tap the metal pass to take it out.'}</p>
    </section>
  )
}
