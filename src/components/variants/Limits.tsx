import { useState, type ReactNode } from 'react'
import { Ico, Seg, Vx, Win, type Img } from './parts.tsx'

/** Challenges, limits and next steps. limits-05: limit cards with a quiet sketch. limits-12: limits meter + test cards. */

const G = { stroke: 'var(--ink-3)', strokeOpacity: 0.35 }

/** Quiet sketches for limit cards (viewBox 280 x 88). */
export const Sketch = {
  /** a short filled bar against a long track */
  bar: (at: number) => (
    <>
      <rect x="0" y="34" width="280" height="10" rx="5" fill="var(--tile)" />
      <rect x="0" y="34" width={280 * at} height="10" rx="5" fill="var(--ac)" fillOpacity=".55" />
      <path d={`M${280 * at} 22v34`} {...G} strokeDasharray="3 3" />
    </>
  ),
  /** n steps on a line, one highlighted */
  steps: (n: number, on: number) => (
    <>
      <path d="M14 40H266" stroke="var(--line)" strokeWidth="2" />
      {Array.from({ length: n }, (_, k) => (
        <circle key={k} cx={14 + (k * 252) / (n - 1)} cy="40" r="7" fill={k === on ? 'var(--ac)' : '#fff'} {...(k === on ? {} : G)} />
      ))}
    </>
  ),
  /** a page of lines turning into a short, clear card */
  doc: () => (
    <>
      <rect x="1" y="1" width="120" height="86" rx="10" fill="#fff" {...G} strokeDasharray="4 4" />
      <g {...G} strokeWidth="4" strokeLinecap="round">
        <path d="M16 22h70M26 36h80M26 50h50M16 64h40" />
      </g>
      <path d="M136 44h28" stroke="var(--line)" strokeWidth="2" />
      <rect x="176" y="18" width="102" height="52" rx="10" fill="#fff" stroke="var(--ac)" strokeOpacity=".5" />
      <g stroke="var(--ac)" strokeWidth="4" strokeLinecap="round">
        <path d="M190 36h60" strokeOpacity=".6" />
        <path d="M190 52h76" strokeOpacity=".3" />
      </g>
    </>
  ),
  /** rising bars, e.g. a growing daily count */
  rise: (n: number) => (
    <>
      {Array.from({ length: n }, (_, k) => {
        const h = 30 + (52 * k) / (n - 1)
        return <rect key={k} x={4 + (k * 272) / n} y={88 - h} width="18" height={h} rx="5" fill="var(--ac)" fillOpacity={0.25 + (0.6 * k) / (n - 1)} />
      })}
    </>
  ),
}

export type LimitCard = { icon: string; pill: { icon: string; text: string }; title: string; text: string; sketch: ReactNode }

export function LimitsV05({ icon, title, small, cards, p }: { icon: string; title: string; small: string; cards: LimitCard[]; p?: string }) {
  return (
    <Vx fam="limits" p={p}>
      <div className="x05">
        <div className="hd">
          <div className="a-row">
            <span className="a-chip">
              <Ico n={icon} />
            </span>
            <div className="a-stack">
              <div className="a-title">{title}</div>
              <div className="a-small">{small}</div>
            </div>
          </div>
        </div>
        <div className={cards.length === 4 ? 'grid two-by-two' : 'grid'}>
          {cards.map((c) => (
            <div className="a-card" key={c.title}>
              <div className="top">
                <span className="a-chip">
                  <Ico n={c.icon} />
                </span>
                <span className="a-pill line">
                  <Ico n={c.pill.icon} s />
                  {c.pill.text}
                </span>
              </div>
              <div className="a-title">{c.title}</div>
              <div className="a-small">{c.text}</div>
              <div className="vis">
                <svg viewBox="0 0 280 88" aria-hidden="true">
                  {c.sketch}
                </svg>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

type Row = { icon: string; text: string; status: string; tone: 'muted' | 'ac' | 'warn' }
type Test = { icon: string; pill: string; label: string; value: string; unit: string; people?: number; checks: { icon: string; text: string }[]; footLabel: string; foot: ReactNode; lift?: boolean }
const TONE = { muted: 'var(--ink-3)', ac: 'var(--ac)', warn: 'var(--warn)' }

export function LimitsV12({ limits, tests, p }: {
  limits: { icon: string; pill: string; label: string; title: string; rows: Row[]; foot: string }; tests: Test[]; p?: string
}) {
  return (
    <Vx fam="limits" p={p}>
      <div className="x12">
        <div className="grid">
          <div className="a-card">
            <div className="big">
              <span className="a-chip">
                <Ico n={limits.icon} />
              </span>
              <span className="a-pill">{limits.pill}</span>
            </div>
            <div className="a-label" style={{ marginTop: 'var(--s3)' }}>{limits.label}</div>
            <div className="a-title">{limits.title}</div>
            <div className="meter" style={{ margin: 'var(--s3) 0' }}>
              {limits.rows.map((r) => (
                <i key={r.text} style={{ background: TONE[r.tone], opacity: r.tone === 'muted' ? 0.35 : r.tone === 'warn' ? 0.7 : 1 }} />
              ))}
            </div>
            <div>
              {limits.rows.map((r) => (
                <div className="r" key={r.text}>
                  <span className="a-chip sm n">
                    <Ico n={r.icon} />
                  </span>
                  <span className="a-small">{r.text}</span>
                  <div className="st">
                    <i className="a-dot" style={{ background: TONE[r.tone] }} />
                    <span className="a-small">{r.status}</span>
                  </div>
                </div>
              ))}
            </div>
            <div className="a-foot">
              <span className="a-small">{limits.foot}</span>
            </div>
          </div>
          {tests.map((t) => (
            <div className={t.lift ? 'a-card lift' : 'a-card'} key={t.label}>
              <div className="big">
                <span className="a-chip">
                  <Ico n={t.icon} />
                </span>
                <span className={t.lift ? 'a-pill ac' : 'a-pill'}>{t.pill}</span>
              </div>
              <div className="a-label" style={{ marginTop: 'var(--s3)' }}>{t.label}</div>
              <div className="a-big">
                {t.value}
                <small>{t.unit}</small>
              </div>
              {t.people ? (
                <div className="ppl">
                  {Array.from({ length: t.people }, (_, k) => (
                    <span className="a-chip round sm" key={k}>
                      <Ico n="user" />
                    </span>
                  ))}
                </div>
              ) : null}
              <div className="ck">
                {t.checks.map((c) => (
                  <div className="a-row" key={c.text}>
                    <Ico n={c.icon} s />
                    <span className="a-small">{c.text}</span>
                  </div>
                ))}
              </div>
              <div className="a-foot">
                <span className="a-label">{t.footLabel}</span>
                {t.foot}
              </div>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** limits-07: a bento, a lead panel with the count, then one panel per item. */
export function LimitsV07({ lead, cards, p }: {
  lead: { icon: string; label: string; value: string; unit: string }; cards: { icon: string; pill: { icon: string; text: string }; title: string; text: string }[]; p?: string
}) {
  return (
    <Vx fam="limits" p={p}>
      <div className="x07">
        <div className="a-card nest">
          <div className="a-panel lead">
            <div className="top">
              <span className="a-chip">
                <Ico n={lead.icon} />
              </span>
            </div>
            <div className="a-label">{lead.label}</div>
            <div className="a-big">
              {lead.value}
              <small>{lead.unit}</small>
            </div>
            <div className="vis">
              <svg className="rings" viewBox="0 0 96 56" aria-hidden="true">
                {cards.map((_, k) => <circle key={k} cx={18 + k * 30} cy="28" r="16" fill="#fff" stroke="var(--ac)" strokeOpacity={0.7 - k * 0.2} />)}
              </svg>
            </div>
          </div>
          {cards.map((c) => (
            <div className="a-panel" key={c.title}>
              <div className="top">
                <span className="a-chip">
                  <Ico n={c.icon} />
                </span>
                <span className="a-pill line">
                  <Ico n={c.pill.icon} s />
                  {c.pill.text}
                </span>
              </div>
              <div className="a-title">{c.title}</div>
              <div className="a-small">{c.text}</div>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** limits-03: tabs between two lists (limits, then tests), a real screen in a window beside them. */
type Row03 = { icon: string; title: string; text: string; pill: { icon: string; text: string; ac?: boolean } }
export function LimitsV03({ tabs, side, p }: { tabs: { label: string; rows: Row03[] }[]; side: { win: string; image: Img; note: string }; p?: string }) {
  const [on, setOn] = useState(0)
  return (
    <Vx fam="limits" p={p}>
      <div className="x03">
        <div className="a-card">
          <div>
            <Seg items={tabs.map((t) => t.label)} on={on} set={setOn} label="Limits or tests" />
            {tabs.map((t, k) => (
              <div className="rows" key={t.label} hidden={k !== on}>
                {t.rows.map((r) => (
                  <div className="r" key={r.title}>
                    <span className="a-chip">
                      <Ico n={r.icon} />
                    </span>
                    <div className="a-stack">
                      <div className="a-title">{r.title}</div>
                      <div className="a-small">{r.text}</div>
                    </div>
                    <span className={r.pill.ac ? 'a-pill ac' : 'a-pill line'}>
                      <Ico n={r.pill.icon} s />
                      {r.pill.text}
                    </span>
                  </div>
                ))}
              </div>
            ))}
          </div>
          <div className="side">
            <Win label={side.win}>
              <img src={side.image.src} alt={side.image.alt} loading="lazy" />
            </Win>
            <div className="a-row" style={{ gap: 'var(--s2)' }}>
              <Ico n="info" s />
              <span className="a-label">{side.note}</span>
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** limits-01: a status list; the meter above counts the rows by their status. */
export function LimitsV01({ icon, title, small, meterLabel, rows, p }: {
  icon: string; title: string; small: string; meterLabel: string
  rows: { icon: string; title: string; text: string; pill: { icon: string; text: string; tone: 'muted' | 'ac' | 'warn' } }[]; p?: string
}) {
  const tone = { muted: 'var(--ink-3)', ac: 'var(--ac)', warn: 'var(--warn)' }
  return (
    <Vx fam="limits" p={p}>
      <div className="x01">
        <div className="a-card a-split">
          <div className="top">
            <div className="hd">
              <div className="a-row">
                <span className="a-chip">
                  <Ico n={icon} />
                </span>
                <div className="a-stack">
                  <div className="a-title">{title}</div>
                  <div className="a-small">{small}</div>
                </div>
              </div>
            </div>
            <div className="sum">
              <div className="a-row" style={{ justifyContent: 'space-between' }}>
                <span className="a-label">{meterLabel}</span>
                <span className="a-small">{rows.length} limits</span>
              </div>
              <div className="meter">
                {rows.map((r) => (
                  <i key={r.title} style={{ background: tone[r.pill.tone], opacity: r.pill.tone === 'muted' ? 0.35 : r.pill.tone === 'warn' ? 0.7 : 1 }} />
                ))}
              </div>
              <div className="lg">
                {rows.map((r) => (
                  <span className="a-label" key={r.title}>
                    <i className="a-dot" style={{ background: tone[r.pill.tone] }} />
                    {r.pill.text}
                  </span>
                ))}
              </div>
            </div>
          </div>
          <div className="rows">
            {rows.map((r) => (
              <div className="r" key={r.title}>
                <span className="a-chip">
                  <Ico n={r.icon} />
                </span>
                <div className="a-stack">
                  <div className="a-title">{r.title}</div>
                  <div className="a-small">{r.text}</div>
                </div>
                <span className={r.pill.tone === 'ac' ? 'a-pill ac' : 'a-pill line'}>
                  <Ico n={r.pill.icon} s />
                  {r.pill.text}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** limits-06: test cards in order, each with a step meter and what comes after it. */
export function LimitsV06({ tests, last, p }: { tests: { icon: string; title: string; text: string }[]; last: string; p?: string }) {
  return (
    <Vx fam="limits" p={p}>
      <div className="x06">
        <div className="grid">
          {tests.map((t, k) => (
            <div className="a-card" key={t.title}>
              <div className="top">
                <span className="a-chip">
                  <Ico n={t.icon} />
                </span>
                <div className="step">
                  <span className="a-label">
                    Test {k + 1} of {tests.length}
                  </span>
                  <div className="meter">
                    {tests.map((_, j) => (
                      <i key={j} style={{ background: j <= k ? 'var(--ac)' : 'var(--tile)' }} />
                    ))}
                  </div>
                </div>
              </div>
              <div className="a-title">{t.title}</div>
              <div className="a-small">{t.text}</div>
              <div className="a-foot">
                <span className="a-label">Then</span>
                <span className="a-row">
                  <span className="a-small">{tests[k + 1]?.title ?? last}</span>
                  <Ico n="arrow" s />
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** limits-08: two lists side by side with an arrow between, row for row. */
type Side08 = { icon: string; title: string; small: string; rows: { icon: string; label?: string; title: string; text: string }[] }
export function LimitsV08({ left, right, p }: { left: Side08; right: Side08; p?: string }) {
  const card = (s: Side08) => (
    <div className="a-card a-split">
      <div className="hd">
        <div className="a-row">
          <span className="a-chip">
            <Ico n={s.icon} />
          </span>
          <div className="a-stack">
            <div className="a-title">{s.title}</div>
            <div className="a-small">{s.small}</div>
          </div>
        </div>
      </div>
      <div className="rows">
        {s.rows.map((r) => (
          <div className="r" key={r.title + r.text}>
            <span className="a-chip">
              <Ico n={r.icon} />
            </span>
            <div className="a-stack">
              {r.label ? <div className="a-label">{r.label}</div> : null}
              <div className="a-title">{r.title}</div>
              <div className="a-small">{r.text}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
  return (
    <Vx fam="limits" p={p}>
      <div className="x08">
        <div className="pair">
          {card(left)}
          <div className="mid">
            <span className="a-chip round">
              <Ico n="arrow" />
            </span>
          </div>
          {card(right)}
        </div>
      </div>
    </Vx>
  )
}

/** limits-16: a ring of what is built beside the rows that are not real yet, each with its tag. The block head carries the words. */
export function LimitsV16({ ring, rows, p }: {
  ring: { icon: string; title: string; label: string; value: number; of: number; rest: string }
  rows: { icon: string; title: string; text: string; pill: { icon: string; text: string; ac?: boolean } }[]; p?: string
}) {
  const C = 2 * Math.PI * 48
  return (
    <Vx fam="limits" p={p}>
      <div className="x16">
        <div className="grid">
          <div className="a-card">
            <div className="hd">
              <div className="a-row">
                <span className="a-chip">
                  <Ico n={ring.icon} />
                </span>
                <div className="a-title">{ring.title}</div>
              </div>
            </div>
            <div className="ring">
              <div className="rw">
                <svg viewBox="0 0 120 120" aria-hidden="true">
                  <circle cx="60" cy="60" r="48" fill="none" stroke="var(--tile)" strokeWidth="12" />
                  <circle cx="60" cy="60" r="48" fill="none" stroke="var(--ac)" strokeWidth="12" strokeLinecap="round" strokeDasharray={`${(C * ring.value) / ring.of} ${C}`} transform="rotate(-90 60 60)" />
                </svg>
                <span className="c">
                  <Ico n={ring.icon} />
                </span>
              </div>
              <div className="lgv">
                <div className="a-label">{ring.label}</div>
                <div className="a-big">
                  {ring.value}
                  <small>of {ring.of}</small>
                </div>
                <span className="a-small">
                  <i className="a-dot" style={{ background: 'var(--tile)', boxShadow: 'inset 0 0 0 1px var(--line)' }} />
                  {ring.rest} {ring.of - ring.value}
                </span>
              </div>
            </div>
          </div>
          <div className="a-card a-split">
            <div className="rows">
              {rows.map((r) => (
                <div className="r" key={r.title}>
                  <span className="a-chip">
                    <Ico n={r.icon} />
                  </span>
                  <div className="a-stack">
                    <div className="a-title">{r.title}</div>
                    <div className="a-small">{r.text}</div>
                  </div>
                  <span className={r.pill.ac ? 'a-pill ac' : 'a-pill line'}>
                    <Ico n={r.pill.icon} s />
                    {r.pill.text}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}
