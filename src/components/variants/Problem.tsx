import type { ReactNode } from 'react'
import { Ico, Vx, type Img } from './parts.tsx'

/** The problem. problem-02: statement beside the real screen. problem-04: glass statement on a wash. */

export function ProblemV02({ pill, title, body, tags, quoteLabel, quote, note, image, p }: {
  pill: { icon: string; text: string }; title: string; body: string; tags: { icon: string; text: string }[]; quoteLabel: string; quote: string; note: { icon: string; text: string }; image: Img; p?: string
}) {
  return (
    <Vx fam="problem" p={p}>
      <div className="a-card x02">
        <div className="l">
          <span className="a-pill ac">
            <Ico n={pill.icon} s />
            {pill.text}
          </span>
          <p className="a-mid">{title}</p>
          <p className="a-body">{body}</p>
          <div className="ups">
            {tags.map((t) => (
              <span className="a-pill line" key={t.text}>
                <Ico n={t.icon} s />
                {t.text}
              </span>
            ))}
          </div>
          <div className="a-foot mt-a">
            <div className="a-row">
              <span className="a-chip sm">
                <Ico n="quote" />
              </span>
              <div className="a-stack">
                <p className="a-label">{quoteLabel}</p>
                <p className="a-body ink">{quote}</p>
              </div>
            </div>
            <span className="a-pill">
              <Ico n={note.icon} s />
              {note.text}
            </span>
          </div>
        </div>
        <div className="a-frame glass">
          <img src={image.src} alt={image.alt} loading="lazy" />
        </div>
      </div>
    </Vx>
  )
}

export function ProblemV04({ icon, label, title, body, panels, image, p }: {
  icon: string; label: string; title: string; body: string; panels: { icon: string; label: string; value: string; neutral?: boolean }[]; image?: ReactNode; p?: string
}) {
  return (
    <Vx fam="problem" p={p}>
      <div className="a-backdrop bdrop">
        <div className="x04">
          <div className={image ? 'a-glass pic' : 'a-glass'}>
            {image && <div className="a-frame glass x04-img">{image}</div>}
            <div className="a-row" style={{ alignItems: 'flex-start', gap: 'var(--s4)' }}>
              <span className="a-chip">
                <Ico n={icon} />
              </span>
              <div className="a-stack" style={{ gap: 'var(--s2)' }}>
                <p className="a-label">{label}</p>
                <p className="a-mid">{title}</p>
                <p className="a-body">{body}</p>
              </div>
            </div>
            <div className="two">
              {panels.map((x) => (
                <div className="a-panel" key={x.label}>
                  <span className={x.neutral ? 'a-chip n' : 'a-chip'}>
                    <Ico n={x.icon} />
                  </span>
                  <p className="a-label">{x.label}</p>
                  <p className="a-mid">{x.value}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** problem-01: a statement with a soft ringed mark on the right, then three evidence tiles. The mark holds an icon or a small picture. */
export function ProblemV01({ label, title, body, mark, tiles, p }: {
  label?: string; title?: string; body?: ReactNode; mark: { icon?: string; image?: ReactNode }; tiles: { icon: string; label?: string; text: string; ac?: boolean }[]; p?: string
}) {
  return (
    <Vx fam="problem" p={p}>
      <div className="a-card nest x01">
        <div className="hd">
          <div className="a-stack">
            {label ? <p className="a-label">{label}</p> : null}
            {title ? <p className="a-mid">{title}</p> : null}
            {body ? <div className="a-body">{body}</div> : null}
          </div>
          <svg width="132" height="96" viewBox="0 0 132 96" fill="none" aria-hidden="true" className="mk">
            <circle cx="66" cy="48" r="46" stroke="var(--ac-soft)" strokeWidth="1.5" />
            <circle cx="66" cy="48" r="34" stroke="var(--ac-soft)" strokeWidth="1.5" />
            <circle cx="66" cy="48" r="22" fill="var(--ac-soft)" />
            {mark.image ? (
              <foreignObject x="48" y="30" width="36" height="36">{mark.image}</foreignObject>
            ) : (
              <g transform="translate(56 38)" color="var(--ac-ink)">
                <use href={`/variants/icons.svg#${mark.icon ?? 'spark'}`} width="20" height="20" />
              </g>
            )}
          </svg>
        </div>
        <div className="tiles">
          {tiles.map((t) => (
            <div className="a-panel" key={t.text}>
              <span className={t.ac ? 'a-chip' : 'a-chip n'}>
                <Ico n={t.icon} />
              </span>
              {t.label ? <p className="a-label">{t.label}</p> : null}
              <p className="a-body ink">{t.text}</p>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** problem-05: two nested cards side by side, how it is done today and the better way, an arrow between. */
type Side05 = { title: string; small: string; stack: string[]; rows: { icon: string; text: string; small?: string }[] }
export function ProblemV05({ sides, p }: { sides: [Side05, Side05]; p?: string }) {
  const card = (x: Side05, k: number) => (
    <div className={k ? 'a-card nest lift' : 'a-card nest'}>
      <div className="sb hd">
        <div className="a-stack">
          <p className="a-title">{x.title}</p>
          <p className="a-small">{x.small}</p>
        </div>
        <div className="stk">
          {x.stack.map((i, j) => (
            <span className={k ? 'a-chip sm' : 'a-chip n sm'} key={j}>
              <Ico n={i} />
            </span>
          ))}
        </div>
      </div>
      <div className="rows">
        {x.rows.map((r) => (
          <div className="a-panel" key={r.text}>
            <span className={k ? 'a-chip' : 'a-chip n'}>
              <Ico n={r.icon} />
            </span>
            <div className="a-stack grow">
              <p className="a-body ink">{r.text}</p>
              {r.small ? <p className="a-small">{r.small}</p> : null}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
  return (
    <Vx fam="problem" p={p}>
      <div className="x05">
        {card(sides[0], 0)}
        <div className="mid">
          <span className="a-chip round n">
            <Ico n="arrow" />
          </span>
        </div>
        {card(sides[1], 1)}
      </div>
    </Vx>
  )
}

/** problem-06: the pile of tools on the left folds, by dashed lines, into one app window on the right. */
export type PileItem = { icon: string; title: string; small: string; warn?: boolean }
export function ProblemV06({ pile, win, rows, p }: { pile: PileItem[]; win: string; rows: PileItem[]; p?: string }) {
  const chip = (x: PileItem, n?: boolean) => (
    <span className={`a-chip sm${n && !x.warn ? ' n' : ''}${x.warn ? ' warn' : ''}`}>
      <Ico n={x.icon} />
    </span>
  )
  return (
    <Vx fam="problem" p={p}>
      <div className="a-card x06">
        <div className="pile">
          {pile.map((x, k) => (
            <div className="a-panel" key={k}>
              {chip(x, true)}
              <div className="a-stack">
                <p className="a-body ink">{x.title}</p>
                <p className="a-label">{x.small}</p>
              </div>
            </div>
          ))}
        </div>
        <svg className="lines" viewBox="0 0 96 400" preserveAspectRatio="none" aria-hidden="true" fill="none" stroke="var(--ac)" strokeWidth="1.5" strokeDasharray="4 4">
          {[60, 153, 247, 340].map((y) => (
            <path key={y} d={`M0 ${y} C48 ${y} 48 200 96 200`} vectorEffect="non-scaling-stroke" />
          ))}
        </svg>
        <div className="a-win">
          <div className="bar">
            <i />
            <i />
            <i />
            <span>{win}</span>
          </div>
          <div className="in">
            {rows.map((x) => (
              <div className="rw" key={x.title}>
                {chip(x)}
                <div className="a-stack grow">
                  <p className="a-body ink">{x.title}</p>
                  <p className="a-label">{x.small}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** problem-14: one session as five step panels under a progress bar; built steps faintly tinted. The block head carries the title. */
export function ProblemV14({ steps, builtLabel, plannedLabel, p }: { steps: { icon: string; title: string; text: string; built: boolean }[]; builtLabel: string; plannedLabel: string; p?: string }) {
  const n = steps.filter((x) => x.built).length
  return (
    <Vx fam="problem" p={p}>
      <div className="a-card nest x14">
        <div className="hd">
          <span className="a-pill ac">
            <Ico n="spark" s />
            {n} of {steps.length} {builtLabel.toLowerCase()}
          </span>
          <div className="seg" aria-hidden="true">
            {steps.map((x) => (
              <i className={x.built ? 'on' : ''} key={x.title} />
            ))}
          </div>
        </div>
        <div className="steps">
          {steps.map((x, k) => (
            <div className={x.built ? 'a-panel on' : 'a-panel'} key={x.title}>
              <div className="sb">
                <p className="a-label">{String(k + 1).padStart(2, '0')}</p>
                <span className={x.built ? 'a-chip sm' : 'a-chip n sm'}>
                  <Ico n={x.icon} />
                </span>
              </div>
              <p className="a-title">{x.title}</p>
              <p className="a-small">{x.text}</p>
              <span className="a-pill line mt-a">
                <Ico n={x.built ? 'check' : 'clock'} s />
                {x.built ? builtLabel : plannedLabel}
              </span>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** A row of dots, `on` of `of` filled (problem-13 and problem-15 charts). */
const Dots = ({ on, of, className }: { on: number; of: number; className?: string }) => (
  <div className={className} aria-hidden="true">
    {Array.from({ length: of }, (_, k) => <i key={k} className={k < on ? 'on' : ''} />)}
  </div>
)

/** problem-13: number cards, a label above, the number, a small chart of it (dots, a grid past ten), a source line below. */
export function ProblemV13({ cards, p }: { cards: { icon: string; label: string; value: string; unit?: string; on: number; foot: string }[]; p?: string }) {
  return (
    <Vx fam="problem" p={p}>
      <div className="x13 a-group">
        {cards.map((c) => (
          <div className="a-card" key={c.label}>
            <div className="top">
              <p className="a-label">{c.label}</p>
              <span className="a-chip">
                <Ico n={c.icon} />
              </span>
            </div>
            <p className="a-big">
              {c.value}
              {c.unit ? <small>{c.unit}</small> : null}
            </p>
            <Dots className={c.on > 10 ? 'viz mx' : 'viz'} on={c.on} of={c.on} />
            <div className="a-foot mt-a">
              <p className="a-label">{c.foot}</p>
            </div>
          </div>
        ))}
      </div>
    </Vx>
  )
}

/** problem-15: the numbers that set the brief, each with a small chart, what the product does about it, and the source.
 *  The board's faint gradient behind the row is dropped (no backdrops). */
export function ProblemV15({ cards, doesLabel, p }: {
  cards: { icon: string; value: string; unit?: string; text: string; chart: { dots: [number, number] } | { bar: number } | { grid: [number, number] }; does: string; src: string }[]; doesLabel: string; p?: string
}) {
  return (
    <Vx fam="problem" p={p}>
      <div className="x15">
        {cards.map((c) => (
          <div className="a-card nest" key={c.text}>
            <div className="tp">
              <div className="sb" style={{ alignItems: 'flex-start' }}>
                <p className="a-big">
                  {c.value}
                  {c.unit ? <small>{c.unit}</small> : null}
                </p>
                <span className="a-chip">
                  <Ico n={c.icon} />
                </span>
              </div>
              <p className="a-body">{c.text}</p>
              <div className="viz">
                {'bar' in c.chart ? (
                  <div className="a-bar" style={{ width: '100%' }} aria-hidden="true">
                    <i style={{ width: `${c.chart.bar}%` }} />
                  </div>
                ) : 'dots' in c.chart ? (
                  <Dots className="dots" on={c.chart.dots[0]} of={c.chart.dots[1]} />
                ) : (
                  <Dots className="mini" on={c.chart.grid[0]} of={c.chart.grid[1]} />
                )}
              </div>
            </div>
            <div className="a-panel">
              <p className="a-label a-row" style={{ gap: 8 }}>
                <Ico n="bolt" s />
                {doesLabel}
              </p>
              <p className="a-small">{c.does}</p>
            </div>
            <p className="a-label src">{c.src}</p>
          </div>
        ))}
      </div>
    </Vx>
  )
}
