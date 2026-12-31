import { useState } from 'react'
import { Ico, Marked, Seg, Vx, Win, onKey, type Img } from './parts.tsx'

/** Inspiration & references. inspiration-03: screen switcher, each reference beside the part it became.
 *  inspiration-16: one board image, then the sources as numbered rows. */

export type Ref = { src: string; app: string; take: string; part: string; alt?: string }
export type Screen = { key: string; label: string; icon: string; image: Img; refs: Ref[] }

export function InspirationV03({ title, small, source, product, screens, p }: { title: string; small: string; source: string; product: string; screens: Screen[]; p?: string }) {
  const [on, setOn] = useState(screens[0].key)
  return (
    <Vx fam="inspiration" p={p}>
      <div className="a-card nest x03 wide">
        <div className="x03-hd">
          <div className="a-row">
            <span className="a-chip">
              <Ico n="layers" />
            </span>
            <div className="a-stack">
              <span className="a-title">{title}</span>
              <span className="a-small">{small}</span>
            </div>
          </div>
          <div className="a-row">
            <span className="a-pill line">
              <Ico n="search" s />
              {source}
            </span>
            <div className="a-seg" role="tablist">
              {screens.map((s) => (
                <b key={s.key} className={s.key === on ? 'on' : ''} role="tab" aria-selected={s.key === on} tabIndex={0} onClick={() => setOn(s.key)} onKeyDown={onKey(() => setOn(s.key))}>
                  <Ico n={s.icon} s />
                  {s.label}
                </b>
              ))}
            </div>
          </div>
        </div>
        {screens.map((s) => (
          <div className="x03-p" key={s.key} hidden={s.key !== on}>
            <div className="a-panel x03-prod">
              <div className="a-row">
                <span className="a-chip sm">
                  <Ico n={s.icon} />
                </span>
                <span className="a-label">
                  {product ? `${product} · ${s.label}` : s.label}
                </span>
              </div>
              <Win label={product ? `${product} · ${s.label}` : s.label}>
                <img src={s.image.src} alt={s.image.alt} loading="lazy" />
              </Win>
            </div>
            <div className="x03-g">
              {s.refs.map((r) => (
                <div className="a-panel x03-t" key={r.src}>
                  <div className="a-frame x03-ph">
                    <img src={r.src} alt={r.alt ?? `${r.app} screen`} loading="lazy" />
                  </div>
                  <div className="a-stack">
                    <span className="a-title">{r.app}</span>
                    <span className="a-small">{r.take}</span>
                  </div>
                  <span className="a-pill ac">
                    <Ico n="link" s />
                    {r.part}
                  </span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </Vx>
  )
}

export type Row = { src: string; app: string; text: string; icon: string; part: string }

export function InspirationV16({ image, imageLabel, count, countLabel, label, rows, p }: { image: Img; imageLabel: string; count: string; countLabel: string; label: string; rows: Row[]; p?: string }) {
  return (
    <Vx fam="inspiration" p={p}>
      <div className="a-card nest x16 wide">
        <div className="a-panel x16-s">
          <div className="a-row">
            <span className="a-chip sm">
              <Ico n="images" />
            </span>
            <span className="a-label">{imageLabel}</span>
          </div>
          <div className="a-frame x16-im">
            <img src={image.src} alt={image.alt} loading="lazy" />
          </div>
        </div>
        <div className="x16-l">
          <div className="a-row x16-top">
            <span className="a-chip">
              <Ico n="layers" />
            </span>
            <div className="a-stack">
              <span className="a-mid">
                {count}
                <small>{countLabel}</small>
              </span>
              <span className="a-label">{label}</span>
            </div>
          </div>
          {rows.map((r, k) => (
            <div className="x16-r" key={`${r.app}-${k}`}>
              <span className="x16-n">{k + 1}</span>
              <div className="a-frame x16-th">
                <img src={r.src} alt={r.app} loading="lazy" />
              </div>
              <div className="a-stack">
                <span className="a-title">{r.app}</span>
                <span className="a-small">{r.text}</span>
              </div>
              <span className="a-row x16-part">
                <span className="a-chip sm">
                  <Ico n={r.icon} />
                </span>
                <span className="a-small">{r.part}</span>
              </span>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** inspiration-09: a reference and what it became, as a pair; the switch above picks the reference. */
export type Pair = { app: string; icon: string; ref: Img; result: Img; box?: { x: number; y: number; w: number; h: number }; idea: string; became: string }
export function InspirationV09({ pairs, product, label, p }: { pairs: Pair[]; product: string; label: string; p?: string }) {
  const [on, setOn] = useState(0)
  const x = pairs[on]
  return (
    <Vx fam="inspiration" p={p}>
      <div className="x09w">
        <Seg items={pairs.map((r) => r.app)} on={on} set={setOn} label={label} />
        <div className="a-card nest x09-c" aria-live="polite">
          <div className="a-row x09-h">
            <span className="a-chip">
              <Ico n={x.icon} />
            </span>
            <div className="a-stack">
              <span className="a-label">
                Reference {on + 1} of {pairs.length}
              </span>
              <span className="a-title">{x.app}</span>
            </div>
          </div>
          <div className="a-panel x09-pair">
            <div className="x09-s">
              <span className="a-label">{x.app}</span>
              <div className="a-frame glass x09-ph">
                <Marked image={x.ref} />
              </div>
            </div>
            <span className="a-chip sm n x09-ar">
              <Ico n="arrow" />
            </span>
            <div className="x09-s">
              <span className="a-label">{product}</span>
              <div className="a-frame glass x09-ph">
                <Marked image={x.result} box={x.box} />
              </div>
            </div>
          </div>
          <p className="a-small x09-t">{x.idea}</p>
          <div className="a-foot x09-f">
            <span className="a-label">Became</span>
            <span className="a-pill ac">
              <Ico n={x.icon} s />
              {x.became}
            </span>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** inspiration-15: the count by screen on top, one card per screen with its reference thumbnails; the picked screen lists
 *  what each of its references gave. */
export type Ref15 = { image: Img; app: string; take: string }
export function InspirationV15({ label, total, unit, screens, p }: { label: string; total: number; unit: string; screens: { label: string; icon: string; refs: Ref15[] }[]; p?: string }) {
  const [on, setOn] = useState(0)
  const s = screens[on]
  return (
    <Vx fam="inspiration" p={p}>
      <div className="a-card x15-top">
        <div className="a-row">
          <span className="a-chip">
            <Ico n="search" />
          </span>
          <div className="a-stack">
            <span className="a-label">{label}</span>
            <div className="a-big">
              {total}
              <small>{unit}</small>
            </div>
          </div>
        </div>
        <div className="x15-r">
          <div className="x15-bar" aria-hidden="true">
            {screens.map((x, k) => (
              <i key={x.label} style={{ flex: x.refs.length, opacity: [1, 0.75, 0.5, 0.3][k] ?? 0.3 }} />
            ))}
          </div>
          <div className="x15-lgs">
            {screens.map((x) => (
              <span className="a-row x15-lg" key={x.label}>
                <span className="a-chip sm n">
                  <Ico n={x.icon} />
                </span>
                <span className="a-small">{x.label}</span>
                <span className="a-label">{x.refs.length}</span>
              </span>
            ))}
          </div>
        </div>
      </div>
      <div className="x15">
        {screens.map((x, k) => (
          <button className={k === on ? 'a-card x15-c on' : 'a-card x15-c'} key={x.label} aria-pressed={k === on} onClick={() => setOn(k)}>
            <span className="a-row x15-hd">
              <span className="a-chip sm">
                <Ico n={x.icon} />
              </span>
              <span className="a-label">{x.label}</span>
            </span>
            <span className="a-big">
              {x.refs.length}
              <small>references</small>
            </span>
            <span className="x15-th">
              {x.refs.map((r) => (
                <span className="a-frame x15-ph" key={r.image.src}>
                  <img src={r.image.src} alt={r.image.alt} loading="lazy" />
                </span>
              ))}
            </span>
            <span className="a-small">{x.refs.map((r) => r.app).join(', ')}</span>
          </button>
        ))}
      </div>
      <div className="a-card x15-d" aria-live="polite">
        <span className="a-label">
          {s.label} · {s.refs.length} references
        </span>
        {s.refs.map((r) => (
          <div className="x15-dr" key={r.image.src}>
            <span className="a-frame x15-ph">
              <img src={r.image.src} alt={r.image.alt} loading="lazy" />
            </span>
            <span className="a-stack">
              <span className="a-title">{r.app}</span>
              <span className="a-small">{r.take}</span>
            </span>
          </div>
        ))}
      </div>
    </Vx>
  )
}
