import { useRef, useState, type ReactNode } from 'react'
import { Ico, Seg, Vx, Win, type Img } from './parts.tsx'

/** Feedback & testimonials. feedback-16: rounds summary, the latest quote, and the screen after it. */

export function FeedbackV16({ rounds, latest, after, p }: {
  rounds: string[]
  latest: { round: number; tag: { icon: string; text: string }; quote: string; who: string; project: string; changed: string }
  after: { label: string; win: string; image: Img; caption: string }
  p?: string
}) {
  return (
    <Vx fam="feedback" p={p}>
      <div className="a-backdrop f16-bd">
        <div className="f16">
          <article className="a-card k">
            <div className="a-row">
              <span className="a-chip sm">
                <Ico n="loop" />
              </span>
              <span className="a-label">Rounds of feedback</span>
            </div>
            <span className="a-big">
              {rounds.length}
              <small>rounds</small>
            </span>
            <div className="f16-seg" aria-hidden="true" style={{ gridTemplateColumns: `repeat(${rounds.length},1fr)` }}>
              {rounds.map((r) => (
                <i key={r} />
              ))}
            </div>
            <ul>
              {rounds.map((r, k) => (
                <li className="a-row" key={r}>
                  <span className="a-check">
                    <Ico n="tick" s />
                  </span>
                  <span className="a-small">{r}</span>
                  <span className="a-label f16-r">R{k + 1}</span>
                </li>
              ))}
            </ul>
          </article>
          <article className="a-card q">
            <div className="a-row sp">
              <span className="a-pill ac">
                <Ico n="star" s />
                Latest · round {latest.round}
              </span>
              <span className="a-pill line">
                <Ico n={latest.tag.icon} s />
                {latest.tag.text}
              </span>
            </div>
            <div className="a-row f16-qt">
              <span className="a-chip sm n">
                <Ico n="quote" />
              </span>
              <p className="a-quote">“{latest.quote}”</p>
            </div>
            <div className="a-row">
              <span className="a-av">
                <Ico n="user" s />
              </span>
              <div className="a-stack" style={{ gap: 4 }}>
                <span className="a-small">{latest.who}</span>
                <span className="a-label">{latest.project}</span>
              </div>
            </div>
            <div className="a-panel f16-ch">
              <div className="a-row fb-ch">
                <span className="a-chip sm">
                  <Ico n="spark" />
                </span>
                <div className="a-stack">
                  <span className="a-label">What changed</span>
                  <p className="a-small">{latest.changed}</p>
                </div>
              </div>
            </div>
          </article>
          <article className="a-card nest s">
            <div className="a-row f16-sh">
              <span className="a-chip sm n">
                <Ico n="image" />
              </span>
              <span className="a-label">{after.label}</span>
            </div>
            <Win label={after.win}>
              <img src={after.image.src} alt={after.image.alt} loading="lazy" />
            </Win>
            <p className="a-small f16-sh">{after.caption}</p>
          </article>
        </div>
      </div>
    </Vx>
  )
}

/** feedback-11: a numbered list of rounds beside the open one: what I showed, what was said, what changed, and the screen (before / after where there is one). */
export function FeedbackV11({ rounds, p }: { rounds: { title: string; icon: string; showed: string; feedback: string; changed: string; before?: ReactNode; after: ReactNode }[]; p?: string }) {
  const [on, setOn] = useState(0)
  const [side, setSide] = useState(1)
  const r = rounds[on]
  const go = (k: number) => {
    setOn(k)
    setSide(1)
  }
  return (
    <Vx fam="feedback" p={p}>
      <div className="f11 cc">
        <div className="a-card mid">
          <div className="f11-list">
            {rounds.map((x, k) => (
              <button className={k === on ? 'f11-it on' : 'f11-it'} key={x.title} aria-pressed={k === on} onClick={() => go(k)}>
                <span className="f11-n">{k + 1}</span>
                <span className={k === on ? 'a-chip sm' : 'a-chip sm n'}>
                  <Ico n={x.icon} />
                </span>
                <span className="a-small f11-t">{x.title}</span>
              </button>
            ))}
          </div>
        </div>
        <div className="a-card qt">
          <div className="f11-d">
            <div className="a-row sp">
              <span className="a-pill ac">
                <Ico n={r.icon} s />
                Round {on + 1} of {rounds.length} · {r.title}
              </span>
              {r.before ? <Seg items={['Before', 'After']} on={side} set={setSide} label="Before or after" /> : null}
            </div>
            <div className="a-panel f11-b">
              <span className="a-chip sm n">
                <Ico n="window" />
              </span>
              <div className="a-stack">
                <span className="a-label">What I showed</span>
                <p className="a-small">{r.showed}</p>
              </div>
            </div>
            <div className="a-panel f11-b">
              <span className="a-chip sm n">
                <Ico n="chat" />
              </span>
              <div className="a-stack">
                <span className="a-label">The reviewer said</span>
                <p className="a-quote">“{r.feedback}”</p>
              </div>
            </div>
            <div className="f11-ar">
              <Ico n="arrow" s />
            </div>
            <div className="a-panel f11-b">
              <span className="a-chip sm">
                <Ico n="spark" />
              </span>
              <div className="a-stack">
                <span className="a-label">What changed</span>
                <p className="a-body">{r.changed}</p>
              </div>
            </div>
            <div className="a-frame glass f11-img">{side === 0 && r.before ? r.before : r.after}</div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** feedback-05: the rounds as a sideways carousel of cards (what was shown, the reviewer's words, what changed), with dots and arrows. */
export type Round05 = { icon: string; pill: string; media: ReactNode; quote: string; changedLabel: string; changed: string; who: string; whoLabel: string }
export function FeedbackV05({ rounds, p }: { rounds: Round05[]; p?: string }) {
  const track = useRef<HTMLDivElement>(null)
  const [at, setAt] = useState(0)
  const onScroll = () => {
    const t = track.current
    if (!t) return
    const max = t.scrollWidth - t.clientWidth
    setAt(max > 0 ? Math.round((t.scrollLeft / max) * (rounds.length - 1)) : 0)
  }
  const go = (d: number) => {
    const t = track.current, c = t?.firstElementChild as HTMLElement | null
    if (t && c) t.scrollBy({ left: d * (c.offsetWidth + 16), behavior: 'smooth' })
  }
  return (
    <Vx fam="feedback" p={p}>
      <div className="f05">
        <div className="a-row sp f05-ctl">
          <div className="f05-dots" aria-hidden="true">
            {rounds.map((r, k) => (
              <i className={k === at ? 'on' : ''} key={r.pill} />
            ))}
          </div>
          <div className="a-row">
            <button className="a-btn ghost f05-nav" aria-label="Previous round" onClick={() => go(-1)}>
              <Ico n="back" s />
            </button>
            <button className="a-btn ghost f05-nav" aria-label="Next round" onClick={() => go(1)}>
              <Ico n="arrow" s />
            </button>
          </div>
        </div>
        <div className="track" ref={track} onScroll={onScroll}>
          {rounds.map((r, k) => (
            <article className="a-card nest c" key={r.pill}>
              <div className="a-row sp">
                <div className="a-row">
                  <span className="a-chip">
                    <Ico n={r.icon} />
                  </span>
                  <span className="a-label">
                    {k + 1} of {rounds.length}
                  </span>
                </div>
                <span className="a-pill line">
                  <Ico n="clock" s />
                  {r.pill}
                </span>
              </div>
              <div className="a-frame f05-crop">{r.media}</div>
              <p className="a-quote">“{r.quote}”</p>
              <div className="a-row fb-ch">
                <span className="a-chip sm">
                  <Ico n="spark" />
                </span>
                <div className="a-stack">
                  <span className="a-label">{r.changedLabel}</span>
                  <p className="a-small">{r.changed}</p>
                </div>
              </div>
              <div className="a-foot">
                <div className="a-row">
                  <span className="a-av">
                    <Ico n="user" s />
                  </span>
                  <div className="a-stack" style={{ gap: 4 }}>
                    <span className="a-small">{r.who}</span>
                    <span className="a-label">{r.whoLabel}</span>
                  </div>
                </div>
              </div>
            </article>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** feedback-10: one round at a time (switch above): the reviewer's words centred, what changed, then before and after, whole.
 *  The board's blurred photo behind the card is dropped (no backdrops). */
export type Round10 = { tag: string; icon: string; quote: string; who: string; whoLabel: string; changed: string; before: Img; after: Img; wide?: boolean }
export function FeedbackV10({ rounds, p }: { rounds: Round10[]; p?: string }) {
  const [on, setOn] = useState(0)
  const r = rounds[on]
  return (
    <Vx fam="feedback" p={p}>
      <div className="f10w">
        <Seg items={rounds.map((x) => x.tag)} on={on} set={setOn} label="Review round" />
        <article className="a-card f10" key={r.tag} role="tabpanel" aria-label={r.tag}>
          <div className="w">
            <div className="a-row sp">
              <span className="a-pill ac">
                <Ico n={r.icon} s />
                Round {on + 1} · {r.tag}
              </span>
              <span className="a-chip sm n">
                <Ico n="quote" />
              </span>
            </div>
            <p className="a-quote">“{r.quote}”</p>
            <div className="a-row">
              <span className="a-av">
                <Ico n="user" s />
              </span>
              <div className="a-stack" style={{ gap: 4 }}>
                <span className="a-small">{r.who}</span>
                <span className="a-label">{r.whoLabel}</span>
              </div>
            </div>
            <div className="a-div" />
            <div className="a-row fb-ch">
              <span className="a-chip sm">
                <Ico n="spark" />
              </span>
              <div className="a-stack">
                <span className="a-label">What changed</span>
                <p className="a-small">{r.changed}</p>
              </div>
            </div>
            <div className={r.wide ? 'pair wide' : 'pair'}>
              {[['Before', 'back', r.before], ['After', 'spark', r.after]].map(([l, i, im]) => (
                <div className="a-stack" key={l as string}>
                  <span className="a-row lab">
                    <Ico n={i as string} s />
                    <span className="a-label">{l as string}</span>
                  </span>
                  <div className="a-frame glass f10-crop">
                    <img src={(im as Img).src} alt={(im as Img).alt} loading="lazy" />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </article>
      </div>
    </Vx>
  )
}
