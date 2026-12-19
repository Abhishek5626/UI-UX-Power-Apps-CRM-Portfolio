import { useState, type CSSProperties, type ReactNode } from 'react'
import { useInter } from '../case-kit/LiveSystem.tsx'
import type { Tokens } from '../case-kit/types.ts'
import { ICONS } from './icons.ts'
import './clinic-kit.css'

/** Clinic Copilot's own case-study pieces. Each one borrows a clinic object (a fax, a wall clock, a patient chart, an eye
 *  chart, a lab report, a vitals monitor) so this case study shares no figure types with the other projects. */

const useFonts = () => useInter(['Plus Jakarta Sans', 'DM Sans'])
const Ico = ({ n, s = 16 }: { n: string; s?: number }) => (
  <svg className="cl-i" width={s} height={s} viewBox="0 0 256 256" fill="currentColor" aria-hidden="true" dangerouslySetInnerHTML={{ __html: ICONS[n] ?? '' }} />
)

// WCAG relative luminance and contrast ratio
const lum = (hex: string) => {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
}
export const contrast = (a: string, b: string) => {
  const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p)
  return (x + 0.05) / (y + 0.05)
}
const hexOf = (t: Tokens, name: string) => t.colors.flatMap((g) => g.items).find((i) => i.name === name)?.hex ?? '#000000'

/* ---------- 1. The fax arrives: hover a line to see what Copilot read ---------- */
const FAX = [
  { k: 'Patient', fax: 'Daniel Reyes', read: 'Daniel Reyes', sure: 99 },
  { k: 'DOB', fax: '06 / 11 / 1984', read: 'Jun 11, 1984', sure: 97 },
  { k: 'Phone', fax: '(555) 014-229?', read: '(555) 014-2290 or 2296', sure: 58, ask: 'The last digit is smudged. Is it a 0 or a 6?' },
  { k: 'Insurer', fax: 'Blue Cross PPO', read: 'Blue Cross PPO', sure: 98 },
  { k: 'Member ID', fax: 'BCX 44?-21-907', read: 'BCX 448 or 443-21-907', sure: 61, ask: 'The third digit could be an 8 or a 3.' },
  { k: 'Reason', fax: 'R knee pain p fall 3/52. X-ray NAD.', read: 'Right knee pain after a fall 3 weeks ago, X-ray normal', sure: 93 },
  { k: 'ICD-10', fax: 'M25.561', read: 'M25.561 · pain in right knee', sure: 96 },
  { k: 'Referring', fax: 'Dr Ana Liu · NPI 1609 223 481', read: 'Dr. Ana Liu · NPI 1609223481', sure: 95 },
]
const smudge = (s: string) => s.split('?').flatMap((part, i) => (i ? [<em key={i}>?</em>, part] : [part]))

export function FaxIn() {
  useFonts()
  const [i, setI] = useState(4)
  const f = FAX[i]
  return (
    <figure className="cl cl-faxin">
      <div className="cl-paper" aria-label="A faxed referral. Pick a line to see what Copilot read.">
        <p className="cl-fx-top">DEC-14-2026 08:41 · FROM: RIVERSIDE FAMILY MED · P.1/2</p>
        <p className="cl-fx-h">RIVERSIDE FAMILY MEDICINE</p>
        <p className="cl-fx-sub">REFERRAL · PHYSIOTHERAPY</p>
        <div className="cl-fx-rows">
          {FAX.map((r, j) => (
            <button key={r.k} type="button" className={r.ask ? 'is-unsure' : undefined} aria-pressed={i === j} onMouseEnter={() => setI(j)} onFocus={() => setI(j)} onClick={() => setI(j)}>
              <span>{r.k}</span>
              <b>{smudge(r.fax)}</b>
            </button>
          ))}
        </div>
      </div>
      <div className="cl-readout" aria-live="polite">
        <p className="cl-kicker"><Ico n="sparkles" />What Copilot read</p>
        <p className="cl-ro-k">{f.k}</p>
        <p className="cl-ro-v">{f.read}</p>
        <div className="cl-meter" style={{ '--v': `${f.sure}%` } as CSSProperties} data-low={f.ask ? '' : undefined}><span /></div>
        <p className="cl-ro-sure">{f.sure}% sure</p>
        <p className={`cl-ro-say ${f.ask ? 'is-ask' : ''}`}>
          <Ico n={f.ask ? 'circle-alert' : 'circle-check'} />
          {f.ask ? `Asks Maya: ${f.ask}` : 'Sure enough to fill in. Maya can still change it.'}
        </p>
        <p className="cl-note">Pick any line on the fax. The confidence values are designed for the concept, not produced by a real model.</p>
      </div>
    </figure>
  )
}

/* ---------- 2. Daniel's morning: drag the clock from 8:42 to 9:05 ---------- */
export type Moment = { t: string; title: string; text: string; img: string; alt: string }
/* ---------- 5. Treatment options: three directions, one prescribed ---------- */
export type Option = { name: string; idea: string; good: string; bad: string; chosen?: boolean }
export function TreatmentOptions({ items }: { items: Option[] }) {
  useFonts()
  return (
    <figure className="cl cl-rx">
      {items.map((o, k) => (
        <article key={o.name} className={o.chosen ? 'is-chosen' : undefined}>
          <p className="cl-rx-head"><span className="cl-rx-mark">℞</span>Option {String.fromCharCode(65 + k)}</p>
          <h4>{o.name}</h4>
          <p className="cl-rx-idea">{o.idea}</p>
          <dl>
            <dt>Benefit</dt><dd>{o.good}</dd>
            <dt>Risk</dt><dd>{o.bad}</dd>
          </dl>
          {o.chosen ? <p className="cl-stamp">Prescribed</p> : <p className="cl-rx-no">Not prescribed</p>}
        </article>
      ))}
    </figure>
  )
}

/* ---------- 6. Chart notes: every review round as a progress note ---------- */
export type Visit = { title: string; showed: string; feedback: string; changed: string; before?: ReactNode; after: ReactNode }
/* ---------- 7. Eye chart: every text colour on its surface, read like a Snellen chart ---------- */
const LETTERS = ['E', 'F P', 'T O Z', 'L P E D', 'P E C F D', 'E D F C Z P', 'F E L O P Z D']
export function EyeChart({ tokens }: { tokens: Tokens }) {
  useFonts()
  const c = (n: string) => hexOf(tokens, n)
  const rows = [
    ['Name and titles', c('text/primary'), c('surface/page'), 'text/primary on page'],
    ['Body and labels', c('text/secondary'), c('surface/card'), 'text/secondary on card'],
    ['Hints and times', c('text/tertiary'), c('surface/page'), 'text/tertiary on page'],
    ['Primary button', '#FFFFFF', c('accent/default'), 'white on accent'],
    ['Needs a check', c('status/needs-review/fg'), c('status/needs-review/bg'), 'needs-review fg on bg'],
    ['Booked', c('status/success/fg'), c('status/success/bg'), 'success fg on bg'],
    ['For dots, never text', c('accent/muted'), c('surface/card'), 'accent/muted on card'],
  ]
  return (
    <figure className="cl cl-eye">
      <div className="cl-eye-chart">
        {rows.map(([use, fg, bg, pair], k) => {
          const r = contrast(fg, bg), ok = r >= 4.5
          return (
            <div key={pair} className="cl-eye-row" style={{ background: bg }}>
              <span className="cl-eye-l" style={{ color: fg, fontSize: `${46 - k * 5}px` }} aria-hidden="true">{LETTERS[k]}</span>
              <span className="cl-eye-meta"><b>{use}</b><small>{pair}</small></span>
              <span className={`cl-eye-r ${ok ? 'ok' : 'low'}`}>{r.toFixed(1)}:1<i>{ok ? 'AA' : 'Fails'}</i></span>
            </div>
          )
        })}
      </div>
      <p className="cl-note">Letters shrink row by row, like an eye chart. Ratios are calculated from the real tokens. The last row fails, which is why that colour is only used for dots and lines.</p>
    </figure>
  )
}

/* ---------- 8. Lab report: the design tokens as test results with reference ranges ---------- */
export function LabReport({ tokens }: { tokens: Tokens }) {
  useFonts()
  const [copied, setCopied] = useState('')
  const card = hexOf(tokens, 'surface/card')
  const copy = (hex: string) => { navigator.clipboard?.writeText(hex); setCopied(hex); setTimeout(() => setCopied(''), 1400) }
  const colours = tokens.colors.flatMap((g) => g.items).filter((i) => /^text\/|status\/.*\/fg|accent\/default/.test(i.name))
  const sizes: [string, number, number][] = [
    ['Body text', 14, 12], ['Patient summary', 15, 14], ['Field height', 40, 32], ['Time slot (phone)', 56, 44], ['Day button (phone)', 84, 44]]
  return (
    <figure className="cl cl-res">
      <div className="cl-res-type">
        <div style={{ fontFamily: 'var(--cl-display)' }}><p className="cl-res-k">Titles</p><b>Aa</b><p className="cl-res-font">Plus Jakarta Sans</p><p className="cl-res-sample">Daniel Reyes · Knee physio</p></div>
        <div style={{ fontFamily: 'var(--cl-body)' }}><p className="cl-res-k">Text</p><b>Aa</b><p className="cl-res-font">DM Sans</p><p className="cl-res-sample">Referred for 6 sessions. Prefers mornings.</p></div>
      </div>
      <p className="cl-res-k">Colour · contrast on the surface it sits on · click to copy</p>
      <ul className="cl-res-sw">
        {colours.map((i) => {
          const accent = i.name === 'accent/default'
          const bg = accent ? i.hex : i.name.includes('status') ? hexOf(tokens, i.name.replace('/fg', '/bg')) : card
          const fg = accent ? '#FFFFFF' : i.hex
          const r = contrast(fg, bg)
          return (
            <li key={i.name}>
              <button type="button" onClick={() => copy(i.hex)} aria-label={`Copy ${i.hex}, ${i.name}, ${r.toFixed(1)} to 1`}>
                <span className="cl-res-chip" style={{ background: bg, color: fg }}><b>Aa</b>{accent ? 'Send link' : i.name.split('/')[1].replace('-', ' ')}</span>
                <span className="cl-res-meta">
                  <small>{i.name}</small>
                  <span className="cl-res-row"><strong>{r.toFixed(1)}<em>:1</em></strong><i className={r >= 4.5 ? 'ok' : 'low'}>{r >= 4.5 ? 'AA' : 'Low'}</i></span>
                  <span className="cl-res-bar" style={{ ['--w' as string]: `${Math.min(r / 21, 1) * 100}%` }} />
                  <code>{copied === i.hex ? 'Copied' : i.hex}</code>
                </span>
              </button>
            </li>
          )
        })}
      </ul>
      <div className="cl-res-two">
        <div>
          <p className="cl-res-k">Size · against the minimum</p>
          <ul className="cl-res-size">
            {sizes.map(([t, v, min]) => (
              <li key={t}>
                <span>{t}</span><b>{v} px</b>
                {/* scale: 100 px fills the track; the tick marks the minimum */}
                <span className="cl-res-track"><i style={{ width: `${v}%` }} /><u style={{ left: `${min}%` }} title={`Minimum ${min} px`} /></span>
                <small>min {min}</small>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <p className="cl-res-k">Corners</p>
          <ul className="cl-res-rad">
            {tokens.radius.map((r) => <li key={r.name}><i style={{ borderRadius: Math.min(r.px, 28) }} /><span>{r.name}<small>{r.px === 999 ? 'pill' : `${r.px} px`}</small></span></li>)}
          </ul>
        </div>
      </div>
    </figure>
  )
}

/* ---------- 9. Mini front desk: the components, wired together as one small scene ---------- */
export function MiniDesk() {
  useFonts()
  const [phone, setPhone] = useState('')
  const [member, setMember] = useState('')
  const [sent, setSent] = useState(false)
  const ready = !!(phone && member)
  const reset = () => { setPhone(''); setMember(''); setSent(false) }
  // Review 16 Dec (twice): the field is shown as the fax shows it, the smudged digit is a slot, and the two readings are
  // the only buttons beside it, so "fill the smudge" reads at a glance. Filters dropped: they added a step nobody needed here.
  const left = 2 - +!!phone - +!!member
  const slot = (k: 'Phone' | 'Member ID', [pre, post]: [string, string], opts: string[], v: string, set: (s: string) => void) => (
    <li className={`cl-md-check ${v ? 'is-done' : ''}`}>
      <span className="cl-md-k">{k}</span>
      <div className="cl-md-l">
        <p className="cl-md-fax" aria-label={`${k}: ${pre}${v || 'smudged digit'}${post}`}>
          {pre}<span className="cl-md-slot">{v || '?'}</span>{post}
        </p>
        <small>{v ? 'Checked by a person' : FAX.find((x) => x.k === k)!.ask}</small>
      </div>
      {v && !sent ? <button type="button" className="cl-md-ch" onClick={() => set('')}>Change</button>
        : v ? <span className="cl-md-ok"><Ico n="check" /></span>
        : <div role="radiogroup" aria-label={`${k}, smudged digit`}>{opts.map((o) => <button key={o} type="button" role="radio" aria-checked={false} onClick={() => set(o)}>{o}</button>)}</div>}
    </li>
  )
  return (
    <figure className="cl cl-desk one">
      <div className="cl-desk-row">
        <span className="cl-av">DR</span><span><b>Daniel Reyes</b><small>Knee physio · <span style={{ whiteSpace: 'nowrap' }}>Dr. Ana Liu</span></small></span>
        <span className={`cl-pill ${sent ? 'run' : 'rev'}`}><Ico n={sent ? 'send' : 'circle-alert'} />{sent ? 'Link sent' : ready ? 'Ready' : `${left} ${left === 1 ? 'check' : 'checks'}`}</span>
      </div>
      <ol className="cl-desk-form">
        {slot('Phone', ['(555) 014-229', ''], ['0', '6'], phone, setPhone)}
        {slot('Member ID', ['BCX 44', '-21-907'], ['8', '3'], member, setMember)}
      </ol>
      <div className="cl-md-go">
        <button type="button" className={`cl-send ${sent ? 'is-sent' : ''}`} disabled={!ready || sent} onClick={() => setSent(true)}>
          <Ico n={sent ? 'check' : ready ? 'send' : 'lock'} />{sent ? 'Booking link sent' : 'Send booking link'}
        </button>
        {sent ? <button type="button" className="cl-reset" onClick={reset}>Start again</button> : null}
      </div>
    </figure>
  )
}

/* ---------- 10. Vitals monitor: the targets, clearly not results ---------- */
export function Vitals({ items }: { items: { k: string; v: string; unit: string; tone: 'teal' | 'amber' | 'green' | 'blue' }[] }) {
  useFonts()
  return (
    <figure className="cl cl-goals">
      <ul>
        {items.map((x, i) => (
          <li key={x.k} className={x.tone} style={{ ['--i' as string]: i }}>
            <p className="cl-goals-k"><i />{x.k}</p>
            <b>{x.v}</b>
            <small>{x.unit.replace(/ ?·? ?target$/, '') || 'per referral'}</small>
          </li>
        ))}
      </ul>
    </figure>
  )
}

/* ---------- Intake slip: the overview facts as a form ---------- */
export function IntakeSlip({ rows }: { rows: [string, string, string][] }) {
  useFonts()
  return (
    <figure className="cl cl-slip">
      <header><p>Intake slip</p><span>Clinic Copilot · concept</span></header>
      <dl>
        {rows.map(([k, v, d]) => <div key={k}><dt>{k}</dt><dd><b>{v}</b><small>{d}</small></dd></div>)}
      </dl>
    </figure>
  )
}
