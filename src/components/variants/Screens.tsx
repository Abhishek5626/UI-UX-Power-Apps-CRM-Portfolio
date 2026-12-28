import { useState } from 'react'
import { Ico, Vx, Win, onKey, type Img } from './parts.tsx'

/** Screens showcase. screens-02: numbered flow + one recording. screens-03: phone + moments + filmstrip. */

export type Step = { icon: string; title: string; text: string; video?: { src: string; label: string }; image?: Img; caption?: string; phone?: boolean }

export function ScreensV02({ icon, title, small, win, steps, cta, p }: {
  icon: string; title: string; small: string; win: string; steps: Step[]; cta?: { href: string; text: string }; p?: string
}) {
  const [cur, setCur] = useState(0)
  const s = steps[cur]
  return (
    <Vx fam="screens" p={p}>
      <div className="a-backdrop x02-bd">
        <div className="x02">
          <div className="a-glass x02-list">
            <div className="hd">
              <span className="a-chip">
                <Ico n={icon} />
              </span>
              <div className="a-stack">
                <span className="a-title">{title}</span>
                <span className="a-small">{small}</span>
              </div>
            </div>
            {steps.map((x, k) => (
              <button className={k === cur ? 'x02-step on' : 'x02-step'} data-tab key={x.title} aria-selected={k === cur} onClick={() => setCur(k)} onKeyDown={onKey(() => setCur(k))}>
                <span className="a-chip">
                  <Ico n={x.icon} />
                </span>
                <span className="a-stack">
                  <span className="a-title">{x.title}</span>
                  <span className="a-small">{x.text}</span>
                </span>
              </button>
            ))}
            {cta ? (
              <a className="a-btn" href={cta.href} target="_blank" rel="noreferrer">
                {cta.text} <Ico n="external" s />
              </a>
            ) : null}
          </div>
          <div className="a-glass x02-main">
            {s.phone && s.image ? (
              <div className="x02-ph">
                <div className="a-phone">
                  <img key={s.image.src} src={s.image.src} alt={s.image.alt} loading="lazy" />
                </div>
              </div>
            ) : (
            <Win label={win}>
                {s.video ? <video key={s.video.src} src={s.video.src} muted loop playsInline autoPlay aria-label={s.video.label} /> : s.image ? <img key={s.image.src} src={s.image.src} alt={s.image.alt} loading="lazy" /> : null}
              </Win>
            )}
            <div className="x02-foot">
              <div className="x02-cap">
                <span className="a-chip sm n">
                  <Ico n={s.video ? 'play' : s.icon} />
                </span>
                <span className="a-small">{s.video?.label ?? s.caption}</span>
                <span className="a-label">
                  Step {cur + 1} of {steps.length}
                </span>
              </div>
              <div className="x02-seg">
                {steps.map((x, k) => (
                  <i key={x.title} className={k > cur ? 'off' : ''} />
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

export type Shot = { image: Img; label: string; icon: string; title: string; text: string }

export function ScreensV03({ icon, title, small, shots, p }: { icon: string; title: string; small: string; shots: Shot[]; p?: string }) {
  const [cur, setCur] = useState(0)
  const s = shots[cur]
  return (
    <Vx fam="screens" p={p}>
      <div className={shots.length < 4 ? 'a-card x03 two' : 'a-card x03'}>
        <div>
          <div className="a-phone">
            <img src={s.image.src} alt={s.image.alt} loading="lazy" />
          </div>
        </div>
        <div className="x03-right">
          <div className="hd">
            <span className="a-chip">
              <Ico n={icon} />
            </span>
            <div className="a-stack">
              <span className="a-title">{title}</span>
              <span className="a-small">{small}</span>
            </div>
          </div>
          <div className="x03-cap">
            <div className="x03-mo">
              {shots.map((x, k) => (
                <span className={k === cur ? 'on' : ''} key={x.label}>
                  <span className="a-chip sm">
                    <Ico n={x.icon} />
                  </span>
                  <span className="a-label" style={{ color: 'inherit' }}>
                    {x.label}
                  </span>
                </span>
              ))}
            </div>
            <span className="a-label" style={{ marginTop: 'var(--s4)' }}>
              Screen {cur + 1} of {shots.length} · {s.label}
            </span>
            <span className="a-mid">{s.title}</span>
            <p className="a-body">{s.text}</p>
          </div>
          <div className="x03-strip">
            {shots.map((x, k) => (
              <button className={k === cur ? 'x03-th on' : 'x03-th'} data-tab key={x.label} aria-pressed={k === cur} onClick={() => setCur(k)}>
                <span className="a-frame">
                  <img src={x.image.src} alt={x.image.alt} loading="lazy" />
                </span>
                <span className="a-label">{x.label}</span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </Vx>
  )
}
