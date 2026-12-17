import { Fragment, type ReactNode } from 'react'
import { Ico, Vx, type Img } from './parts.tsx'

/** Results & key figures. results-14: lead + tile grid. results-04: planted-errors card + ranked list. */

export type Tile = { icon: string; label: string; value: string; ac?: boolean }

export function ResultsV14({ pill, lead, flow, tiles, p }: { pill: string; lead: string; flow: { icon: string; label: string }[]; tiles: Tile[]; p?: string }) {
  return (
    <Vx fam="results" p={p}>
      <div className="a-backdrop bd">
        <div className="a-card nest r14">
          <div className="l">
            <span className="a-pill ac">{pill}</span>
            <p className="a-quote">{lead}</p>
            <div className="fl">
              {flow.map(({ icon, label }, k) => (
                <Fragment key={k}>
                  {k > 0 && (
                    <svg className="ln" viewBox="0 0 100 12" preserveAspectRatio="none" aria-hidden="true">
                      <path className="flow" d="M2 6H98" vectorEffect="non-scaling-stroke" />
                    </svg>
                  )}
                  <span className="st">
                    <span className="a-chip sm">
                      <Ico n={icon} />
                    </span>
                    <span className="a-label">{label}</span>
                  </span>
                </Fragment>
              ))}
            </div>
          </div>
          <div className="g">
            {tiles.map((t) => (
              <div className={t.ac ? 'a-panel ac' : 'a-panel'} key={t.label}>
                <div className="top">
                  <span className="a-chip sm">
                    <Ico n={t.icon} />
                  </span>
                </div>
                <span className="a-label">{t.label}</span>
                <span className="a-mid">{t.value}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Vx>
  )
}

export type Ranked = { icon: string; label: string; value: string }

export function ResultsV04({ icon, label, pill, value, unit, caught, planted, foot, othersLabel, others, p }: {
  icon: string; label: string; pill: string; value: string; unit: string; caught: number; planted: number; foot: string; othersLabel: string; others: Ranked[]; p?: string
}) {
  return (
    <Vx fam="results" p={p}>
      <div className="a-backdrop bd">
        <div className="a-card">
          <div className="r04">
            <div>
              <div className="sb">
                <div className="a-row">
                  <span className="a-chip">
                    <Ico n={icon} />
                  </span>
                  <span className="a-label">{label}</span>
                </div>
                <span className="a-pill line">{pill}</span>
              </div>
              <span className="a-big" style={{ display: 'block', marginTop: 'var(--s4)' }}>
                {value}
                <small>{unit}</small>
              </span>
              <div className="err">
                {Array.from({ length: planted }, (_, k) => (
                  <span key={k} className={k < caught ? undefined : 'm'}>
                    <Ico n={k < caught ? 'tick' : 'x'} s />
                  </span>
                ))}
              </div>
              <div className="lg">
                <span className="a-row">
                  <i className="a-dot" />
                  <span className="a-small">Caught {caught}</span>
                </span>
                <span className="a-row">
                  <i className="a-dot" style={{ background: 'var(--warn)' }} />
                  <span className="a-small">Missed {planted - caught}</span>
                </span>
                <span className="a-small grow">Planted {planted}</span>
              </div>
              <div className="a-foot">
                <span className="a-small">{foot}</span>
              </div>
            </div>
            <div>
              <span className="a-label">{othersLabel}</span>
              {others.map((o, k) => (
                <div className="rk" key={o.label}>
                  <span className="a-label n">{k + 1}.</span>
                  <span className="a-chip sm">
                    <Ico n={o.icon} />
                  </span>
                  <span className="a-body grow">{o.label}</span>
                  <span className="a-title">{o.value}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** results-08: one list card, a row per figure; a figure can carry a tick strip (2 of 14). */
export type Row08 = { icon: string; label: string; note: string; value: string; small?: string; ticks?: [number, number] }

export function ResultsV08({ rows, p }: { rows: Row08[]; p?: string }) {
  return (
    <Vx fam="results" p={p}>
      <div className="r08 one">
        <div className="a-card">
          {rows.map((r) => (
            <div className="row" key={r.label}>
              <span className="a-chip">
                <Ico n={r.icon} />
              </span>
              <div className="a-stack grow">
                <span className="a-body ink">{r.label}</span>
                <span className="a-label">{r.note}</span>
              </div>
              <div className="v">
                {r.ticks ? (
                  <div className="tk" aria-hidden="true">
                    {Array.from({ length: r.ticks[1] }, (_, k) => <i key={k} className={k < r.ticks![0] ? 'on' : undefined} />)}
                  </div>
                ) : null}
                <span className="a-mid">
                  {r.value}
                  {r.small ? <small>{r.small}</small> : null}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** results-05: gauge metric cards, one designed chart per target (no gradients: solid accent strokes). */
const TICKS = Array.from({ length: 11 }, (_, k) => {
  const a = Math.PI - (k * Math.PI) / 10, c = Math.cos(a), s = Math.sin(a)
  return [100 + 96 * c, 104 - 96 * s, 100 + 88 * c, 104 - 88 * s]
})
export const R05 = {
  /** a flowing line between two icons, with a pill on it */
  path: (from: string, to: string, pill: string) => (
    <>
      <div className="path">
        <span className="a-chip round">
          <Ico n={from} />
        </span>
        <svg className="l" viewBox="0 0 100 12" preserveAspectRatio="none" aria-hidden="true">
          <path className="flow" d="M2 6H98" vectorEffect="non-scaling-stroke" />
        </svg>
        <span className="a-chip round">
          <Ico n={to} />
        </span>
      </div>
      <span className="a-pill line" style={{ position: 'absolute', left: '50%', top: 26, transform: 'translateX(-50%)' }}>
        <Ico n="timer" s />
        {pill}
      </span>
    </>
  ),
  /** a ticked half gauge filled to pct */
  gauge: (pct: number) => (
    <svg className="ch" viewBox="0 0 200 112" aria-hidden="true">
      {TICKS.map(([x1, y1, x2, y2], k) => <line key={k} x1={x1} y1={y1} x2={x2} y2={y2} stroke="var(--ink-3)" strokeOpacity=".35" strokeWidth="1.5" strokeLinecap="round" />)}
      <path d="M28 104a72 72 0 0 1 144 0" fill="none" stroke="var(--tile)" strokeWidth="14" strokeLinecap="round" />
      <path className="draw" d="M28 104a72 72 0 0 1 144 0" fill="none" stroke="var(--ac)" strokeWidth="14" strokeLinecap="round" pathLength={100} strokeDasharray={`${pct} 100`} />
    </svg>
  ),
  /** a full ring with an icon inside */
  ring: (icon: string) => (
    <>
      <svg className="ch" viewBox="0 0 200 112" aria-hidden="true">
        <circle cx="100" cy="56" r="46" fill="none" stroke="var(--ac-soft)" strokeWidth="10" />
        <circle className="draw" cx="100" cy="56" r="46" fill="none" stroke="var(--ac)" strokeWidth="10" strokeLinecap="round" pathLength={100} strokeDasharray="100 100" transform="rotate(-90 100 56)" />
      </svg>
      <div className="ring">
        <span className="a-chip round">
          <Ico n={icon} />
        </span>
      </div>
    </>
  ),
  /** two bars: now, and the target as a share of it */
  bars: (share: number, now: string, target: string, label: string) => (
    <svg className="ch" viewBox="0 0 200 124" aria-hidden="true">
      <rect x="30" y="8" width="56" height="96" rx="10" fill="var(--ink-3)" fillOpacity=".18" />
      <rect className="grow-b" x="114" y={104 - 96 * share} width="56" height={96 * share} rx="10" fill="var(--ac)" />
      <text x="58" y="122" textAnchor="middle" fontFamily="Inter" fontSize="11" fill="var(--ink-3)">{now}</text>
      <text x="142" y="122" textAnchor="middle" fontFamily="Inter" fontSize="11" fill="var(--ink-3)">{target}</text>
      <text x="142" y={96 - 96 * share} textAnchor="middle" fontFamily="Inter" fontSize="12" fill="var(--ac-ink)">{label}</text>
    </svg>
  ),
}

export function ResultsV05({ pill, cards, p }: { pill: string; cards: { icon: string; label: string; value: string; unit: string; viz: ReactNode }[]; p?: string }) {
  return (
    <Vx fam="results" p={p}>
      <div className="r05">
        {cards.map((c) => (
          <div className="a-card" key={c.label}>
            <div className="sb">
              <span className="a-chip">
                <Ico n={c.icon} />
              </span>
              <span className="a-pill ac">{pill}</span>
            </div>
            <span className="a-label" style={{ marginTop: 'var(--s4)' }}>{c.label}</span>
            <span className="a-big">
              {c.value}
              <small>{c.unit}</small>
            </span>
            <div className="viz">{c.viz}</div>
          </div>
        ))}
      </div>
    </Vx>
  )
}

/** results-06: dot-matrix figures, one panel per number; ten dots, as many filled as the number. */
export function ResultsV06({ items, p }: { items: { icon: string; label: string; value: string }[]; p?: string }) {
  return (
    <Vx fam="results" p={p}>
      <div className="a-card nest r06">
        <div className="grid">
          {items.map((x) => (
            <div className="a-panel" key={x.label}>
              <span className="a-chip sm">
                <Ico n={x.icon} />
              </span>
              <span className="a-label">{x.label}</span>
              <span className="a-big">{x.value}</span>
              <div className="dm" aria-hidden="true">
                {Array.from({ length: 10 }, (_, k) => (
                  <i key={k} className={k < +x.value ? 'on' : ''} />
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** results-01: one progress target with its bar and how it is checked, two smaller targets beside it. */
export function ResultsV01({ main, side, cta, p }: {
  main: { icon: string; title: string; value: number; unit: string; howLabel: string; how: string }
  side: { icon: string; label: string; value: string; unit: string; how: string; viz: 'bar' | 'ticks' }[]
  cta: { href: string; text: string }; p?: string
}) {
  return (
    <Vx fam="results" p={p}>
      <div className="a-card r01">
        <div className="main">
          <div className="sb">
            <div className="a-row">
              <span className="a-chip">
                <Ico n={main.icon} />
              </span>
              <span className="a-title">{main.title}</span>
            </div>
            <span className="a-pill ac">
              <Ico n="target" s />
              Target
            </span>
          </div>
          <span className="a-big">
            {main.value}
            <small>{main.unit}</small>
          </span>
          <div className="trk" aria-hidden="true">
            <i />
            <b />
          </div>
          <div className="a-foot">
            <span className="a-stack">
              <span className="a-label">{main.howLabel}</span>
              <span className="a-small">{main.how}</span>
            </span>
            <a className="a-btn" href={cta.href} target="_blank" rel="noreferrer">
              {cta.text} <Ico n="external" s />
            </a>
          </div>
        </div>
        <div className="side">
          {side.map((x) => (
            <div className="a-panel" key={x.label}>
              <div className="a-row">
                <span className="a-chip sm">
                  <Ico n={x.icon} />
                </span>
                <span className="a-label">{x.label}</span>
              </div>
              <span className="a-mid">
                {x.value}
                <small>{x.unit}</small>
              </span>
              {x.viz === 'bar' ? (
                <div className="day" aria-hidden="true">
                  <i />
                </div>
              ) : (
                <div className="sh" aria-hidden="true">
                  {[0, 1, 2, 3, 4].map((k) => (
                    <span className="a-chip" key={k}>
                      <Ico n="tick" />
                    </span>
                  ))}
                </div>
              )}
              <span className="a-small">{x.how}</span>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** results-07: four figures in one card, the real screen beside them in a phone frame (the board's wash and head dropped). */
export function ResultsV07({ items, image, p }: { items: { icon: string; label: string; value: string; unit?: string }[]; image: Img; p?: string }) {
  return (
    <Vx fam="results" p={p}>
      <div className="r07">
        <div className="a-glass">
          <div className="grid">
            {items.map((x) => (
              <div key={x.label}>
                <span className="a-chip sm">
                  <Ico n={x.icon} />
                </span>
                <span className="a-label">{x.label}</span>
                <span className="a-big">
                  {x.value}
                  {x.unit ? <small>{x.unit}</small> : null}
                </span>
              </div>
            ))}
          </div>
          <div className="a-phone">
            <img src={image.src} alt={image.alt} loading="lazy" />
          </div>
        </div>
      </div>
    </Vx>
  )
}

type Target10 = { icon: string; label: string; value: string; unit: string; how: string }
/** results-10: one hero target with a row of people, two smaller targets stacked beside it (days, and a start-to-flame path). */
export function ResultsV10({ main, days, path, cta, p }: {
  main: Target10 & { hit: number; of: number }; days: Target10 & { hit: number; of: number }; path: Target10 & { from: string; to: string }
  cta: { href: string; text: string }; p?: string
}) {
  return (
    <Vx fam="results" p={p}>
      <div className="r10">
        <div className="a-card main">
          <div className="sb">
            <div className="a-row">
              <span className="a-chip">
                <Ico n={main.icon} />
              </span>
              <span className="a-label">{main.label}</span>
            </div>
            <span className="a-pill ac">Pilot target</span>
          </div>
          <span className="a-big">
            {main.value}
            <small>{main.unit}</small>
          </span>
          <div className="ppl" aria-hidden="true">
            {Array.from({ length: main.of }, (_, k) => (
              <span className={k < main.hit ? 'a-chip' : 'a-chip off'} key={k}>
                <Ico n="user" />
              </span>
            ))}
          </div>
          <div className="a-foot">
            <span className="a-small">{main.how}</span>
            <a className="a-btn" href={cta.href} target="_blank" rel="noreferrer">
              {cta.text} <Ico n="external" s />
            </a>
          </div>
        </div>
        <div className="stk">
          <div className="a-card">
            <div className="sb">
              <span className="a-label">{days.label}</span>
              <span className="a-chip sm">
                <Ico n={days.icon} />
              </span>
            </div>
            <span className="a-big">
              {days.value}
              <small>{days.unit}</small>
            </span>
            <div className="days" aria-hidden="true">
              {Array.from({ length: days.of }, (_, k) => (
                <i className={k < days.hit ? 'on' : ''} key={k} />
              ))}
            </div>
            <span className="a-small">{days.how}</span>
          </div>
          <div className="a-card">
            <div className="sb">
              <span className="a-label">{path.label}</span>
              <span className="a-chip sm">
                <Ico n={path.icon} />
              </span>
            </div>
            <span className="a-big">
              {path.value}
              <small>{path.unit}</small>
            </span>
            <span className="a-small">{path.how}</span>
            <div className="path" aria-hidden="true">
              <span className="a-chip sm">
                <Ico n={path.from} />
              </span>
              <svg className="l" viewBox="0 0 100 12" preserveAspectRatio="none">
                <path className="flow" d="M2 6H98" vectorEffect="non-scaling-stroke" />
              </svg>
              <span className="a-chip sm">
                <Ico n={path.to} />
              </span>
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

const Homes = ({ homes: [icon, on, of] }: { homes: [string, number, number] }) => (
  <div className="hh">
    {Array.from({ length: of }, (_, k) => (
      <span className={k < on ? 'a-chip sm' : 'a-chip sm n'} key={k}>
        <Ico n={icon} />
      </span>
    ))}
  </div>
)
/** results-12: delta cards, the badge top right, the target, and a small chart of what changes (before vs target, empty days, homes). */
export type Viz12 = { cmp: [string, string, number] } | { days: number } | { homes: [string, number, number] }
export function ResultsV12({ cards, p }: { cards: { icon: string; pill: string; label: string; value: string; unit: string; viz: Viz12; foot: string; footIcons?: string[] }[]; p?: string }) {
  return (
    <Vx fam="results" p={p}>
      <div className="r12">
        {cards.map((c) => (
          <div className="a-card" key={c.label}>
            <div className="top">
              <span className="a-chip sm">
                <Ico n={c.icon} />
              </span>
              <span className="a-pill ac">{c.pill}</span>
            </div>
            <span className="a-label">{c.label}</span>
            <span className="a-big">
              {c.value}
              <small>{c.unit}</small>
            </span>
            <div className="viz" aria-hidden="true">
              {'cmp' in c.viz ? (
                <div className="cmp">
                  <div className="a-row">
                    <span className="a-label">Before</span>
                    <div className="a-bar g">
                      <i style={{ width: '100%' }} />
                    </div>
                    <span className="a-small">{c.viz.cmp[0]}</span>
                  </div>
                  <div className="a-row">
                    <span className="a-label">Target</span>
                    <div className="a-bar">
                      <i style={{ width: `${c.viz.cmp[2]}%` }} />
                    </div>
                    <span className="a-small">{c.viz.cmp[1]}</span>
                  </div>
                </div>
              ) : 'days' in c.viz ? (
                <div className="d14">{Array.from({ length: c.viz.days }, (_, k) => <i key={k} />)}</div>
              ) : (
                <Homes homes={c.viz.homes} />
              )}
            </div>
            <div className="a-foot">
              <span className="a-row" style={{ gap: 'var(--s2)' }}>
                {c.footIcons?.map((i) => <Ico key={i} n={i} s />)}
                <span className="a-small">{c.foot}</span>
              </span>
            </div>
          </div>
        ))}
      </div>
    </Vx>
  )
}
