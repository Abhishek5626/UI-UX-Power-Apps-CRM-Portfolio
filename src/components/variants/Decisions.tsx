import { useState, type ReactNode } from 'react'
import { Ico, Marked, Seg, Vx, Win, type Img } from './parts.tsx'

/** Design decisions. decisions-07: a rail of notes; the open note shows its figure, why, and where to see it. */

export type Note = { icon: string; title: string; screen: string; text: string; figure: ReactNode; sourceLabel: string; source: string }

/** A keyboard map, for a note whose evidence is a set of keys. */
export function Keys({ keys }: { keys: [string, string][] }) {
  return (
    <div className="a-panel keys">
      {keys.map(([k, v]) => (
        <div className="a-row" key={k}>
          <span className="kbd">{k}</span>
          <span className="a-small">{v}</span>
        </div>
      ))}
    </div>
  )
}

export function DecisionsV07({ title, notes, p }: { title: string; notes: Note[]; p?: string }) {
  const [on, setOn] = useState(0)
  return (
    <Vx fam="decisions" p={p}>
      <div className="x07">
        <div className="a-card rail">
          <div className="rh">
            <div className="a-row">
              <span className="a-chip sm">
                <Ico n="note" />
              </span>
              <span className="a-title">{title}</span>
            </div>
            <span className="a-pill">{notes.length} notes</span>
          </div>
          {notes.map((n, k) => (
            <button className={k === on ? 'r on' : 'r'} key={n.title} aria-pressed={k === on} onClick={() => setOn(k)}>
              <span className="a-chip sm">
                <Ico n={n.icon} />
              </span>
              <span className="a-stack">
                <span className="a-small">{n.title}</span>
                <span className="a-label">{n.screen}</span>
              </span>
              <span className="a-label">{k + 1}</span>
            </button>
          ))}
        </div>
        <div className="a-card">
          {notes.map((n, k) => (
            <div className="p" key={n.title} hidden={k !== on}>
              <div className="ph">
                <span className="a-pill ac">
                  <Ico n={n.icon} s />
                  {n.screen}
                </span>
                <span className="a-label">Note {k + 1}</span>
              </div>
              <div className="fit">{n.figure}</div>
              <div className="a-stack">
                <span className="a-title">{n.title}</span>
                <p className="a-small">{n.text}</p>
              </div>
              <div className="a-foot">
                <div className="src">
                  <span className="a-chip sm n">
                    <Ico n="eye" />
                  </span>
                  <div className="a-stack">
                    <span className="a-label">{n.sourceLabel}</span>
                    <span className="a-small">{n.source}</span>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** decisions-02: numbered pins on a real screen; the open note says what the part is, why, and the reference it came from (whole, in a frame). */
export type Pin = { n: number; x: number; y: number; icon: string; title: string; text: string; from: string; ref?: Img }
export function DecisionsV02({ screens, p }: { screens: { label: string; win: string; image: Img; phone?: boolean; pins: Pin[] }[]; p?: string }) {
  const [si, setSi] = useState(0)
  const [on, setOn] = useState(0)
  const s = screens[si]
  const n = s.pins[on] ?? s.pins[0]
  return (
    <Vx fam="decisions" p={p}>
      <div className="x02w">
        <Seg items={screens.map((x) => x.label)} on={si} set={(k) => { setSi(k); setOn(0) }} label="Screen" />
        <div className="x02">
          <div className="a-card nest">
            <Win label={s.win} className={s.phone ? 'phone' : ''}>
              <div className="shot">
                <img src={s.image.src} alt={s.image.alt} loading="lazy" />
                {s.pins.map((q, k) => (
                  <button key={q.n} className={k === on ? 'a-check pin on' : 'a-check pin'} style={{ left: `${q.x}%`, top: `${q.y}%` }} aria-label={`Part ${q.n}: ${q.title}`} aria-pressed={k === on} onClick={() => setOn(k)}>
                    {q.n}
                  </button>
                ))}
              </div>
            </Win>
          </div>
          <div className="a-card" aria-live="polite">
            <div className="pane">
              {n.ref ? (
                <div className="a-frame">
                  <img src={n.ref.src} alt={n.ref.alt} loading="lazy" />
                </div>
              ) : null}
              <div className="a-row ttl">
                <span className="a-chip">
                  <Ico n={n.icon} />
                </span>
                <div className="a-stack">
                  <span className="a-label">
                    Part {n.n} of {s.pins.length} · {s.label}
                  </span>
                  <span className="a-title">{n.title}</span>
                </div>
              </div>
              <p className="a-small">{n.text}</p>
              <div className="a-foot">
                <div className="a-stack">
                  <span className="a-label">Came from</span>
                  <span className="a-small">{n.from}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** decisions-04: a screen beside its numbered notes; the open note shows its words and swaps the screen. */
/** With `phone`: the screen in a phone frame, the open note's part ringed (`box`, % of the image), as the board's Veer version. */
export function DecisionsV04({ notes, phone, p }: {
  notes: { icon: string; title: string; text: string; from: string; win: string; image: Img; box?: { x: number; y: number; w: number; h: number } }[]; phone?: boolean; p?: string
}) {
  const [on, setOn] = useState(0)
  const cur = notes[on]
  return (
    <Vx fam="decisions" p={p}>
      <div className={phone ? 'x04' : 'x04 wide'}>
        <div className="ph">
          {phone ? (
            <div className="a-phone">
              <Marked image={cur.image} box={cur.box} />
            </div>
          ) : (
            <Win label={cur.win}>
              {cur.box ? <Marked image={cur.image} box={cur.box} /> : <img src={cur.image.src} alt={cur.image.alt} loading="lazy" />}
            </Win>
          )}
        </div>
        <div className="notes">
          {notes.map((x, k) => (
            <button className={k === on ? 'a-card nc on' : 'a-card nc'} key={x.title} aria-pressed={k === on} onClick={() => setOn(k)}>
              <div className="nh">
                <div className="a-row">
                  <span className={k === on ? 'a-chip' : 'a-chip n'}>
                    <Ico n={x.icon} />
                  </span>
                  <span className="a-title">{x.title}</span>
                </div>
                <span className={k === on ? 'a-check' : 'a-check off'}>{k + 1}</span>
              </div>
              {k === on ? (
                <div className="a-stack">
                  <p className="a-small">{x.text}</p>
                  <div className="src">
                    <Ico n="bulb" s />
                    <span className="a-label">{x.from}</span>
                  </div>
                </div>
              ) : null}
            </button>
          ))}
        </div>
      </div>
    </Vx>
  )
}
