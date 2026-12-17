import { useState, type ReactNode } from 'react'
import { Ico, Seg, Vx, Win } from './parts.tsx'

/** Compared & before / after. compared-08: one switch between two states of a screen, with notes.
 *  compared-09: directions side by side, the chosen one raised. */

export type Box = { n: number; x: number; y: number; w: number; h: number }

/** A numbered grey-box wireframe drawn from box positions in percent. */
export function Wireframe({ boxes, ratio, label }: { boxes: Box[]; ratio: string; label: string }) {
  return (
    <div className="wire" style={{ aspectRatio: ratio }} role="img" aria-label={label}>
      {boxes.map((b) => (
        <i key={b.n} style={{ left: `${b.x}%`, top: `${b.y}%`, width: `${b.w}%`, height: `${b.h}%` }}>
          <b>{b.n}</b>
        </i>
      ))}
    </div>
  )
}

type State = { label: string; icon: string; view: ReactNode }

export function ComparedV08({ icon, title, small, win, states, notes, refsLabel, refs, p }: {
  icon: string; title: string; small: string; win: string; states: [State, State]; notes: { icon: string; label: string; text: string; neutral?: boolean }[]; refsLabel: string; refs: string[]; p?: string
}) {
  const [on, setOn] = useState(1)
  return (
    <Vx fam="compared" p={p}>
      <div className="a-card c08">
        <div className="c08-h">
          <div className="a-row">
            <span className="a-chip">
              <Ico n={icon} />
            </span>
            <div className="a-stack">
              <h3 className="a-title">{title}</h3>
              <span className="a-small">{small}</span>
            </div>
          </div>
          <div className="a-seg" role="tablist">
            {states.map((s, k) => (
              <button key={s.label} className="c08-b" role="tab" aria-selected={k === on} onClick={() => setOn(k)}>
                <b className={k === on ? 'on' : ''}>
                  <Ico n={s.icon} s />
                  {s.label}
                </b>
              </button>
            ))}
          </div>
        </div>
        <div className="c08-body">
          <Win label={win}>
            {states.map((s, k) => (
              <div key={s.label} hidden={k !== on}>
                {s.view}
              </div>
            ))}
          </Win>
          <div className="c08-notes">
            {notes.map((n) => (
              <div className="a-panel c08-n" key={n.label}>
                <span className={n.neutral ? 'a-chip sm n' : 'a-chip sm'}>
                  <Ico n={n.icon} />
                </span>
                <div className="a-stack">
                  <span className="a-label">{n.label}</span>
                  <p className="a-small">{n.text}</p>
                </div>
              </div>
            ))}
            <div className="a-panel c08-src">
              <span className="a-label">{refsLabel}</span>
              <div className="a-row" style={{ flexWrap: 'wrap' }}>
                {refs.map((r) => (
                  <span className="a-pill line" key={r}>
                    <Ico n="search" s />
                    {r}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** Sketch rectangles: [x, y, w, h, kind] in percent, as the case study's Directions data. */
export type Direction = { name: string; icon: string; idea: string; good: string; bad: string; chosen?: boolean; sketch: [number, number, number, number, string][] }

const fill = (kind: string, chosen?: boolean) =>
  ({ alert: chosen ? 'var(--ac-soft)' : 'var(--tile)', accent: 'var(--ac)', panel: 'var(--page)', input: chosen ? 'var(--card)' : 'var(--page)' })[kind] ?? 'var(--tile)'

export function ComparedV09({ items, chosenLabel, p }: { items: Direction[]; chosenLabel: string; p?: string }) {
  return (
    <Vx fam="compared" p={p}>
      <div className="c09">
        {items.map((d) => (
          <div className={d.chosen ? 'a-card lift c09-on c09-c' : 'a-card flat c09-c'} key={d.name}>
            <div className="c09-h">
              <div className="a-row">
                <span className={d.chosen ? 'a-chip' : 'a-chip n'}>
                  <Ico n={d.icon} />
                </span>
                <h3 className="a-title">{d.name}</h3>
              </div>
              {d.chosen && (
                <span className="a-pill ac">
                  <Ico n="check" s />
                  {chosenLabel}
                </span>
              )}
            </div>
            <div className="a-panel c09-sk">
              {d.sketch.map(([x, y, w, h, kind], k) => (
                <i key={k} style={{ left: `${x}%`, top: `${y}%`, width: `${w}%`, height: `${h}%`, background: fill(kind, d.chosen) }} />
              ))}
            </div>
            <p className="a-body">{d.idea}</p>
            <div className="c09-pc">
              <div className="a-row c09-l">
                <span className="a-check" aria-label="yes">
                  <Ico n="tick" s />
                </span>
                <span className="a-small">{d.good}</span>
              </div>
              <div className="a-row c09-l">
                <span className="a-check off" aria-label="no">
                  <Ico n="x" s />
                </span>
                <span className="a-small">{d.bad}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </Vx>
  )
}

/** compared-15: a pick sheet per screen. Six numbered references, the picked ones ticked; the card beside shows the one in focus and why. */
export type SheetRef = { n: string; app: string; take: string; src: string; w: number; h: number; why?: string }
export function ComparedV15({ sheets, p }: { sheets: { label: string; icon: string; became: string; refs: SheetRef[] }[]; p?: string }) {
  const [t, setT] = useState(0)
  const [sel, setSel] = useState<Record<number, number>>({})
  const sheet = sheets[t]
  const s = sel[t] ?? Math.max(0, sheet.refs.findIndex((r) => r.why))
  const cur = sheet.refs[s]
  const picked = sheet.refs.filter((r) => r.why).length
  return (
    <Vx fam="compared" p={p}>
      <div className="c15w">
        <Seg items={sheets.map((x) => x.label)} on={t} set={setT} label="Screen" />
        <div className="c15">
          <div className="a-card nest c15-g">
            {sheet.refs.map((r, k) => (
              <button className={k === s ? 'a-panel c15-c c15-on' : 'a-panel c15-c'} key={r.n} aria-pressed={k === s} onClick={() => setSel({ ...sel, [t]: k })}>
                <div className="c15-h">
                  <div className="a-row">
                    <span className={r.why ? 'a-pill ac' : 'a-pill line'}>{r.n}</span>
                    <span className="a-small">{r.app}</span>
                  </div>
                  {r.why ? (
                    <span className="a-check" aria-label="Picked">
                      <Ico n="tick" s />
                    </span>
                  ) : null}
                </div>
                <div className="a-frame c15-img">
                  <img src={r.src} width={r.w} height={r.h} alt={`${r.n} ${r.app}: ${r.take}`} loading="lazy" />
                </div>
                <p className="a-small">{r.take}</p>
              </button>
            ))}
          </div>
          <div className="a-card c15-why">
            <div className="a-row">
              <span className="a-chip">
                <Ico n={sheet.icon} />
              </span>
              <div className="a-stack">
                <span className="a-label">
                  {sheet.label} · {cur.why ? 'picked' : 'stayed on the sheet'}
                </span>
                <h3 className="a-title">
                  {cur.n} · {cur.app}
                </h3>
              </div>
            </div>
            <div className="a-panel c15-q">
              <span className="a-chip sm n">
                <Ico n={cur.why ? 'quote' : 'image'} />
              </span>
              <p className={cur.why ? 'a-quote' : 'a-body'}>{cur.why ? `“${cur.why}”` : cur.take}</p>
            </div>
            <div className="c15-dots" aria-label={`${picked} of ${sheet.refs.length} picked`}>
              {sheet.refs.map((r) => <i key={r.n} className={r.why ? 'on' : undefined} />)}
            </div>
            <div className="a-foot">
              <span className="a-label">
                {picked} of {sheet.refs.length} picked
              </span>
              <span className="a-pill ac">
                <Ico n="layout" s />
                {sheet.became}
              </span>
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** compared-10: a check table, one column per option, the chosen column tinted; a ring for the chosen option's key figure. */
export function ComparedV10({ options, rows, aside, p }: {
  options: { name: string; icon: string; chosen?: boolean }[]
  rows: { icon: string; text: string; marks: ('yes' | 'risk' | '')[] }[]
  aside: { text: string; pct: number; value: string; small: string; label: string }
  p?: string
}) {
  const c = options.findIndex((o) => o.chosen)
  const C = 2 * Math.PI * 34
  return (
    <Vx fam="compared" p={p}>
      <div className="a-card c10">
        <div className="c10-l">
          <span className="a-pill ac" style={{ alignSelf: 'flex-start' }}>
            <Ico n={options[c].icon} s />
            {options[c].name}
          </span>
          <p className="a-small">{aside.text}</p>
          <div className="a-panel c10-ring">
            <svg viewBox="0 0 80 80" width="80" height="80" aria-hidden="true">
              <circle cx="40" cy="40" r="34" fill="none" stroke="var(--tile)" strokeWidth="8" />
              <circle cx="40" cy="40" r="34" fill="none" stroke="var(--ac)" strokeWidth="8" strokeLinecap="round" strokeDasharray={`${(C * aside.pct).toFixed(1)} ${C.toFixed(1)}`} transform="rotate(-90 40 40)" />
            </svg>
            <div className="a-stack">
              <span className="a-mid">
                {aside.value}
                <small>{aside.small}</small>
              </span>
              <span className="a-label">{aside.label}</span>
            </div>
          </div>
        </div>
        <div className="c10-g">
          <div className="c10-col" aria-hidden="true" style={{ gridColumn: c + 2, gridRow: `1/${rows.length + 2}` }} />
          {options.map((o, k) => (
            <div className="c10-hd" key={o.name} style={{ gridRow: 1, gridColumn: k + 2 }}>
              <span className={o.chosen ? 'a-chip sm' : 'a-chip sm n'}>
                <Ico n={o.icon} />
              </span>
              {o.chosen ? <span className="a-pill ac">{o.name}</span> : <span className="a-small">{o.name}</span>}
            </div>
          ))}
          {rows.map((r, i) => [
            <div className="a-row c10-k" style={{ gridRow: i + 2 }} key={`k${i}`}>
              <span className={r.marks.includes('risk') ? 'a-chip sm n' : 'a-chip sm'}>
                <Ico n={r.icon} />
              </span>
              <p className="a-body">{r.text}</p>
            </div>,
            ...r.marks.map((m, k) => (
              <span className="c10-v" style={{ gridRow: i + 2, gridColumn: k + 2 }} key={`v${i}-${k}`}>
                {m === 'yes' ? (
                  <span className="a-check" aria-label="yes">
                    <Ico n="tick" s />
                  </span>
                ) : m === 'risk' ? (
                  <span className="a-check risk" aria-label="risk">
                    <Ico n="x" s />
                  </span>
                ) : (
                  <span className="a-check off" aria-label="not this option" />
                )}
              </span>
            )),
          ])}
        </div>
      </div>
    </Vx>
  )
}

/** compared-11: two cards side by side, each a picture beside labelled rows; one may be ringed as chosen. */
export function ComparedV11({ cards, p }: { cards: { icon: string; title: string; media: ReactNode; rows: { icon: string; title: string; text: string }[]; chosen?: string }[]; p?: string }) {
  return (
    <Vx fam="compared" p={p}>
      <div className="c11">
        {cards.map((c) => (
          <div className={c.chosen ? 'a-card lift c11-c c11-on' : 'a-card flat c11-c'} key={c.title}>
            <div className="c11-h">
              <div className="a-row">
                <span className="a-chip">
                  <Ico n={c.icon} />
                </span>
                <h4 className="a-title">{c.title}</h4>
              </div>
              {c.chosen ? (
                <span className="a-pill ac">
                  <Ico n="check" s />
                  {c.chosen}
                </span>
              ) : null}
            </div>
            <div className="c11-b">
              <div className="a-frame c11-m">{c.media}</div>
              <ol className="c11-at">
                {c.rows.map((r) => (
                  <li className="a-row c11-a" key={r.title}>
                    <span className="a-chip sm n">
                      <Ico n={r.icon} />
                    </span>
                    <div className="a-stack">
                      <span className="a-body">{r.title}</span>
                      <span className="a-small">{r.text}</span>
                    </div>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        ))}
      </div>
    </Vx>
  )
}
