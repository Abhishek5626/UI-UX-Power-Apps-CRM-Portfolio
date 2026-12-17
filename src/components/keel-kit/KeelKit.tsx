import { useEffect, useRef, useState, type CSSProperties, type KeyboardEvent } from 'react'
import boxes from '../../pages/case-data/keel-boxes.json'
import './keel-kit.css'

/** Keel's case-study figures. Every screen is a real capture of portfolio-outreach/p3-prototype; boxes.json holds each
 *  data-wf part as % of its screen (tools/capture.mjs). Windows zoom with container units (cqw), so nothing is measured. */
type Box = { n: number; x: number; y: number; w: number; h: number }
export const BOXES = boxes as unknown as Record<string, Box[]>
export const SIZE: Record<string, [number, number]> = { 'verify-5': [1440, 900], home: [1440, 1108], risk: [1440, 1340], send: [1440, 1108], debt: [1440, 1180], accounts: [1440, 1180] }
const BASE = '/case-study-20'
const css = (o: Record<string, string | number>) => o as CSSProperties
const Ico = ({ n }: { n: string }) => <i className="kl-i" style={css({ '--i': `url(${BASE}/icons/${n}.svg)` })} aria-hidden="true" />
const box = (screen: string, n: number) => {
  const b = BOXES[screen]?.find((x) => x.n === n)
  if (!b) throw new Error(`No part ${n} on ${screen}`)
  return b
}

/** True once the element has been mostly in view, for one-time entrance motion. */
function useSeen<T extends Element>(threshold = 0.4) {
  const ref = useRef<T>(null)
  const [seen, setSeen] = useState(false)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setSeen(true); io.disconnect() } }, { threshold })
    io.observe(el)
    return () => io.disconnect()
  }, [threshold])
  return { ref, seen }
}

/** Stepper state shared by the stages: index, wrap-around, and arrow keys while the stage has focus. */
function useStep(count: number, start = 0) {
  const [i, setI] = useState(start)
  const go = (d: number) => setI((v) => (v + d + count) % count)
  const keys = (e: KeyboardEvent) => { if (e.key === 'ArrowRight') go(1); if (e.key === 'ArrowLeft') go(-1) }
  return { i, setI, go, keys }
}
const Arrows = ({ go, label }: { go: (d: number) => void; label: string }) => (
  <div className="kl-arrows">
    <button type="button" onClick={() => go(-1)} aria-label={`Previous ${label}`}><Ico n="arrow-left" /></button>
    <button type="button" onClick={() => go(1)} aria-label={`Next ${label}`}><Ico n="arrow-right" /></button>
  </div>
)
const Bar = ({ url }: { url: string }) => <div className="kl-bar" aria-hidden="true"><span /><span /><span /><em>{url}</em></div>

/** A real screen inside a 16:10 window, zoomed onto one part (n) or fitted to the width (n = 0). */
function Zoom({ screen, n, alt, url, fit }: { screen: string; n: number; alt: string; url?: string; fit?: boolean }) {
  const [W, H] = SIZE[screen], k = H / W, ih = 100 * k, FH = 62.5
  let s = 1, tx = 0, ty = 0, r = { x: 0, y: 0, w: 0, h: 0 }
  if (n) {
    const b = box(screen, n)
    r = { x: b.x, y: b.y * k, w: b.w, h: b.h * k }
    s = fit ? 1 : Math.max(1, Math.min(100 / (r.w * 1.18), FH / (r.h * 1.18), 2.6))
    tx = Math.min(0, Math.max(100 - 100 * s, 50 - (r.x + r.w / 2) * s))
    ty = Math.min(0, Math.max(FH - ih * s, FH / 2 - (r.y + r.h / 2) * s))
  }
  return (
    <div className="kl-win">
      {url ? <Bar url={url} /> : null}
      <div className="kl-view" role="img" aria-label={alt}>
        <div className="kl-layer" style={css({ height: `${ih}cqw`, transform: `translate(${tx}cqw, ${ty}cqw) scale(${s})`, '--s': s })}>
          <img src={`${BASE}/${screen}.webp`} alt="" loading="lazy" />
          {n ? <span className="kl-ring" style={css({ left: `${r.x}cqw`, top: `${r.y}cqw`, width: `${r.w}cqw`, height: `${r.h}cqw` })} /> : null}
        </div>
      </div>
    </div>
  )
}

/* ---------------------------------------------------------------- overview */
export function Cover({ rows }: { rows: [string, string][] }) {
  return (
    <figure className="kl kl-cover">
      <div className="kl-cover-page">
        <div><span className="kl-lbl">Annual report 2026</span><h4>Keel for Harbor Components</h4></div>
        <ol>{rows.map(([k, v]) => <li key={k}><span>{k}</span><span>{v}</span></li>)}</ol>
      </div>
      <Zoom screen="home" n={0} url="keel.app/home" alt="Keel Home: total cash, what needs Priya today, the tax reserve and the accounts wallet" />
    </figure>
  )
}

export type Figure = { v: string; k: string; tag?: string }
/** At a glance: each figure drawn as that many segments, filling in one by one. */
export function KeyFigures({ items }: { items: Figure[] }) {
  const { ref, seen } = useSeen<HTMLDivElement>()
  return (
    <div ref={ref} className={`kl kl-kf ${seen ? 'is-seen' : ''}`}>
      {items.map(({ v, k }, j) => (
        <div key={k} className="kl-kf-c" style={css({ '--d': `${j * 120}ms` })}>
          <b>{v}</b><p>{k}</p>
          <span className="kl-kf-seg" aria-hidden="true">{Array.from({ length: Math.min(+v || 0, 12) }, (_, m) => <i key={m} style={css({ '--m': m })} />)}</span>
        </div>
      ))}
    </div>
  )
}

/* ---------------------------------------------------------------- letter: eight things fold into one screen */
export const PILE: { t: string; s: string; i: string; at: [number, number, number]; warn?: boolean }[] = [
  { t: 'Bank portal', s: 'Operating account', i: 'building-bank', at: [3, 6, -5] },
  { t: 'Bank portal', s: 'Tax reserve', i: 'building-bank', at: [35, 2, 3] },
  { t: 'Bank portal', s: 'Euro account', i: 'building-bank', at: [67, 9, -2] },
  { t: 'Verification form', s: 'Bank 1 · owners, IDs, address', i: 'file-text', at: [6, 38, 4] },
  { t: 'Verification form', s: 'Bank 2 · the same, again', i: 'file-text', at: [37, 34, -3] },
  { t: 'Verification form', s: 'Bank 3 · and again', i: 'file-text', at: [66, 42, 5] },
  { t: '“Our bank details changed”', s: 'Email from a supplier', i: 'mail', at: [14, 70, -2], warn: true },
  { t: 'Debt tracker', s: 'A spreadsheet from March', i: 'coins', at: [54, 72, 3] },
]
export const KEEL_ROWS: [string, string, string, boolean?][] = [
  ['wallet', '$482,310.55', 'All four accounts, one balance'],
  ['shield-check', 'Verified once', 'Accepted by all three banks'],
  ['lock', 'Wire to Northline held', 'Bank details changed · call to confirm', true],
  ['coins', 'Debt-free by August 2029', 'Loans, lease and cards together'],
]
export function Pile() {
  const [on, setOn] = useState(false)
  const ref = useRef<HTMLElement>(null)
  const touched = useRef(false)
  useEffect(() => { // fold once, the first time it is mostly in view
    const el = ref.current
    if (!el) return
    let t = 0
    const io = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return
      t = window.setTimeout(() => { if (!touched.current) setOn(true) }, 1100)
      io.disconnect()
    }, { threshold: 0.6 })
    io.observe(el)
    return () => { io.disconnect(); clearTimeout(t) }
  }, [])
  const pick = (v: boolean) => { touched.current = true; setOn(v) }
  return (
    <figure ref={ref} className={`kl kl-pile ${on ? 'is-keel' : ''}`}>
      <div className="kl-seg" role="group" aria-label="Priya's week">
        <button type="button" aria-pressed={!on} onClick={() => pick(false)}>Without Keel</button>
        <button type="button" aria-pressed={on} onClick={() => pick(true)}>With Keel</button>
      </div>
      <div className="kl-pile-stage">
        {PILE.map((p, j) => (
          <div key={j} className={`kl-scrap ${p.warn ? 'is-warn' : ''}`} style={css({ '--x': `${p.at[0]}%`, '--y': `${p.at[1]}%`, '--r': `${p.at[2]}deg`, '--d': `${j * 40}ms` })} aria-hidden={on}>
            <Ico n={p.i} /><div><b>{p.t}</b><small>{p.s}</small></div>
          </div>
        ))}
        <div className="kl-keel" aria-hidden={!on}>
          <div className="kl-keel-h"><span className="kl-logo">K</span><b>Keel</b><small>Harbor Components</small></div>
          {KEEL_ROWS.map(([i, t, s, w], j) => <div key={t} className={`kl-keel-r ${w ? 'is-warn' : ''}`} style={css({ '--d': `${320 + j * 90}ms` })}><Ico n={i} /><div><b>{t}</b><small>{s}</small></div></div>)}
        </div>
      </div>
    </figure>
  )
}

/* ---------------------------------------------------------------- market review: drag between the reference and Keel */
export type Ref = { img: string; app: string; idea: string; screen: string; n: number }
export function References({ items }: { items: Ref[] }) {
  const { i, setI, go, keys } = useStep(items.length)
  const [p, setP] = useState(50)
  const r = items[i]
  const pick = (j: number) => { setI(j); setP(50) }
  return (
    <figure className="kl kl-refs" onKeyDown={keys}>
      <div className="kl-wipe" style={css({ '--p': `${p}%` })}>
        <div className="kl-wipe-keel"><Zoom key={i} screen={r.screen} n={r.n} fit alt={`What it became in Keel: ${r.idea}`} /></div>
        <div className="kl-wipe-ref"><img key={r.img} src={`${BASE}/refs/${r.img}.webp`} alt={`${r.app} reference screen, from Mobbin`} /></div>
        <span className="kl-chip is-dark kl-wipe-l">Mobbin · {r.app}</span>
        <span className="kl-chip is-green kl-wipe-r">In Keel</span>
        <span className="kl-wipe-h" aria-hidden="true"><i><Ico n="arrow-left" /><Ico n="arrow-right" /></i></span>
        <input type="range" min={0} max={100} value={p} onChange={(e) => setP(+e.target.value)} aria-label={`Drag to compare ${r.app} with Keel`} />
      </div>
      <aside className="kl-side">
        <span className="kl-lbl">Twelve references · drag the handle to compare</span>
        <ol className="kl-reflist">
          {items.map((x, j) => (
            <li key={x.img}><button type="button" aria-pressed={i === j} onClick={() => pick(j)}><span>{String(j + 1).padStart(2, '0')}</span>{x.app}</button></li>
          ))}
        </ol>
        <div key={i} className="kl-sidenote">
          <span className="kl-lbl">What Keel took from {r.app}</span>
          <p>{r.idea}</p>
          <Arrows go={(d) => { go(d); setP(50) }} label="reference" />
        </div>
      </aside>
    </figure>
  )
}

/* ---------------------------------------------------------------- operating review: one window, five questions */
export type Screen = { key: string; tab: string; q: string; a: string; alt: string }
const QICON: Record<string, string> = { home: 'wallet', risk: 'shield-check', send: 'send', debt: 'coins', accounts: 'file-text' }
export function Screens({ items }: { items: Screen[] }) {
  const { i, setI, keys } = useStep(items.length)
  return (
    <figure className="kl kl-screens" onKeyDown={keys}>
      <div className="kl-win kl-scroll" tabIndex={0} aria-label={`${items[i].alt}. Hover or focus to scroll the page.`}>
        <div className="kl-bar" aria-hidden="true"><span /><span /><span /><em>keel.app/{items[i].key}</em><small>Hover to scroll the page</small></div>
        <div className="kl-view">
          {items.map((s, j) => (
            <img key={s.key} className={i === j ? 'is-on' : undefined} src={`${BASE}/${s.key}.webp`} alt="" loading={j ? 'lazy' : undefined}
              style={css({ '--scroll': `${62.5 - (100 * SIZE[s.key][1]) / SIZE[s.key][0]}cqw` })} />
          ))}
        </div>
      </div>
      <ol className="kl-qlist" aria-label="The question each screen answers">
        {items.map((s, j) => (
          <li key={s.key} className={i === j ? 'is-on' : undefined}>
            <button type="button" aria-expanded={i === j} onClick={() => setI(j)}>
              <i className="kl-qi"><Ico n={QICON[s.key] ?? 'file-text'} /></i>
              <span><small>{String(j + 1).padStart(2, '0')} · {s.tab}</small>{s.q}</span>
            </button>
            <p>{s.a}</p>
          </li>
        ))}
      </ol>
    </figure>
  )
}

/* ---------------------------------------------------------------- verification: the nine steps, zoomed onto the form */
const V_FACTS: [string, string, string][] = [
  ['building-bank', 'One form, three banks', 'Answered once, sent to each bank at the end'],
  ['check', 'Saved as you go', 'Leave at any step and pick up there'],
  ['user', 'Owners fill their own part', 'Daniel gets a link for his details'],
  ['lock', 'Nothing sent early', 'Banks see it only after Review and submit'],
]
export function Verification({ steps }: { steps: string[] }) {
  const { i, setI, go, keys } = useStep(steps.length, 4)
  // frame the form only (part 12): the stepper beside it already plays the trail; tall enough for the longest step
  const fs = steps.map((_, j) => BOXES[`verify-${j + 1}`].find((b) => b.n === 12)!)
  const x0 = fs[0].x - 1.5, x1 = fs[0].x + fs[0].w + 1.5, y0 = fs[0].y - 2.4, y1 = Math.min(100, Math.max(...fs.map((b) => b.y + b.h)) + 2.4)
  const s = 100 / (x1 - x0)
  const last = steps.length - 1
  return (
    <figure className="kl kl-verify" tabIndex={0} onKeyDown={keys} aria-label="Verification, step by step. Use the arrow keys.">
      <div className="kl-vside">
        <ol>
          {steps.map((t, j) => (
            <li key={t} className={j < i ? 'is-done' : j === i ? 'is-now' : undefined}>
              <button type="button" onClick={() => setI(j)} aria-current={i === j ? 'step' : undefined}><span>{j < i || j === last ? <Ico n="check" /> : j + 1}</span>{t}</button>
            </li>
          ))}
        </ol>
      </div>
      <div className="kl-win">
        <Bar url="keel.app/verify" />
        <div className="kl-view" style={{ aspectRatio: `${(x1 - x0) * 1440} / ${(y1 - y0) * 900}` }}>
          {steps.map((t, j) => (
            <img key={t} className={i === j ? 'is-on' : undefined} src={`${BASE}/verify-${j + 1}.webp`} alt={i === j ? `Keel verification: ${t}` : ''}
              style={css({ width: `${100 * s}cqw`, transform: `translate(${-x0 * s}cqw, ${(-y0 * s * 900) / 1440}cqw)` })} loading={Math.abs(i - j) > 1 ? 'lazy' : undefined} />
          ))}
        </div>
      </div>
      <aside className="kl-vfacts">
        <div className="kl-vring" style={css({ '--p': (Math.min(i, last) / last) * 100 })}>
          <svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="27" pathLength={100} /><circle cx="32" cy="32" r="27" pathLength={100} /></svg>
          <div><b>{i < last ? `Step ${i + 1}` : 'Done'}</b><small>{i < last ? `of ${last}` : 'sent to the banks'}</small></div>
        </div>
        <ul>
          {V_FACTS.map(([ic, t, d]) => <li key={t}><i className="kl-qi"><Ico n={ic} /></i><span><b>{t}</b><small>{d}</small></span></li>)}
        </ul>
        <Arrows go={go} label="step" />
      </aside>
    </figure>
  )
}

/* ---------------------------------------------------------------- notes: one window that flies to each part */
export type Note = { screen: string; n: number; title: string; text: string; from: string; instead: string; alt: string }
export function Notes({ items }: { items: Note[] }) {
  const { i, setI, go, keys } = useStep(items.length)
  const d = items[i]
  return (
    <figure className="kl kl-notes" tabIndex={0} onKeyDown={keys} aria-label="Notes to the design. Use the arrow keys.">
      <Zoom screen={d.screen} n={d.n} alt={d.alt} url={`keel.app/${d.screen}`} />
      <div className="kl-notecard">
        <div className="kl-notenav">
          {items.map((x, j) => <button key={x.title} type="button" aria-pressed={i === j} aria-label={`Note ${j + 1}: ${x.title}`} onClick={() => setI(j)}>{j + 1}</button>)}
        </div>
        <div key={i} className="kl-notebody">
          <span className="kl-lbl">Note {i + 1} of {items.length}</span>
          <h4>{d.title}</h4>
          <p>{d.text}</p>
          <div className="kl-trail"><span className="kl-chip">From {d.from}</span><span className="kl-chip is-quiet">Instead of {d.instead.charAt(0).toLowerCase() + d.instead.slice(1)}</span></div>
        </div>
        <Arrows go={go} label="note" />
      </div>
    </figure>
  )
}

/* ---------------------------------------------------------------- risk: a payment that reacts to its score */
const CASES: { k: string; v: number }[] = [{ k: 'Usual supplier', v: 1.4 }, { k: 'Larger than usual', v: 2.7 }, { k: 'New bank details', v: 4.3 }]
const BANDS: { max: number; c: string; soft: string; state: string; say: string; icon: string }[] = [
  { max: 2, c: '#0B8752', soft: '#DDF4E8', state: 'Scheduled', say: 'Arrives today. Nothing for Priya to do.', icon: 'circle-check' },
  { max: 3.5, c: '#A2560F', soft: '#FFF1DE', state: 'Sent, and Priya is asked to look', say: 'Something is unusual, but not enough to stop it.', icon: 'alert-triangle' },
  { max: Infinity, c: '#B4442A', soft: '#FFE6DC', state: 'Held until someone checks', say: 'Call Northline on the number already on file.', icon: 'lock' },
]
export function PaymentRisk() {
  const [v, setV] = useState(4.3)
  const b = BANDS.find((x) => v < x.max)!
  const signals: [string, boolean][] = [['Known payee', true], ['Usual amount', v < 2], ['Same bank details', v < 3.5]]
  return (
    <figure className="kl kl-risk" style={css({ '--c': b.c, '--soft': b.soft, '--v': v / 5 })}>
      <div className="kl-pay">
        <div className="kl-pay-h"><span className="kl-av">NM</span><div><b>Wire to Northline Metals</b><small>Regular supplier · last paid Nov 30</small></div><strong>$48,200<sup>.00</sup></strong></div>
        <ul className="kl-sig">{signals.map(([t, ok]) => <li key={t} className={ok ? 'is-ok' : 'is-no'}><Ico n={ok ? 'check' : 'alert-triangle'} />{t}</li>)}</ul>
        <div key={b.state} className="kl-state" aria-live="polite"><Ico n={b.icon} /><div><b>{b.state}</b><small>{b.say}</small></div></div>
      </div>
      <div className="kl-dial">
        <div className="kl-dial-top"><span className="kl-lbl">Payment risk</span><b>{v.toFixed(1)}<small> / 5</small></b></div>
        <div className="kl-track">
          <input type="range" min={0} max={5} step={0.1} value={v} onChange={(e) => setV(+e.target.value)} aria-label="Payment risk score, 0 to 5" />
          <div className="kl-zones" aria-hidden="true"><span>Sends</span><span>Asks</span><span>Holds</span></div>
        </div>
        <span className="kl-lbl">Try a case</span>
        <div className="kl-cases">{CASES.map((c) => <button key={c.k} type="button" aria-pressed={Math.abs(v - c.v) < 0.05} onClick={() => setV(c.v)}>{c.k}</button>)}</div>
      </div>
    </figure>
  )
}

export type RiskFactor = { id: string; high?: boolean; risk: string; why: string; guard: string; screen: string; n: number }
export function RiskFactors({ items }: { items: RiskFactor[] }) {
  return (
    <div className="kl kl-rf">
      {items.map((r) => (
        <article key={r.id}>
          <Zoom screen={r.screen} n={r.n} alt={`The guard in Keel: ${r.guard}`} />
          <div className="kl-rf-b">
            <div className="kl-rf-h"><span className="kl-lbl">{r.id}</span><span className={`kl-lv ${r.high ? 'is-high' : ''}`}>{r.high ? 'High' : 'Medium'}</span></div>
            <h4>{r.risk}</h4><p>{r.why}</p>
            <p className="kl-guard"><Ico n="shield-check" />{r.guard}</p>
          </div>
        </article>
      ))}
    </div>
  )
}

/* ---------------------------------------------------------------- statement of changes: version history */
export type Change = { tag: string; icon: string; phase: string; said: string; did: string; before: string; full?: boolean; screen: string; n: number }
const PHASE_TONE = [['#DDF4E8', '#09683F'], ['#E6ECE9', '#0B2E24'], ['#FFEBDA', '#A2560F'], ['#BDF0D6', '#0B2E24']]
export function Changes({ items }: { items: Change[] }) {
  const { i, setI, go, keys } = useStep(items.length)
  const [view, setView] = useState<'before' | 'after'>('before')
  const held = useRef(false)
  useEffect(() => { // each round opens on the old design, then turns into what shipped
    setView('before')
    if (held.current) return
    const t = window.setTimeout(() => setView('after'), 1600)
    return () => clearTimeout(t)
  }, [i])
  const c = items[i]
  const pickView = (v: 'before' | 'after') => { held.current = true; setView(v) }
  const phases = [...new Set(items.map((x) => x.phase))]
  return (
    <figure className="kl kl-changes" onKeyDown={keys}>
      <div className="kl-rlist">
        {phases.map((ph, k) => (
          <section key={ph} style={css({ '--tone-bg': PHASE_TONE[k % PHASE_TONE.length][0], '--tone': PHASE_TONE[k % PHASE_TONE.length][1] })}>
            <h5>{ph}<span>{items.filter((x) => x.phase === ph).length === 1 ? '1 round' : `${items.filter((x) => x.phase === ph).length} rounds`}</span></h5>
            {items.map((x, j) => x.phase !== ph ? null : (
              <button key={x.tag} type="button" className="kl-rrow" aria-pressed={i === j} onClick={() => setI(j)}>
                <i><Ico n={x.icon} /></i>
                <span><b>{x.tag}</b><small>{i === j ? `Round ${j + 1} · viewing now` : `Round ${j + 1}`}</small></span>
              </button>
            ))}
          </section>
        ))}
      </div>
      <div key={i} className="kl-rpanel">
        <header>
          <div><span className="kl-lbl">Round {i + 1} of {items.length} · {c.phase}</span><h4>{c.tag}</h4></div>
          <Arrows go={go} label="round" />
        </header>
        <div className="kl-win kl-ver">
          <div className="kl-bar">
            <span /><span /><span /><em>Keel · round {i + 1}</em>
            <div className="kl-seg is-sm" role="group" aria-label="Version">
              <button type="button" aria-pressed={view === 'before'} onClick={() => pickView('before')}>Before</button>
              <button type="button" aria-pressed={view === 'after'} onClick={() => pickView('after')}>After</button>
            </div>
          </div>
          <div className={`kl-ver-stage is-${view}`}>
            <div className={`kl-before ${c.full ? 'is-full' : ''}`}><div className="kl-view"><img src={`${BASE}/before/${c.before}.webp`} alt={`Keel before round ${i + 1}`} /></div></div>
            <div className="kl-after"><Zoom screen={c.screen} n={c.n} alt={`After round ${i + 1}: ${c.did}`} /></div>
          </div>
        </div>
        <dl>
          <div><dt>Feedback</dt><dd><blockquote>“{c.said}”</blockquote></dd></div>
          <div><dt>What changed</dt><dd>{c.did}</dd></div>
        </dl>
      </div>
    </figure>
  )
}

/* ---------------------------------------------------------------- appendix: the token sheet */
const hex = (h: string) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
const lum = (h: string) => { const [r, g, b] = hex(h); return 0.2126 * r + 0.7152 * g + 0.0722 * b }
const ratio = (a: string, b: string) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05) }
const rgb = (h: string) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16)).join(' ')
type Role = [name: string, v: string, use: string, on: string]
/** Bento of colour roles; each tile's "Aa" chip is the colour that goes on it. */
export const TILES: Role[] = [
  ['Green', '#0B8752', 'The one action colour', '#FFFFFF'],
  ['Green soft', '#DDF4E8', 'Active states, good news', '#09683F'],
  ['Mint', '#BDF0D6', 'The bright tax card', '#0B2E24'],
  ['Warn', '#A2560F', 'Held payments only', '#FFFFFF'],
  ['Warn soft', '#FFEBDA', 'Behind warnings', '#A2560F'],
  ['Ink', '#0B2E24', 'Headings, numbers, dark buttons', '#FFFFFF'],
  ['Ink 2', '#44574F', 'Secondary text', '#FFFFFF'],
  ['Ink 3', '#66756E', 'Labels and hints', '#FFFFFF'],
  ['Page', '#FFFFFF', 'Every screen', '#0B2E24'],
  ['Card', '#F5F2EC', 'Warm cards and rows', '#0B2E24'],
  ['Card 2', '#ECE8E0', 'Lines and pressed rows', '#0B2E24'],
]
export const TYPE: [string, number, number, number, boolean?][] = [
  ['Display', 64, 70, 400], ['Balance', 44, 50, 400], ['Bright card', 30, 34, 400, true], ['Number', 32, 38, 400],
  ['Page title', 26, 34, 400], ['Card title', 20, 26, 500], ['Body', 14, 20, 400], ['Small', 12, 16, 400],
]
export const SHAPES: [string, number, string][] = [['Small', 10, 'Inputs, small buttons'], ['Medium', 12, 'Icon tiles'], ['Large', 16, 'Rows inside cards'], ['Card', 22, 'Every card'], ['Full', 999, 'Pills and chips']]
export const SPACE = [4, 6, 8, 10, 12, 16, 20]
const slug = (s: string) => s.toLowerCase().replace(/ /g, '-')

export function Tokens() {
  const [tab, setTab] = useState(0)
  const [sel, setSel] = useState(0)
  const [copied, setCopied] = useState(false)
  const [name, v, use, on] = TILES[sel]
  const cr = ratio(v, on)
  return (
    <div className="kl kl-m3">
      <div className="kl-m3-tabs" role="tablist" aria-label="Token groups">
        {['Colour roles', 'Type scale', 'Shape and space'].map((t, j) => <button key={t} type="button" role="tab" aria-selected={tab === j} onClick={() => setTab(j)}>{t}</button>)}
      </div>
      {tab === 0 ? (
        <div className="kl-m3-panel" role="tabpanel">
          <div className="kl-roles">
            {TILES.map(([n, bg, u, fg], j) => (
              <button key={n} type="button" aria-pressed={sel === j} style={css({ '--bg': bg, '--fg': fg })} onClick={() => { setSel(j); setCopied(false) }}>
                <b>{n}</b>
                {j === 0 ? <small>{u}</small> : null}
                <span><em>{bg}</em><i>Aa</i></span>
              </button>
            ))}
          </div>
          <div key={name + v} className="kl-role-info">
            <i style={css({ '--bg': v, '--fg': on })}>Aa</i>
            <div><b>{name}</b><small>keel.color.{slug(name)} · {use}</small></div>
            <dl>
              <div><dt>Hex</dt><dd>{v}</dd></div>
              <div><dt>RGB</dt><dd>{rgb(v)}</dd></div>
              <div><dt>Contrast</dt><dd><Ico n={cr >= 4.5 ? 'circle-check' : 'alert-triangle'} />{cr.toFixed(1)} : 1 {cr >= 4.5 ? 'AA' : 'large text'}</dd></div>
            </dl>
            <button type="button" className="kl-m3-copy" onClick={() => navigator.clipboard?.writeText(v).then(() => setCopied(true), () => {})}>{copied ? 'Copied' : 'Copy hex'}</button>
          </div>
        </div>
      ) : tab === 1 ? (
        <div className="kl-m3-panel kl-tscale" role="tabpanel">
          {TYPE.map(([n, fs, lh, w, serif]) => (
            <div key={n} className={fs >= 30 ? 'is-big' : undefined}>
              <small>keel.type.{slug(n)}</small>
              <p className={serif ? 'is-serif' : undefined} style={css({ '--fs': fs, fontWeight: w })}>{n}</p>
              <span><em>{fs}</em>{lh} line · {serif ? 'Instrument Serif' : `Geist ${w}`}</span>
            </div>
          ))}
        </div>
      ) : (
        <div className="kl-m3-panel kl-shapes" role="tabpanel">
          <div className="kl-shape-row">
            {SHAPES.map(([n, r, u]) => (
              <div key={n}><i style={css({ borderRadius: r === 999 ? 999 : r * 1.6 })} /><b>{n}</b><small>{r === 999 ? 'Full' : `${r}px`} · {u}</small></div>
            ))}
          </div>
          <div className="kl-space-row">
            <span className="kl-lbl">Spacing · gaps inside and between cards</span>
            <div>{SPACE.map((s) => <div key={s}><i style={css({ width: s * 3, height: s * 3 })} /><small>{s}</small></div>)}</div>
          </div>
        </div>
      )}
    </div>
  )
}

/* ---------------------------------------------------------------- outlook */
export type Target = { v: number; unit: string; k: string; how: string; icon: string }
export function Targets({ items }: { items: Target[] }) {
  const { ref, seen } = useSeen<HTMLDivElement>()
  return (
    <div ref={ref} className={`kl kl-targets ${seen ? 'is-seen' : ''}`}>
      {items.map((t) => (
        <article key={t.k}>
          <div className="kl-tg-top">
            <svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="27" /><circle cx="32" cy="32" r="27" pathLength={100} style={css({ '--to': t.unit === '%' ? 100 - t.v : 100 })} /></svg>
            <Ico n={t.icon} />
            <span className="kl-chip is-green">Target</span>
          </div>
          <b>{t.v}<small>{t.unit}</small></b>
          <p>{t.k}</p>
          <div className="kl-tg-how"><span className="kl-lbl">How a pilot would check it</span>{t.how}</div>
        </article>
      ))}
    </div>
  )
}

export function DemoPath({ steps }: { steps: { screen: string; t: string }[] }) {
  return (
    <ol className="kl kl-demo">
      {steps.map((s, j) => (
        <li key={s.t}>
          <Zoom screen={s.screen} n={0} alt={s.t} />
          <span><b>{j + 1}</b>{s.t}</span>
        </li>
      ))}
    </ol>
  )
}

export function Limits({ lead, items }: { lead: string; items: { icon: string; t: string; p: string; tag: string }[] }) {
  return (
    <div className="kl kl-limits">
      <p className="kl-lim-lead"><span className="kl-lbl">Read with care</span>{lead}</p>
      <ul>{items.map((x) => (
        <li key={x.t}><span className="kl-lim-i"><Ico n={x.icon} /></span><div><b>{x.t}</b><p>{x.p}</p></div><span className="kl-chip is-warn">{x.tag}</span></li>
      ))}</ul>
    </div>
  )
}

export function Tests({ items }: { items: [string, string][] }) {
  const { ref, seen } = useSeen<HTMLOListElement>()
  return (
    <ol ref={ref} className={`kl kl-tests ${seen ? 'is-seen' : ''}`}>
      <li className="kl-ruler" aria-hidden="true">{Array.from({ length: 61 }, (_, m) => <i key={m} className={m % 20 === 0 && m < 60 ? 'is-mark' : undefined} style={css({ '--m': m })} />)}</li>
      {items.map(([t, p], j) => (
        <li key={t} style={css({ '--d': `${300 + j * 150}ms` })}><span>Test {j + 1}</span><b>{t}</b><p>{p}</p></li>
      ))}
    </ol>
  )
}
