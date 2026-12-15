import { useLayoutEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import { Icon } from './Icon.tsx'
import { contrast, themeVars, useInter } from './LiveSystem.tsx'
import type { Tokens } from './types.ts'
import './case-kit.css'

export type Phase = 'Discover' | 'Ideate' | 'Design' | 'Review' | 'Build'
/** start and end are working days of the plan (day 0 = Monday of week 1). */
export type Round = { title: string; phase: Phase; start: number; end: number; showed: string; feedback?: string; changed: string; after: ReactNode; before?: ReactNode }
export type Span = { title: string; phase: Phase; start: number; end: number }
const PHASES: Phase[] = ['Discover', 'Ideate', 'Design', 'Review', 'Build']
const dayLabel = (d: number) => `Week ${Math.floor(d / 5) + 1}, ${['Mon', 'Tue', 'Wed', 'Thu', 'Fri'][d % 5]}`
const span = (r: { start: number; end: number }) => (r.end - r.start === 1 ? dayLabel(r.start) : `${dayLabel(r.start)} – ${dayLabel(r.end - 1)}`)

/** The project plan as a Gantt chart; picking a round's bar opens what was shown, the feedback, what changed and a before/after. */
export function ReviewTimeline({ rounds, tokens, before = [], after = [], title, note }: { rounds: Round[]; tokens: Tokens; before?: Span[]; after?: Span[]; title: string; note: string }) {
  useInter()
  const [i, setI] = useState(0)
  const [ba, setBa] = useState<'before' | 'after'>('before')
  const r = rounds[i]
  const go = (n: number) => { setI(n); setBa('before') }
  const showBefore = r.before && ba === 'before'

  return (
    <div className="ck-tl">
      <Gantt rows={[...before, ...rounds, ...after]} offset={before.length} count={rounds.length} sel={i} onPick={go} title={title} note={note} />

      <div className="ck-tl-stage" key={i}>
        <div className="ck-tl-visual" style={themeVars(tokens)}>
          {r.before && (
            <div className="ck-tl-ba" role="tablist" aria-label="Before or after">
              <span className="ck-tl-ba-thumb" data-on={ba} aria-hidden="true" />
              {(['before', 'after'] as const).map((k) => (
                <button key={k} role="tab" aria-selected={ba === k} onClick={() => setBa(k)}>{k === 'before' ? 'Before' : 'After'}</button>
              ))}
            </div>
          )}
          <div className="ck-tl-canvas" key={ba} data-side={r.before ? ba : undefined}>{showBefore ? r.before : r.after}</div>
        </div>

        <div className="ck-tl-text">
          <span className="ck-kicker"><i className="ck-phase-dot" data-phase={r.phase} />{r.phase} · {span(r)}</span>
          <h4>{r.title}</h4>
          <dl>
            <dt><Icon name="inbox" size={14} />What I showed</dt><dd>{r.showed}</dd>
            {r.feedback && <><dt><Icon name="sparkles" size={14} />Feedback</dt><dd className="ck-tl-quote">“{r.feedback}”</dd></>}
            <dt><Icon name="circle-check" size={14} />What changed</dt><dd>{r.changed}</dd>
          </dl>
          <div className="ck-tl-nav">
            <button onClick={() => go(i - 1)} disabled={i === 0} aria-label="Previous round"><Icon name="chevron-left" size={16} /></button>
            <button className="ck-tl-next" onClick={() => go(i + 1)} disabled={i === rounds.length - 1}>Next round<Icon name="chevron-right" size={16} /></button>
            <span className="ck-tl-count">Round {i + 1} of {rounds.length}</span>
          </div>
        </div>
      </div>
    </div>
  )
}

/** Weeks across, one row per step, bars coloured by phase. Rows outside [offset, offset+count) are context, not clickable. */
function Gantt({ rows, offset, count, sel, onPick, title, note }: { rows: Span[]; offset: number; count: number; sel: number; onPick: (n: number) => void; title: string; note: string }) {
  const days = Math.ceil(Math.max(...rows.map((r) => r.end)) / 5) * 5
  const pct = (d: number) => (d / days) * 100
  const cur = rows[offset + sel]
  const grid = useRef<HTMLDivElement>(null)
  // A label sits inside its bar only when it fits; otherwise it goes just after the bar, as Gantt tools do.
  useLayoutEffect(() => {
    const el = grid.current
    if (!el) return
    const fit = () => el.querySelectorAll<HTMLElement>('.ck-bar').forEach((bar) => {
      const label = bar.firstElementChild as HTMLElement
      const w = label.offsetWidth
      const side = w + 20 <= bar.clientWidth ? null : bar.offsetLeft + bar.offsetWidth + w + 12 > bar.parentElement!.clientWidth ? 'left' : 'right'
      if (side) bar.setAttribute('data-out', side)
      else bar.removeAttribute('data-out')
    })
    fit()
    const ro = new ResizeObserver(fit)
    ro.observe(el)
    return () => ro.disconnect()
  }, [])
  return (
    <div className="ck-gantt">
      <div className="ck-gantt-head">
        <span><b>{title}</b><small>{note}</small></span>
        <span className="ck-gantt-legend">{PHASES.filter((p) => rows.some((r) => r.phase === p)).map((p) => <span key={p}><i className="ck-phase-dot" data-phase={p} />{p}</span>)}</span>
      </div>
      <div className="ck-gantt-scroll">
        <div className="ck-gantt-grid" ref={grid} style={{ '--d': days, '--x': pct(cur.start) } as CSSProperties}>
          <div className="ck-gantt-axis">
            {Array.from({ length: days / 5 }, (_, w) => (
              <span key={w} className="ck-gantt-week" style={{ left: `${pct(w * 5)}%`, width: `${pct(5)}%` }}>
                <b>Week {w + 1}</b>
                <span>{['M', 'T', 'W', 'T', 'F'].map((d, j) => <em key={j}>{d}</em>)}</span>
              </span>
            ))}
          </div>
          {rows.map((r, n) => {
            const k = n - offset
            const ctx = k < 0 || k >= count
            const bar = (
              <span className="ck-bar" data-phase={r.phase} style={{ left: `${pct(r.start)}%`, width: `${pct(r.end - r.start)}%` }}>
                <span className="ck-bar-label">{r.title}</span>
              </span>
            )
            return (
              <div key={r.title} className="ck-gantt-row" data-ctx={ctx || undefined} data-on={k === sel || undefined} style={{ '--r': n } as CSSProperties}>
                <span className="ck-gantt-name">{!ctx && <em>{k + 1}</em>}{r.title}</span>
                {ctx ? <span className="ck-gantt-track">{bar}</span>
                  : <button className="ck-gantt-track" onClick={() => onPick(k)} aria-pressed={k === sel} aria-label={`${r.title}, ${span(r)}`}>{bar}</button>}
              </div>
            )
          })}
          <span className="ck-gantt-now" aria-hidden="true" />
        </div>
      </div>
    </div>
  )
}

/* Small before/after scenes in the product's own tokens. "Before" is recreated from the review notes. */

const pad = (l: number, r: number) => (
  <>
    <i className="ck-red" style={{ left: 0, width: l }}><b>{l}</b></i>
    <i className="ck-red" style={{ right: 0, width: r }}><b>{r}</b></i>
  </>
)

export function PaddingScene({ fixed }: { fixed: boolean }) {
  const btns: [string, number, number][] = fixed ? [['Rerun', 16, 16], ['Edit', 16, 16], ['Flag for review', 16, 16]] : [['Rerun', 10, 22], ['Edit', 24, 12], ['Flag for review', 8, 14]]
  return (
    <div className="ck-scene">
      {btns.map(([t, l, r]) => (
        <span key={t} className="ck-btn ck-redline" style={{ padding: `0 ${r}px 0 ${l}px` }}>{t}{pad(l, r)}</span>
      ))}
    </div>
  )
}

export function IconScene({ fixed }: { fixed: boolean }) {
  return (
    <div className="ck-scene ck-scene-col">
      {['Runs', 'Review queue', 'Alerts'].map((t, n) => (
        <span key={t} className="ck-iconrow" data-fixed={fixed || undefined}>
          <span style={fixed ? undefined : { translate: `0 ${[2, -1.5, 1.5][n]}px` }}><Icon name={['play', 'inbox', 'bell'][n]} size={fixed ? 16 : 19} /></span>
          {t}
        </span>
      ))}
    </div>
  )
}

export function PolishScene({ fixed, tokens }: { fixed: boolean; tokens: Tokens }) {
  const faint = fixed ? '#76716A' : '#9C988F'
  const ratio = contrast(faint, '#FFFFFF').toFixed(1)
  const steps = [['Reason', 'Plan the task', '0:01'], ['Tool', 'Fetch open tickets', '0:03'], ['Error', 'Fetch refunds API', '0:14'], ['Reason', 'Retry with smaller page', '0:17']]
  return (
    <div className="ck-scene ck-scene-col" style={themeVars(tokens)}>
      <div className="ck-steps" data-fixed={fixed || undefined}>
        {steps.map(([tag, name, t]) => (
          <div key={name} className="ck-step" data-err={tag === 'Error' || undefined}>
            <span className="ck-steptag" data-tag={tag}>{tag}</span>
            <span>{name}</span>
            <span style={{ color: faint }}>{t}</span>
          </div>
        ))}
      </div>
      <span className="ck-ratio" data-ok={Number(ratio) >= 4.5 || undefined}>Time text {faint} on white: {ratio}:1 {Number(ratio) >= 4.5 ? 'passes AA' : 'fails AA'}</span>
    </div>
  )
}
