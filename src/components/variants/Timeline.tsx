import { useState, type CSSProperties, type ReactNode } from 'react'
import { Ico, Marked, Vx, Win, onKey, type Img } from './parts.tsx'

/** Timeline, steps & gantt. timeline-01: project plan gantt (click a round). timeline-14: a route of stops. */

export type PlanRow = { title: string; phase: string; start: number; end: number; changed?: string }
const PHASE: Record<string, string> = { Discover: 'search', Ideate: 'idea', Design: 'palette', Review: 'eye', Build: 'cube' }
const DAY = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
const when = (d: number) => `Week ${Math.floor(d / 5) + 1}, ${DAY[d % 5]}`

export function TimelineV01({ title, note, before, rounds, after, start, p }: { title: string; note: string; before: PlanRow[]; rounds: PlanRow[]; after: PlanRow[]; start: number; p?: string }) {
  const [sel, setSel] = useState(start)
  const weeks = Math.ceil(Math.max(...[...before, ...rounds, ...after].map((r) => r.end)) / 5)
  const rows = [...before.map((r) => ({ ...r, k: -1 })), ...rounds.map((r, k) => ({ ...r, k })), ...after.map((r) => ({ ...r, k: -1 }))]
  const cur = rounds[sel]
  return (
    <Vx fam="timeline" p={p}>
      <div className="x01 a-card">
        <div className="hd">
          <div className="a-row">
            <span className="a-chip">
              <Ico n="calendar" />
            </span>
            <div className="a-stack">
              <span className="a-title">{title}</span>
              <span className="a-small">{note}</span>
            </div>
          </div>
          <div className="a-row">
            <span className="a-pill ac">
              <Ico n="loop" s />
              {rounds.length} review rounds
            </span>
            <span className="a-pill line">
              <Ico n="clock" s />
              {weeks * 5} working days
            </span>
          </div>
        </div>
        <div className="g">
          <div className="grid" />
          {Array.from({ length: weeks }, (_, w) => (
            <div className="wk" key={w} style={{ gridRow: 1, gridColumn: `${2 + w * 5}/span 5` }}>
              <span className="a-label ink">Week {w + 1}</span>
              <span className="dd">
                {DAY.map((d, i) => (
                  <span className="a-label" key={i}>
                    {d[0]}
                  </span>
                ))}
              </span>
            </div>
          ))}
          {rows.map((r, i) => {
            const row = { gridRow: i + 2 } as CSSProperties
            const pick = r.k >= 0 ? { onClick: () => setSel(r.k) } : {}
            return [
              <div className="nm" style={row} key={`n${i}`} {...pick}>
                <span className={r.k < 0 ? 'num ctx' : r.k === sel ? 'num on' : 'num'}>{r.k >= 0 ? r.k + 1 : null}</span>
                <span className={r.k < 0 ? 'a-small' : 'a-small ink'}>{r.title}</span>
              </div>,
              <i className={r.k < 0 ? 'bar ctx' : r.k === sel ? 'bar on' : 'bar rd'} style={{ ...row, gridColumn: `${r.start + 2}/${r.end + 2}` }} key={`b${i}`} {...pick} />,
              <span className="a-label ph" style={row} key={`p${i}`}>
                <Ico n={PHASE[r.phase] ?? 'flag'} s />
                {r.phase}
              </span>,
            ]
          })}
        </div>
        <div className="sel">
          <div className="a-panel">
            <span className="a-chip sm">
              <Ico n={PHASE[cur.phase] ?? 'flag'} />
            </span>
            <div className="a-stack">
              <span className="a-label">
                Round {sel + 1} · {cur.phase}
              </span>
              <span className="a-title">{cur.title}</span>
              <span className="a-label">
                {when(cur.start)} – {when(cur.end - 1)}
              </span>
            </div>
          </div>
          <div className="a-panel">
            <span className="a-chip sm n">
              <Ico n="redo" />
            </span>
            <div className="a-stack">
              <span className="a-label">What changed</span>
              <span className="a-small">{cur.changed}</span>
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** `phones` (optional): the stop's own phone screens with `text` beside them, then the next stops' screens, faded, up to four
 *  (the board's Veer version); without it, one screen in a window (ACR). */
export type Stop = { title: string; icon: string; image: Img; screen: string; win: string; text?: string; phones?: Img[] }

export function TimelineV14({ title, small, action, stops, p }: { title: string; small: string; action?: ReactNode; stops: Stop[]; p?: string }) {
  const [on, setOn] = useState(0)
  return (
    <Vx fam="timeline" p={p}>
      <div className={stops[0].phones ? 'x14 a-card' : 'x14 a-card short'} style={{ '--n': stops.length } as CSSProperties}>
        <div className="hd">
          <div className="a-row">
            <span className="a-chip">
              <Ico n="route" />
            </span>
            <div className="a-stack">
              <span className="a-title">{title}</span>
              <span className="a-small">{small}</span>
            </div>
          </div>
          {action ? <div className="a-row">{action}</div> : null}
        </div>
        <div className="rt">
          {stops.map((s, k) => (
            <button className="sp" key={s.title} aria-current={k === on} onClick={() => setOn(k)} onKeyDown={onKey(() => setOn(k))}>
              <span className="dot">
                <Ico n={s.icon} s />
              </span>
              <span className="a-label">{s.title}</span>
            </button>
          ))}
        </div>
        {stops.map((s, k) => (
          <div className="pn" key={s.title} hidden={k !== on}>
            <div className="tx">
              <span className="a-chip">
                <Ico n={s.icon} />
              </span>
              <span className="a-label">
                Stop {k + 1} of {stops.length}
              </span>
              <span className="a-title">{s.title}</span>
              {s.text ? <span className="a-small">{s.text}</span> : null}
              <div className="a-foot">
                <span className="a-label">This stop</span>
                <span className="a-pill ac">
                  <Ico n="window" s />
                  {s.screen}
                </span>
              </div>
            </div>
            <div className="ph">
              {s.phones ? (
                [...s.phones.map((image) => ({ image, label: s.title, nx: false })),
                  ...stops.slice(k + 1).map((x) => ({ image: x.phones![0], label: `Then: ${x.title}`, nx: true }))].slice(0, 4).map((x) => (
                  <div className={x.nx ? 'sh nx' : 'sh'} key={x.image.src}>
                    <div className="a-phone">
                      <img src={x.image.src} alt={x.image.alt} loading="lazy" />
                    </div>
                    <span className="a-label">{x.label}</span>
                  </div>
                ))
              ) : (
                <Win label={s.win}>
                  <img src={s.image.src} alt={s.image.alt} loading="lazy" />
                </Win>
              )}
            </div>
          </div>
        ))}
      </div>
    </Vx>
  )
}

/** timeline-04: a time bar over a list of moments; the open moment shows its words and its screen. */
export function TimelineV04({ moments, win, when = (t) => `${t} AM`, p }: { moments: { t: string; icon: string; title: string; text?: string; image: Img }[]; win: string; when?: (t: string) => string; p?: string }) {
  const [on, setOn] = useState(0)
  const cur = moments[on]
  return (
    <Vx fam="timeline" p={p}>
      <div className="x04 mo a-card nest">
        <div className="top">
          <div className="tr" style={{ gridTemplateColumns: `repeat(${moments.length},1fr)` }}>
            {moments.map((m, k) => (
              <button key={m.t} className={k < on ? 'past' : k === on ? 'on' : undefined} aria-label={`${m.t} ${m.title}`} aria-current={k === on} onClick={() => setOn(k)} />
            ))}
          </div>
          <div className="ax" style={{ gridTemplateColumns: `repeat(${moments.length},1fr)` }}>
            {moments.map((m) => (
              <span className="a-label" key={m.t}>
                {m.t}
              </span>
            ))}
          </div>
        </div>
        <div className="mo-b">
          <div className="a-panel bt">
            {moments.map((m, k) => (
              <button className={k === on ? 'it first' : 'it'} key={m.t} aria-pressed={k === on} onClick={() => setOn(k)}>
                <span className={k === on ? 'a-chip' : 'a-chip n'}>
                  <Ico n={m.icon} />
                </span>
                <span className="a-stack">
                  <span className="a-label">{when(m.t)}</span>
                  <span className={k === on ? 'a-title acc' : 'a-title'}>{m.title}</span>
                  {k === on && m.text ? <span className="a-small">{m.text}</span> : null}
                </span>
              </button>
            ))}
          </div>
          <Win label={win}>
            <img src={cur.image.src} alt={cur.image.alt} loading="lazy" />
          </Win>
        </div>
      </div>
    </Vx>
  )
}

/** timeline-05: a frame track, here a step track; the slider and the steps move one screen at a time. */
export function TimelineV05({ steps, facts, cta, p }: {
  steps: { icon: string; title: string; text: string; image: Img }[]; facts: { icon: string; label: string; value: string }[]; cta: { href: string; text: string }; p?: string
}) {
  const [on, setOn] = useState(0)
  const cur = steps[on]
  return (
    <Vx fam="timeline" p={p}>
      <div className="x05 steps">
        <div className="a-card nest lp">
          <div className="a-panel vt">
            <img src={cur.image.src} alt={cur.image.alt} loading="lazy" />
          </div>
          <div className="cap">
            <span className="a-chip sm">
              <Ico n={cur.icon} />
            </span>
            <div className="a-stack">
              <span className="a-title">{cur.title}</span>
              <span className="a-small">{cur.text}</span>
            </div>
          </div>
        </div>
        <div className="a-card ctl">
          <div className="a-row">
            <span className="a-chip sm">
              <Ico n="route" />
            </span>
            <span className="a-label">Step</span>
          </div>
          <span className="a-big big">
            {on + 1}
            <small>of {steps.length}</small>
          </span>
          <input type="range" min={0} max={steps.length - 1} value={on} onChange={(e) => setOn(+e.target.value)} aria-label="Step" />
          <div className="ax">
            {steps.map((s, k) => (
              <button className={k === on ? 'a-label on' : 'a-label'} key={s.title} onClick={() => setOn(k)} aria-label={s.title}>
                {k + 1}
              </button>
            ))}
          </div>
          {facts.map((f) => (
            <div className="fx" key={f.label}>
              <span className="a-chip sm n">
                <Ico n={f.icon} />
              </span>
              <span className="a-small">{f.label}</span>
              <span className="a-small v">{f.value}</span>
            </div>
          ))}
          <a className="a-btn" href={cta.href} target="_blank" rel="noreferrer">
            <Ico n="external" s />
            <span>{cta.text}</span>
          </a>
        </div>
      </div>
    </Vx>
  )
}

/** timeline-07: rounds grouped in a list (here by phase); the open round shows the feedback, what changed, then before and after. */
type Box = { x: number; y: number; w: number; h: number }
export type Round07 = { icon: string; tag: string; label: string; quote: string; changed: string; before: Img; after: Img; box?: Box }
export function TimelineV07({ groups, rounds, p }: { groups: { label: string; icon: string; rounds: number[] }[]; rounds: Round07[]; p?: string }) {
  const [on, setOn] = useState(0)
  const r = rounds[on]
  return (
    <Vx fam="timeline" p={p}>
      <div className="x07 kl a-card">
        <div className="ls">
          {groups.map((g) => (
            <div className="gp" key={g.label}>
              <div className="gh">
                <span className="a-chip sm n">
                  <Ico n={g.icon} />
                </span>
                <span className="a-title">{g.label}</span>
              </div>
              {g.rounds.map((k) => (
                <button className="rw" key={k} aria-current={k === on} onClick={() => setOn(k)}>
                  <i className="dt" />
                  <span className="a-small">{rounds[k].tag}</span>
                  <span className="a-label">Round {k + 1}</span>
                </button>
              ))}
            </div>
          ))}
        </div>
        <div className="pn" aria-live="polite">
          <div className="tx">
            <div className="a-row">
              <span className="a-chip sm">
                <Ico n={r.icon} />
              </span>
              <span className="a-label">{r.label}</span>
            </div>
            <span className="a-title">{r.tag}</span>
            <div className="a-panel q">
              <Ico n="quote" s />
              <span className="a-small">“{r.quote}”</span>
            </div>
            <div className="a-row">
              <Ico n="redo" s />
              <span className="a-label">What changed</span>
            </div>
            <span className="a-small">{r.changed}</span>
          </div>
          <div className="ba">
            <div className="ph">
              <span className="a-pill line">Before</span>
              <div className="a-frame glass">
                <Marked image={r.before} />
              </div>
            </div>
            <div className="ph">
              <span className="a-pill ac">After</span>
              <div className="a-frame glass">
                <Marked image={r.after} box={r.box} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** timeline-11: columns that rise step by step, joined by a stepped line underneath. */
export function TimelineV11({ cols, cta, p }: { cols: { icon: string; label: string; title: string; image: Img }[]; cta?: { href: string; text: string }; p?: string }) {
  const n = cols.length
  return (
    <Vx fam="timeline" p={p}>
      <div className="x11 a-card">
        <div className="rw" style={{ gridTemplateColumns: `repeat(${n},1fr)` }}>
          {cols.map((c, k) => (
            <div className="cl" key={c.title} style={{ paddingTop: (n - 1 - k) * 32 }}>
              <div className="a-row">
                <span className={k === n - 1 ? 'a-chip sm' : 'a-chip sm n'}>
                  <Ico n={c.icon} />
                </span>
                <span className="a-label">{c.label}</span>
              </div>
              <span className="a-title">{c.title}</span>
              <div className="a-frame glass th">
                <img src={c.image.src} alt={c.image.alt} loading="lazy" />
              </div>
            </div>
          ))}
        </div>
        <div className="rs" style={{ gridTemplateColumns: `repeat(${n},1fr)` }} aria-hidden="true">
          {cols.map((c, k) => (
            <div className="sc" key={c.title} style={{ ['--y' as string]: `${((n - 1 - k) / Math.max(1, n - 1)) * 30 + 4}px` }}>
              <b>
                <i className={k === n - 1 ? 'on' : ''} />
              </b>
            </div>
          ))}
        </div>
        {cta ? (
          <div className="a-foot">
            <a className="a-btn" href={cta.href} target="_blank" rel="noreferrer">
              {cta.text} <Ico n="external" s />
            </a>
          </div>
        ) : null}
      </div>
    </Vx>
  )
}
