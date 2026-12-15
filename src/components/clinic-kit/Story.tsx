import { useState, type ReactNode } from 'react'
import { useInter } from '../case-kit/LiveSystem.tsx'
import type { Box, Ref, Screen } from '../case-kit/types.ts'
import { ICONS } from './icons.ts'
import SHEETS from './sheets.json'
import type { Moment, Visit } from './ClinicKit.tsx'
import './story.css'

/** The four story pieces the user chose from three versions each: pick sheets (Spotlight), parts (Spotlight),
 *  Daniel's morning (Clock) and the review rounds (Timeline). */

const Ico = ({ n, s = 16 }: { n: string; s?: number }) => (
  <svg className="cl-i" width={s} height={s} viewBox="0 0 256 256" fill="currentColor" aria-hidden="true" dangerouslySetInnerHTML={{ __html: ICONS[n] ?? '' }} />
)
const Fig = ({ children }: { children: ReactNode }) => {
  useInter(['Plus Jakarta Sans', 'DM Sans'])
  return <figure className="cl cv">{children}</figure>
}
const Seg = ({ items, value, onPick, label }: { items: string[]; value: number; onPick: (i: number) => void; label: string }) => (
  <div className="cv-seg" role="tablist" aria-label={label}>
    {items.map((t, i) => <button key={t} type="button" role="tab" aria-selected={value === i} onClick={() => onPick(i)}>{t}</button>)}
  </div>
)

/* =================== Pick sheets: one reference in the spotlight, the sheet beside it =================== */
type Sheet = { n: string; app: string; id: string; take: string; w: number; h: number }
const SHEET = SHEETS as Record<string, Sheet[]>
const TABS = Object.keys(SHEET)

export function PickSheets({ base, picks }: { base: string; picks: Record<string, string> }) {
  const [t, setT] = useState(0)
  const [sel, setSel] = useState<Record<number, number>>({})
  const rows = SHEET[TABS[t]]
  const s = sel[t] ?? Math.max(0, rows.findIndex((r) => picks[r.n]))
  const img = (r: Sheet) => <img src={`${base}/sheet/${r.id}.webp`} width={r.w} height={r.h} alt={`${r.n} ${r.app}: ${r.take}`} loading="lazy" />
  return (
    <Fig>
      <div className="ps1">
        <Seg items={TABS} value={t} onPick={setT} label="Screen" />
        <div className="ps1-body">
          <div className="ps1-stage">
            {img(rows[s])}
            <div className="ps1-cap">
              <p className="ps1-title"><span className="cv-num">{rows[s].n}</span>{rows[s].app}{picks[rows[s].n] ? <em className="cv-picked"><Ico n="check" s={12} />Picked</em> : null}</p>
              <p className="ps1-take">{rows[s].take}</p>
              {picks[rows[s].n] ? <p className="ps1-why">{picks[rows[s].n]}</p> : null}
            </div>
          </div>
          <ol className="ps1-list" aria-label={`${TABS[t]} references`}>
            {rows.map((r, i) => (
              <li key={r.n}>
                <button type="button" aria-pressed={s === i} onClick={() => setSel({ ...sel, [t]: i })}>
                  {img(r)}
                  <span><b>{r.n} · {r.app}</b><small>{r.take}</small></span>
                  {picks[r.n] ? <i className="cv-dot" aria-label="Picked" /> : null}
                </button>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </Fig>
  )
}

/* =================== Every part has a reason: the screen dims except the chosen part =================== */
type Part = { n: number; x: number; y: number; w: number; h: number; ref: string; what: string; from: string; why: string }
const partsOf = (s: Screen): Part[] =>
  [...new Set(s.boxes.map((b) => b.n))].sort((a, b) => a - b).map((n) => {
    const bs = s.boxes.filter((b) => b.n === n), note = s.notes.find((x) => x.n === n)!
    const x = Math.min(...bs.map((b) => b.x)), y = Math.min(...bs.map((b) => b.y))
    return { n, x, y, w: Math.max(...bs.map((b) => b.x + b.w)) - x, h: Math.max(...bs.map((b) => b.y + b.h)) - y, ref: (bs[0] as Box).ref, what: note.what, from: note.from, why: note.why }
  })

export function Parts({ screens, refs, base }: { screens: Screen[]; refs: Ref[]; base: string }) {
  const [si, setSi] = useState(0)
  const [n, setN] = useState(1)
  const s = screens[si]
  const parts = partsOf(s)
  const p = parts.find((x) => x.n === n) ?? parts[0]
  const ref = refs.find((r) => r.id === p.ref)
  const phone = s.frame[0] < 600
  return (
    <Fig>
      <div className="pi1">
        <Seg items={screens.map((x) => x.label)} value={si} onPick={(k) => { setSi(k); setN(1) }} label="Screen" />
        <div className={`pi1-body ${phone ? 'is-phone' : ''}`}>
          <div className={`pi-shot ${phone ? 'is-phone' : ''}`} style={{ aspectRatio: `${s.frame[0]} / ${s.frame[1]}` }}>
            <img src={s.design} alt={s.label} loading="lazy" />
            <span className="pi1-hole" style={{ left: `${p.x}%`, top: `${p.y}%`, width: `${p.w}%`, height: `${p.h}%` }} />
            {/* Pins sit on the left edge at mid-height, so parts that start on the same row don't stack. */}
            {parts.map((q) => (
              <button key={q.n} type="button" className="pi1-dot" aria-pressed={q.n === p.n} aria-label={`Part ${q.n}: ${q.what}`}
                style={{ left: `${q.x + 1.2}%`, top: `${q.y + q.h / 2}%` }} onClick={() => setN(q.n)}>{q.n}</button>
            ))}
          </div>
          <div className="pi1-info" aria-live="polite">
            <p className="cv-kick">Part {p.n} of {parts.length}</p>
            <h4>{p.what}</h4>
            <p className="pi-why">{p.why}</p>
            <div className="pi1-from">
              {ref ? <img className="pi-ref" src={`${base}/refs/${ref.id}.webp`} alt={`Reference from ${ref.app}`} loading="lazy" /> : null}
              <span><small>Reference</small>{p.from}</span>
            </div>
          </div>
        </div>
      </div>
    </Fig>
  )
}

/* =================== Daniel's morning: a clock and five steps =================== */
const Face = ({ t }: { t: string }) => {
  const [h, m] = t.split(':').map(Number)
  return (
    <svg className="cv-face" width={84} height={84} viewBox="0 0 100 100" aria-hidden="true">
      <circle cx="50" cy="50" r="46" />
      {Array.from({ length: 12 }, (_, k) => <circle key={k} className="cv-tick" cx="50" cy="10" r={k % 3 ? 1.2 : 2.2} transform={`rotate(${k * 30} 50 50)`} />)}
      <line className="cv-hh" x1="50" y1="50" x2="50" y2="29" style={{ transform: `rotate(${((h % 12) + m / 60) * 30}deg)` }} />
      <line className="cv-mh" x1="50" y1="50" x2="50" y2="17" style={{ transform: `rotate(${m * 6}deg)` }} />
      <circle cx="50" cy="50" r="3.5" className="cv-hub" />
    </svg>
  )
}

export function Morning({ moments, base }: { moments: Moment[]; base: string }) {
  const [i, setI] = useState(0)
  const m = moments[i]
  return (
    <Fig>
      <div className="mo2">
        <div className="mo2-head">
          <Face t={m.t} />
          <div>
            <p className="mo2-time">{m.t}<small>AM</small></p>
            <p className="mo2-title">{m.title}</p>
          </div>
          <p className="mo2-text">{m.text}</p>
        </div>
        <div className="mo2-seg" role="tablist" aria-label="Time">
          {moments.map((x, j) => (
            <button key={x.t} type="button" role="tab" aria-selected={i === j} data-past={j < i || undefined} onClick={() => setI(j)}><i /><span>{x.t}</span></button>
          ))}
        </div>
        <div className="mo-shot">
          {moments.map((x, j) => <img key={x.img} src={`${base}/${x.img}.webp`} alt={j === i ? x.alt : ''} aria-hidden={j !== i} data-on={j === i || undefined} loading="lazy" />)}
        </div>
      </div>
    </Fig>
  )
}

/* =================== Review rounds: a timeline and one note at a time =================== */
export function Rounds({ visits }: { visits: Visit[] }) {
  const [i, setI] = useState(0)
  const [side, setSide] = useState(1)
  const v = visits[i]
  const go = (k: number) => { setI(k); setSide(1) }
  return (
    <Fig>
      <div className="no1">
        <ol className="no1-line">
          {visits.map((x, k) => (
            <li key={x.title}><button type="button" aria-current={i === k ? 'step' : undefined} data-past={k < i || undefined} onClick={() => go(k)}><i /><span><small>Round {k + 1}</small>{x.title}</span></button></li>
          ))}
        </ol>
        <article className="no1-card" aria-live="polite">
          <p className="cv-kick">Round {i + 1} of {visits.length}</p>
          <blockquote className="no-quote">{v.feedback}</blockquote>
          <div className="no-pair">
            <div><p className="cv-kick">What I showed</p><p>{v.showed}</p></div>
            <div><p className="cv-kick">What changed</p><p>{v.changed}</p></div>
          </div>
          {v.before ? <Seg items={['Before', 'After']} value={side} onPick={setSide} label="Before or after" /> : null}
          <div className="no-img">{side === 0 && v.before ? v.before : v.after}</div>
        </article>
      </div>
    </Fig>
  )
}

/* =================== Outcome: the demo path, and quiet note cards =================== */
export function DemoPath({ steps, base, more, href }: { steps: { img: string; alt: string; title: string; text: string }[]; base: string; more: string[]; href: string }) {
  const [i, setI] = useState(0)
  return (
    <Fig>
      <div className="dp">
        <ol className="dp-steps">
          {steps.map((s, j) => (
            <li key={s.img}>
              <button type="button" aria-pressed={i === j} onClick={() => setI(j)} onMouseEnter={() => setI(j)} onFocus={() => setI(j)}>
                <span className="dp-n">{j + 1}</span>
                <span><b>{s.title}</b><small>{s.text}</small></span>
              </button>
            </li>
          ))}
        </ol>
        <a className="dp-shot" href={href} target="_blank" rel="noreferrer" aria-label="Open the live prototype">
          {steps.map((s, j) => <img key={s.img} src={`${base}/${s.img}.webp`} alt={j === i ? s.alt : ''} aria-hidden={j !== i} data-on={j === i || undefined} loading="lazy" />)}
          <span className="dp-open">Open the prototype <Ico n="arrow-right" s={14} /></span>
        </a>
        <p className="dp-more"><span>Also clickable</span>{more.map((x) => <em key={x}>{x}</em>)}</p>
      </div>
    </Fig>
  )
}

export function NoteCards({ items, kicker }: { items: [string, string][]; kicker: string }) {
  return (
    <Fig>
      <ol className="nc">
        {items.map(([h, p], i) => (
          <li key={h} style={{ ['--i' as string]: i }}>
            <span className="nc-k">{kicker} {String(i + 1).padStart(2, '0')}</span>
            <h4>{h}</h4>
            <p>{p}</p>
          </li>
        ))}
      </ol>
    </Fig>
  )
}
