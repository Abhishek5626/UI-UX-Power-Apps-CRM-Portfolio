import { Ico, Vx, type Img } from './parts.tsx'

/** Who it is for. profile-12: the person beside what they need (picked needs are ticked). */

export type Need = { icon: string; text: string; picked?: boolean }

export function ProfileV12({ icon, title, body, image, footLabel, footPill, needsTitle, needsLabel, needs, p }: {
  icon: string; title: string; body: string; image: Img; footLabel: string; footPill: { icon: string; text: string }; needsTitle: string; needsLabel: string; needs: Need[]; p?: string
}) {
  return (
    <Vx fam="profile" p={p}>
      <div className="a-backdrop x-bd">
        <div className="x12">
          <div className="a-card x-col">
            <span className="a-chip">
              <Ico n={icon} />
            </span>
            <p className="a-title" style={{ marginTop: 'var(--s5)' }}>{title}</p>
            <p className="a-body" style={{ marginTop: 'var(--s1)' }}>{body}</p>
            <div className="a-frame crop">
              <img src={image.src} alt={image.alt} loading="lazy" />
            </div>
            <div className="a-foot x-end">
              <span className="a-label">{footLabel}</span>
              <span className="a-pill ac">
                <Ico n={footPill.icon} s />
                {footPill.text}
              </span>
            </div>
          </div>
          <div className="a-card x-col">
            <div className="x-hd">
              <span className="a-chip">
                <Ico n="target" />
              </span>
              <div className="a-stack">
                <p className="a-title">{needsTitle}</p>
                <p className="a-label">{needsLabel}</p>
              </div>
            </div>
            <div className="goals">
              {needs.map((n) => (
                <div className={n.picked ? 'goal a-panel ac' : 'goal a-panel'} key={n.text}>
                  {n.picked && (
                    <span className="a-check">
                      <Ico n="tick" s />
                    </span>
                  )}
                  <span className={n.picked ? 'a-chip round' : 'a-chip round n'}>
                    <Ico n={n.icon} />
                  </span>
                  <p className="a-title">{n.text}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** profile-09: two people, each beside the screen they meet, the whole screen in a 4px glass frame. */
export function ProfileV09({ people, p }: { people: { icon: string; title: string; label: string; text: string; image: Img }[]; p?: string }) {
  return (
    <Vx fam="profile" p={p}>
      <div className="x09">
        {people.map((x) => (
          <div className="a-card nest x-col" key={x.title}>
            <div className="a-frame glass media">
              <img src={x.image.src} alt={x.image.alt} loading="lazy" />
            </div>
            <div className="txt">
              <div className="x-hd">
                <span className="a-chip">
                  <Ico n={x.icon} />
                </span>
                <div className="a-stack">
                  <p className="a-title">{x.title}</p>
                  <p className="a-label">{x.label}</p>
                </div>
              </div>
              <p className="a-body" style={{ marginTop: 'var(--s4)' }}>{x.text}</p>
            </div>
          </div>
        ))}
      </div>
    </Vx>
  )
}

/** profile-13: the household in one glass container, a card of how its two vehicles differ, then each vehicle's own screen.
 *  The board's wash behind it is dropped (no backdrops). */
export function ProfileV13({ sides, rows, foot, p }: {
  sides: { icon: string; label: string; image: Img }[]; rows: { label: string; values: string[] }[]; foot: string; p?: string
}) {
  return (
    <Vx fam="profile" p={p}>
      <div className="a-glass x13">
        <div className="a-card x-col">
          <ul>
            {rows.map((r) => (
              <li key={r.label}>
                <span className="a-label">{r.label}</span>
                {r.values.map((v, k) => (
                  <span className="a-row" key={k}>
                    <Ico n={sides[k].icon} s />
                    <span className="a-small">{v}</span>
                  </span>
                ))}
              </li>
            ))}
          </ul>
          <div className="a-foot x-end">
            <span className="a-label">{foot}</span>
          </div>
        </div>
        {sides.map((s) => (
          <div className="shot" key={s.label}>
            <div className="a-row">
              <span className="a-chip sm">
                <Ico n={s.icon} />
              </span>
              <p className="a-title">{s.label}</p>
            </div>
            <div className="a-phone">
              <img src={s.image.src} alt={s.image.alt} loading="lazy" />
            </div>
          </div>
        ))}
      </div>
    </Vx>
  )
}

/** profile-14: number cards, each an icon, the big number, a grey line, then a small chart of it (a bar for a percentage).
 *  The board's "what it does" panel and source line are optional; its backdrop is dropped (no backdrops). */
export function ProfileV14({ cards, p }: { cards: { icon: string; value: string; unit?: string; text: string; bar?: number; panel?: { label: string; text: string }; src?: string }[]; p?: string }) {
  return (
    <Vx fam="profile" p={p}>
      <div className="x14 a-group">
        {cards.map((c) => (
          <div className="a-card" key={c.text}>
            <span className="a-chip">
              <Ico n={c.icon} />
            </span>
            <p className="a-big">
              {c.value}
              {c.unit ? <small>{c.unit}</small> : null}
            </p>
            <p className="a-body stat">{c.text}</p>
            {c.bar != null ? (
              <div className="viz" aria-hidden="true">
                <div className="a-bar">
                  <i style={{ width: `${c.bar}%` }} />
                </div>
              </div>
            ) : null}
            {c.panel ? (
              <div className="a-panel ac">
                <p className="a-label">{c.panel.label}</p>
                <p className="a-small" style={{ marginTop: 'var(--s1)' }}>{c.panel.text}</p>
              </div>
            ) : null}
            {c.src ? (
              <div className="src">
                <Ico n="book" s />
                <span className="a-label">{c.src}</span>
              </div>
            ) : null}
          </div>
        ))}
      </div>
    </Vx>
  )
}
