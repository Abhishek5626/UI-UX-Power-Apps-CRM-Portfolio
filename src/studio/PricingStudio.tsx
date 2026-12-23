import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { LINKEDIN } from '../components/mascot/mascotLines.ts'
import { Sparkle } from './HeroStudio.tsx'
import './pricing-studio.css'

/* Pricing, built from the user's Figma frames "Pricing Version 1" and "Pricing Version 2" (23 Dec).
   Two cards. Each has a pass that carries the plan's bullet points: paper for the one-off project, gold for the subscription.
   Version 1: the pass stands behind its card and peeks over the top. Version 2: the pass sits inside the card's panel, cut by it.
   Tap a pass and it flies to the middle of the screen, full size, over a blurred page. Draft copy; prices are placeholders. */
const PLANS = [
  { key: 'project', mat: 'is-kraft', name: 'One project', sub: 'Fixed scope, fixed price', unit: '/ project', tag: 'One-off', cta: 'Start a project', pass: 'Project pass',
    feats: ['One flow, page or site, scoped up front', 'Designed in Figma', 'Built in front-end code if you need it', 'Figma files and code are yours', 'You work with me directly'] },
  { key: 'sub', mat: 'is-gold', name: 'Subscription', sub: 'Design and code, every month', unit: '/ month', tag: 'Monthly', cta: 'Start a subscription', pass: 'Design pass',
    feats: ['Unlimited requests in your queue', 'One or two active requests at a time', 'Design and front-end code', 'A design system kept up to date', 'AI skills set up for your team', 'Pause or stop any month'] },
]
// Figma positions of each pass, relative to its card (V1) or its panel (V2); rotation is Figma's, turned the CSS way
const SPOT = { 1: [['24.19px', '-17.98px', '-11.56deg'], ['247.5px', '-41px', '5.86deg']], 2: [['calc(100% - 175.9px)', '94px', '-11.56deg'], ['calc(100% - 175.9px)', '94px', '-11.56deg']] } as const

export function PricingStudio() {
  const [v, setV] = useState<1 | 2>(1)
  const [sel, setSel] = useState(0)                    // the plan whose pass is open
  const [seen, setSeen] = useState(false)              // the clouds roll in once the section is on screen
  const root = useRef<HTMLElement>(null), dlg = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setSeen(true); io.disconnect() } }, { threshold: 0.25 })
    if (root.current) io.observe(root.current)
    return () => io.disconnect()
  }, [])
  const show = (i: number, from: HTMLElement) => { // the pass flies out from where it stands
    const d = dlg.current, r = from.getBoundingClientRect(); if (!d) return
    d.style.setProperty('--fx', `${r.left + r.width / 2 - innerWidth / 2}px`); d.style.setProperty('--fy', `${r.top + r.height / 2 - innerHeight / 2}px`)
    setSel(i); d.classList.remove('is-out'); d.showModal()
  }
  const shut = () => dlg.current?.classList.add('is-out') // plays the way back, then closes (onAnimationEnd)
  const tilt = (e: React.PointerEvent<HTMLElement>) => { const r = e.currentTarget.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, c = e.currentTarget.style; c.setProperty('--ry', `${(x - 0.5) * 12}deg`); c.setProperty('--rx', `${(0.5 - y) * 9}deg`); c.setProperty('--sx', `${15 + x * 70}%`) }
  const big = PLANS[sel]
  const pass = (i: number) => { const p = PLANS[i], [x, y, r] = SPOT[v][i]; return (
    <button type="button" className={`pr-tuck ${p.mat}`} style={{ '--x': x, '--y': y, '--r': r, '--w': `${i * 1.3}s` } as CSSProperties} onClick={e => show(i, e.currentTarget)} aria-haspopup="dialog" aria-label={`Open the ${p.name} pass to see what is included`}>
      <span className="pr-pass">
        <span className="pr-pass-top"><span>{p.pass}</span>{i ? <Sparkle /> : <i />}</span>
        <span className="pr-pass-name">{p.name}</span>
        <span className="pr-pass-sub">Tap to open</span>
      </span>
    </button>
  ) }
  return (
    <section className="sv pr" data-v={v} data-in={seen} ref={root} aria-labelledby="pr-h">
      <div className="pr-sky" aria-hidden="true">
        <svg width="0" height="0"><filter id="pr-cloud" x="-30%" y="-60%" width="160%" height="220%"><feTurbulence type="fractalNoise" baseFrequency="0.011 0.019" numOctaves="4" seed="7" /><feDisplacementMap in="SourceGraphic" scale="70" /><feGaussianBlur stdDeviation="7" /></filter></svg>
        {[0, 1, 2, 3, 4, 5, 6].map(i => <span key={i} className="pr-cloud" style={{ '--i': i } as CSSProperties}><i /></span>)}
      </div>
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">Plans</span></p>
        <h2 className="sv-h2" id="pr-h">Pricing</h2>
        <p className="sv-body">One project at a fixed price, <br />or design and code every month.</p>
      </div>
      <div className="sv-pick"><div className="sv-looks" role="group" aria-label="Pass position (for picking)"><span>Pass</span><button type="button" aria-pressed={v === 1} onClick={() => setV(1)}>1 · Behind the card</button><button type="button" aria-pressed={v === 2} onClick={() => setV(2)}>2 · Inside the card</button></div></div>
      <div className="pp-row">
        {PLANS.map((p, i) => (
          <div className="pp-slot" key={p.key}>
            {v === 1 && pass(i)}
            <article className={`pp-card ${p.mat}`}>
              <div className="pp-panel">
                <div className="pp-info">
                  <div className="pp-id"><i className="pp-orb" aria-hidden="true" /><div><h3 className="pp-name">{p.name}</h3><p className="pp-sub">{p.sub}</p></div></div>
                  <p className="pp-price"><span>$</span><b>0,000</b><small>{p.unit}</small></p>
                </div>
                <span className="pp-tag">{p.tag}</span>
                {v === 2 && pass(i)}
              </div>
              <a className="pp-cta" href={LINKEDIN} target="_blank" rel="noreferrer">{p.cta}</a>
            </article>
          </div>
        ))}
      </div>
      <dialog className="pr-dlg" ref={dlg} aria-label={`${big.name} pass`} onClick={e => { if (e.target === e.currentTarget) shut() }} onCancel={e => { e.preventDefault(); shut() }}
        onAnimationEnd={e => { if (e.animationName === 'pr-fly-out') { e.currentTarget.close(); e.currentTarget.classList.remove('is-out') } }}>
        <div className="pr-fly">
          <div className={`pr-big ${big.mat}`} onPointerMove={tilt} onPointerLeave={e => e.currentTarget.removeAttribute('style')}>
            <p className="pr-pass-top"><span>{big.pass}</span>{sel ? <Sparkle /> : <i />}</p>
            <h3 className="pr-big-name">{big.name}</h3>
            <p className="pr-big-line">{big.sub}</p>
            <ul className="pr-big-list">{big.feats.map(f => <li key={f}>{f}</li>)}</ul>
            <div className="pr-big-foot">
              <p className="pr-big-price">$0,000<small>{big.unit}</small></p>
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
