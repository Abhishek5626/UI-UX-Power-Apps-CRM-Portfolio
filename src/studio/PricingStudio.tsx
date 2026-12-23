import { useEffect, useState, type CSSProperties } from 'react'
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
const LOOKS = [['pass', 'Club pass'], ['cart', 'Cartridge'], ['board', 'Live queue'], ['receipt', 'Receipt']] // concepts, for picking
const Motes = () => <>{Array.from({ length: 14 }, (_, k) => <i key={k} style={{ '--x': `${(k * 37 + 11) % 100}%`, '--d': `${-(k * 0.83) % 9}s`, '--t': `${7 + (k % 5) * 1.3}s`, '--s': `${2 + (k % 3)}px` } as CSSProperties} />)}</>
const Price = ({ p }: { p: Plan }) => <p className="pr-price"><span className="st-ph" title="Placeholder price">{p.unit === 'salary' ? 'Let’s talk' : '$0,000'}</span>{p.unit !== 'salary' && <small>{p.unit}</small>}</p>
const ASKS = ['Landing page', 'Onboarding flow', 'Pricing page', 'Dashboard', 'Icon set', 'Checkout', 'Settings', 'Email template'] // example requests for the queue demo

export function PricingStudio() {
  const [mode, setMode] = useState(0)
  const [look, setLook] = useState('pass')
  const [plan, setPlan] = useState(0) // which of the mode's two plans is shown
  const [tick, setTick] = useState(0) // Live queue: one step of work
  const m = MODES[mode], P = m.plans[plan]
  useEffect(() => {
    if (look !== 'board' || matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const id = window.setInterval(() => setTick(t => t + 1), 2600)
    return () => clearInterval(id)
  }, [look])
  // the live surfaces: their light follows the pointer
  const glow = (e: React.PointerEvent<HTMLElement>) => { const r = e.currentTarget.getBoundingClientRect(); e.currentTarget.style.setProperty('--mx', `${e.clientX - r.left}px`); e.currentTarget.style.setProperty('--my', `${e.clientY - r.top}px`) }
  const tilt = (e: React.PointerEvent<HTMLElement>) => { const r = e.currentTarget.getBoundingClientRect(), c = e.currentTarget.style; c.setProperty('--ry', `${((e.clientX - r.left) / r.width - 0.5) * 16}deg`); c.setProperty('--rx', `${(0.5 - (e.clientY - r.top) / r.height) * 12}deg`) }
  const flat = (e: React.PointerEvent<HTMLElement>) => { e.currentTarget.style.setProperty('--rx', '0deg'); e.currentTarget.style.setProperty('--ry', '0deg') }
  const slots = mode === 0 ? plan + 1 : 1, ask = (k: number) => ASKS[((k % ASKS.length) + ASKS.length) % ASKS.length]
  const price = P.unit === 'salary' ? 'Let’s talk' : '$0,000'
  return (
    <section className="sv pr" data-look={look} aria-labelledby="pr-h">
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id="pr-h">Pricing</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
      </div>
      <div className="sv-pick"><div className="sv-looks" role="group" aria-label="Concept (for picking)"><span>Concept</span>{LOOKS.map(([k, n]) => <button key={k} type="button" aria-pressed={look === k} onClick={() => setLook(k)}>{n}</button>)}</div></div>
      <div className="pr-seg" role="tablist" aria-label="How you would work with me" style={{ '--i': mode, '--n': MODES.length } as CSSProperties}>
        <i className="pr-thumb" aria-hidden="true" />
        {MODES.map((x, i) => <button key={x.key} type="button" role="tab" aria-selected={mode === i} onClick={() => { setMode(i); setPlan(0) }}>{x.label}</button>)}
      </div>
      <p className="pr-note" key={m.key}>{m.note}</p>
      <div className="pr-pass">
        {look === 'pass' && (
          <div className="pr-pass-l" onPointerMove={tilt} onPointerLeave={flat}>
            <div className="pr-club" onPointerMove={glow}>
              <div className="pr-live" aria-hidden="true"><b /><b /><b /><Motes /></div>
              <p className="pr-club-top"><span><Sparkle /></span>One Man Design Agency</p>
              <p className="pr-club-name" key={m.key}>{m.label}<br />pass</p>
              <p className="pr-club-foot"><span>Abhishek Kashid</span><span>{P.name}</span></p>
            </div>
            <p className="pr-pass-cap">One designer, one pass.<br /><span>No contracts to sign.</span></p>
          </div>
        )}
        {/* Cartridge: the two plans are cartridges. The chosen one sits in the player and its screen reads the plan out. */}
        {look === 'cart' && (
          <div className="pr-pass-l is-cart">
            <div className="pr-deck">
              <div className="pr-screen" aria-hidden="true"><div className="pr-live"><b /><b /><b /></div><span key={m.key + plan}><small>{m.label}</small>{P.name}<em>{price}{P.unit !== 'salary' && ` ${P.unit}`}</em></span></div>
              <div className="pr-slot" aria-hidden="true" />
              <div className="pr-carts">{m.plans.map((x, i) => <button key={x.name} type="button" className="pr-cartr" aria-pressed={plan === i} onClick={() => setPlan(i)}><i aria-hidden="true" /><span>{x.name}</span><em>{m.label}</em></button>)}</div>
            </div>
            <p className="pr-pass-cap">Pick a cartridge.<br /><span>Swap or eject any month.</span></p>
          </div>
        )}
        {/* Live queue: the subscription shown working. Requests wait, one or two are active, finished ones stack up. */}
        {look === 'board' && (
          <div className="pr-pass-l is-board">
            <div className="pr-board" aria-hidden="true">
              <div><p>Your queue</p>{[2, 1, 0].map(k => <span className="pr-ask" key={ask(tick + slots + k)}>{ask(tick + slots + k)}</span>)}</div>
              <div className="is-on"><p>Active · {slots}</p>{Array.from({ length: slots }, (_, k) => <span className="pr-ask" key={ask(tick + k)}><i />{ask(tick + k)}</span>)}</div>
              <div className="is-done"><p>Delivered</p>{[1, 2, 3].map(k => <span className="pr-ask" key={ask(tick - k)}><Tick />{ask(tick - k)}</span>)}</div>
            </div>
            <p className="pr-pass-cap">Queue anything.<br /><span>{slots === 1 ? 'One request moves at a time.' : 'Two requests move at a time.'}</span></p>
          </div>
        )}
        {/* Receipt: the plan printed as a receipt. Every feature is a line, the price is the total. */}
        {look === 'receipt' && (
          <div className="pr-pass-l is-receipt">
            <div className="pr-printer" aria-hidden="true"><i /></div>
            <div className="pr-paper" key={m.key + plan} aria-hidden="true">
              <p className="pr-paper-h">One Man Design Agency<span>{m.label} · {P.name}</span></p>
              <ul>{P.feats.map(f => <li key={f}><span>{f}</span><b>incl.</b></li>)}</ul>
              <p className="pr-paper-t"><span>Total {P.unit !== 'salary' && P.unit}</span><b>{price}</b></p>
              <p className="pr-paper-f">No setup fee · no contract</p>
            </div>
          </div>
        )}
        <div className="pr-pass-r">
          <div className="pr-in" role="tablist" aria-label="Plan" style={{ '--i': plan, '--n': 2 } as CSSProperties}><i className="pr-thumb" aria-hidden="true" />{m.plans.map((x, i) => <button key={x.name} type="button" role="tab" aria-selected={plan === i} onClick={() => setPlan(i)}>{x.name}</button>)}</div>
          <div className="pr-body" key={m.key + plan}>
            <Price p={P} />
            <p className="pr-line">{P.line}</p>
            <ul className="pr-feats">{P.feats.map(f => <li key={f}><Tick />{f}</li>)}</ul>
            <a className="pr-cta" href={LINKEDIN} target="_blank" rel="noreferrer">{P.cta}</a>
          </div>
        </div>
      </div>
    </section>
  )
}
