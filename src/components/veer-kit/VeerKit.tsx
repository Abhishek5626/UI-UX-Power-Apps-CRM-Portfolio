import { useState } from 'react'
import boxes from '../../pages/case-data/veer-boxes.json'
import './veer-kit.css'

/** Veer's case-study figures, in the prototype's own world: Electrys black cards, Satoshi, a violet-to-pink accent and
 *  charger green. Every phone screen is a real capture of portfolio-outreach/p6-prototype (case_assets.py copies them);
 *  the rings on the decision screens are measured from the prototype by tools/capture.mjs. Controls are plain buttons. */
const BASE = '/case-study-22'
const Ico = ({ n }: { n: string }) => <i className="vr-i" style={{ ['--i' as string]: `url(${BASE}/icons/${n}.svg)` }} aria-hidden="true" />
const Phone = ({ src, alt, ring }: { src: string; alt: string; ring?: { x: number; y: number; w: number; h: number } }) => (
  <div className="vr-phone">
    <img src={`${BASE}/${src}.webp`} alt={alt} loading="lazy" />
    {ring && <span className="vr-ring" style={{ left: `${ring.x}%`, top: `${ring.y}%`, width: `${ring.w}%`, height: `${ring.h}%` }} />}
  </div>
)

/* ---------------------------------------------------------------- hero and at a glance */
export function Cover() {
  return (
    <div className="vr">
      <figure className="vr-cover">
        <p className="vr-cover-top"><span className="vr-logo">V</span>Veer · EV companion · concept</p>
        <h4 className="vr-st">Will I make it today, <span>and will the charger work?</span></h4>
        <div className="vr-cover-phones">
          <Phone src="home-scooter" alt="Overview: the scooter is short by 7 km today, with a button to plan a charge" />
          <Phone src="map" alt="Stations: chargers on a dark map, each pin with its free plug count" />
          <Phone src="charge" alt="Charging details: 65% and the power curve" />
        </div>
      </figure>
    </div>
  )
}

/* ---------------------------------------------------------------- pre-drive check: the household */
export const HOUSE = [
  ['Daily worry', 'Long trips and where to stop on the way', 'Will one charge cover today, and where do I charge at a flat with no plug'],
  ['Charging', 'Public fast chargers, and a wallbox at home', 'A home socket, an office plug, sometimes a swap station'],
  ['Talks to the phone by', 'The car’s own internet link', 'Bluetooth, the scooter apps’ most common complaint'],
  ['Extras people use', 'Cooling the cabin before you leave, a trip planner', 'Find my scooter, theft alerts, ride stats'],
]
export function Household() {
  return (
    <div className="vr">
      <div className="vr-grid vr-grid-2">
        {([['electric-car', 'Car', 1], ['electric-moped', 'Scooter', 2]] as const).map(([icon, name, col]) => (
          <section key={name} className="vr-card">
            <header className="vr-card-head"><span className="vr-chip-ic"><Ico n={icon} /></span><p className="vr-title">{name}</p></header>
            <dl className="vr-pairs">{HOUSE.map((r) => <div key={r[0]}><dt>{r[0]}</dt><dd>{r[col]}</dd></div>)}</dl>
          </section>
        ))}
      </div>
      <figcaption>Summarised from owner reviews of Indian car and scooter apps on the Play Store and App Store, December 2026.</figcaption>
    </div>
  )
}

/* ---------------------------------------------------------------- route survey: what the research said */
export function Survey({ items }: { items: { v: string; k: string; src: string; does: string }[] }) {
  return (
    <div className="vr">
      <ul className="vr-grid vr-grid-4">
        {items.map((s) => (
          <li key={s.k} className="vr-card">
            <p className="vr-big">{s.v}</p>
            <p className="vr-title">{s.k}</p>
            <div className="vr-well"><p className="vr-label"><Ico n="bolt" />What Veer does</p><p>{s.does}</p></div>
            <p className="vr-foot">{s.src}</p>
          </li>
        ))}
      </ul>
    </div>
  )
}

/** KPI cards (Pinterest 'ui design card' board): icon chip, grey label, one big number with its unit, a footer note. */
export function Figures({ items }: { items: { icon: string; label: string; v: string; unit?: string; note: string }[] }) {
  return (
    <div className="vr vr-span">
      <ul className="vr-grid vr-grid-4">
        {items.map((f) => (
          <li key={f.label} className="vr-card">
            <span className="vr-chip-ic"><Ico n={f.icon} /></span>
            <p className="vr-label">{f.label}</p>
            <p className="vr-big">{f.v}{f.unit && <small>{f.unit}</small>}</p>
            <p className="vr-foot">{f.note}</p>
          </li>
        ))}
      </ul>
    </div>
  )
}

/* ---------------------------------------------------------------- the trip: every screen as a stop on one route */
export type Stop = { name: string; img: string[]; text: string }
export function Trip({ stops }: { stops: Stop[] }) {
  const [i, set] = useState(0)
  const s = stops[i]
  return (
    <div className="vr">
      <div className="vr-card vr-trip">
        {/* progress checklist, after Contra's profile-completion panel: big count, thick bar, ticks for screens passed */}
        <div className="vr-progress">
          <p className="vr-label">Trip progress</p>
          <p className="vr-count"><b>{i + 1}</b><span>of {stops.length} screens</span></p>
          <div className="vr-bar" role="progressbar" aria-label="Screens seen" aria-valuemin={1} aria-valuemax={stops.length} aria-valuenow={i + 1}>
            <i style={{ width: `${((i + 1) / stops.length) * 100}%` }} />
          </div>
          <ol className="vr-check" aria-label="Screens in order">
            {stops.map((t, j) => (
              <li key={t.name}>
                <button type="button" className={j < i ? 'is-past' : j === i ? 'is-on' : ''} aria-current={j === i ? 'step' : undefined} onClick={() => set(j)}>
                  <span className="vr-tick">{j < i && <Ico n="check" />}</span>{t.name}
                </button>
              </li>
            ))}
          </ol>
        </div>
        <div className="vr-stop">
          <div className="vr-stop-text" aria-live="polite">
            <span className="vr-tag">Stop {i + 1} of {stops.length}</span>
            <p className="vr-h">{s.name}</p>
            <p>{s.text}</p>
          </div>
          <div className="vr-stop-phones" key={i}>{s.img.map((m, j) => <Phone key={m} src={m} alt={`${s.name}${s.img.length > 1 ? `, state ${j + 1}` : ''}`} />)}</div>
          <div className="vr-pager">
            <button type="button" className="vr-btn" onClick={() => set(i - 1)} disabled={i === 0}><Ico n="arrow-back" />Previous</button>
            <button type="button" className="vr-btn is-main" onClick={() => set(i + 1)} disabled={i === stops.length - 1}>Next stop<Ico n="chevron-right" /></button>
          </div>
        </div>
      </div>
    </div>
  )
}

/* ---------------------------------------------------------------- pit stops: each decision, ringed on the real screen */
export type Decision = { screen: string; n: number; title: string; text: string; from: string }
const BOXES = boxes as Record<string, { n: number; x: number; y: number; w: number; h: number }[]>
export function PitStops({ items }: { items: Decision[] }) {
  return (
    <div className="vr">
      <ol className="vr-grid vr-grid-2">
        {items.map((d, j) => (
          <li key={d.n} className="vr-card vr-pit">
            <div className="vr-pit-shot"><Phone src={d.screen} alt={`${d.title}, ringed on the ${d.screen} screen`} ring={BOXES[d.screen].find((b) => b.n === d.n)} /></div>
            <div className="vr-stack">
              <span className="vr-tag">Pit stop {j + 1}</span>
              <p className="vr-title">{d.title}</p>
              <p>{d.text}</p>
              <p className="vr-foot"><b>From</b>{d.from}</p>
            </div>
          </li>
        ))}
      </ol>
    </div>
  )
}

/* ---------------------------------------------------------------- outcome */
export function DemoPath({ steps }: { steps: { img: string; t: string }[] }) {
  return (
    <div className="vr">
      <ol className="vr-card vr-demo">{steps.map((s, j) => <li key={s.img}><Phone src={s.img} alt={s.t} /><p><b className="vr-n">{j + 1}</b>{s.t}</p></li>)}</ol>
    </div>
  )
}

/** The battery report: what is real in the prototype, what is simulated, what is not built. */
const KINDS = [['Built', 'check', 'Works in the prototype'], ['Simulated', 'schedule', 'Demo data or a message'], ['Not built', 'remove', 'Left for later']] as const
export function BatteryReport({ items }: { items: { tag: 'Built' | 'Simulated' | 'Not built'; t: string; p: string }[] }) {
  const key = (t: string) => t.split(' ')[0].toLowerCase()
  return (
    <div className="vr vr-stack-lg">
      <ul className="vr-grid vr-grid-3">
        {KINDS.map(([k, icon, note]) => {
          const n = items.filter((x) => x.tag === k).length
          return (
            <li key={k} className={`vr-card is-${key(k)}`}>
              <span className="vr-chip-ic"><Ico n={icon} /></span>
              <p className="vr-label">{k}</p>
              <p className="vr-big">{n}<small>of {items.length}</small></p>
              <div className="vr-bar"><i style={{ width: `${(n / items.length) * 100}%` }} /></div>
              <p className="vr-foot">{note}</p>
            </li>
          )
        })}
      </ul>
      <ul className="vr-grid vr-grid-2">
        {items.map((x) => (
          <li key={x.t} className="vr-card vr-card-sm">
            <span className={`vr-tag is-${key(x.tag)}`}>{x.tag}</span>
            <p className="vr-title">{x.t.replace(/\.$/, '')}</p>
            <p>{x.p}</p>
          </li>
        ))}
      </ul>
    </div>
  )
}

export function NextCharge({ items }: { items: [string, string][] }) {
  return (
    <div className="vr">
      <ol className="vr-grid vr-grid-3">{items.map(([t, p], j) => <li key={t} className="vr-card"><b className="vr-n">{j + 1}</b><p className="vr-title">{t.replace(/\.$/, '')}</p><p>{p}</p></li>)}</ol>
    </div>
  )
}

/** A phone capture sized for the shared ReviewTimeline's before / after canvas. */
export const Shot = ({ src, alt }: { src: string; alt: string }) => <div className="vr-shot"><img src={`${BASE}/${src}.webp`} alt={alt} loading="lazy" /></div>
