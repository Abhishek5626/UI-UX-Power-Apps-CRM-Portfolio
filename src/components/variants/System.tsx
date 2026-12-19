import { useState, type ReactNode } from 'react'
import { Ico, Logo, Seg, Vx } from './parts.tsx'

/** Design system. system-15: foundations bento + Figma/CSS name table with copy. system-11: component inventory cropped from real screens. */

export type Kpi = { icon: string; label: string; value: string; unit: string; viz: ReactNode; foot: string; pill?: string }
export type Token = { name: string; css: string; value: string }

/** Small visuals for foundation cards. */
export const Viz = {
  swatches: (hex: string[]) => <div className="dots">{hex.map((h) => <i key={h} style={{ background: h }} />)}</div>,
  spacing: (px: number[]) => <div className="bars">{px.map((h) => <i key={h} style={{ height: h }} />)}</div>,
  radii: (px: number[]) => <div className="rads">{px.map((r, k) => <i key={k} style={{ borderRadius: r }} />)}</div>,
  sizes: (px: number[]) => <div className="lad">{px.map((s) => <span key={s} style={{ font: `400 ${Math.max(s, 12)}px/1 var(--font-family)` }}>Aa</span>)}</div>,
}

function Copy({ text }: { text: string }) {
  const [done, setDone] = useState(false)
  return (
    <button
      className="a-pill line"
      onClick={() => {
        navigator.clipboard?.writeText(text).catch(() => {})
        setDone(true)
        setTimeout(() => setDone(false), 1200)
      }}
    >
      <Ico n="copy" s />
      <span>{done ? 'Copied' : 'Copy'}</span>
    </button>
  )
}

export function SystemV15({ kpis, title, text, tokens, p }: { kpis: Kpi[]; title: string; text: string; tokens: Token[]; p?: string }) {
  return (
    <Vx fam="system" p={p}>
      <div className="x15">
        <div className="kpis">
          {kpis.map((k) => (
            <div className="a-card col" key={k.label}>
              <div className="a-row kh">
                <span className="a-chip">
                  <Ico n={k.icon} />
                </span>
                <span className="a-label">{k.label}</span>
              </div>
              <span className="a-big">
                {k.value}
                <small>{k.unit}</small>
              </span>
              {k.viz}
              <div className="a-foot">
                <span className="a-small">{k.foot}</span>
                {k.pill ? <span className="a-pill">{k.pill}</span> : null}
              </div>
            </div>
          ))}
        </div>
        <div className="a-card names">
          <div className="a-row hdr">
            <span className="a-chip">
              <Logo n="figma" size={18} />
            </span>
            <div className="a-stack">
              <span className="a-title">{title}</span>
              <span className="a-small">{text}</span>
            </div>
          </div>
          <div className="tr th">
            <span className="a-row" style={{ gap: 8 }}>
              <Logo n="figma" size={14} />
              <span className="a-label">Figma variable</span>
            </span>
            <span className="a-label">CSS variable</span>
            <span className="a-label">Value</span>
            <span />
          </div>
          {tokens.map((t) => (
            <div className="tr" key={t.name}>
              <span className="a-row">
                <i className="sw" style={{ width: 24, height: 24, background: t.value }} />
                <span className="a-body">{t.name}</span>
              </span>
              <span className="a-small">{t.css}</span>
              <span className="a-small">{t.value}</span>
              <Copy text={t.css} />
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

/** A crop of a real screenshot: the window is w x h px; the image is scaled to imgW % and shifted by ml / mt %. */
// a part is either a crop of a screenshot or a live component (node)
export type Part = { label: string; screen: string; node?: ReactNode; src?: string; w?: number; h?: number; imgW?: number; ml?: number; mt?: number }

export function SystemV11({ title, text, pill, parts, p }: { title: string; text: string; pill: string; parts: Part[]; p?: string }) {
  return (
    <Vx fam="system" p={p}>
      <div className="a-card nest x11">
        <div className="hd">
          <div className="a-row hdr">
            <span className="a-chip">
              <Ico n="layers" />
            </span>
            <div className="a-stack">
              <span className="a-title">{title}</span>
              <span className="a-small">{text}</span>
            </div>
          </div>
          <span className="a-pill ac">{pill}</span>
        </div>
        <div className="grid">
          {parts.map((x) => (
            <div className="a-panel col" key={x.label}>
              <div className="stage">
                {x.node ?? (
                  <div className="crop" style={{ width: x.w, height: x.h }}>
                    <img src={x.src} alt={x.label} loading="lazy" style={{ width: `${x.imgW}%`, marginLeft: `${x.ml}%`, marginTop: `${x.mt}%` }} />
                  </div>
                )}
              </div>
              <div className="a-row ft">
                <span className="a-body">{x.label}</span>
                <span className="a-pill line">
                  <Ico n="window" s />
                  {x.screen}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Vx>
  )
}

// WCAG contrast ratio of two hex colours
const lum = (hex: string) => {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
}
export const ratio = (a: string, b: string) => {
  const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m)
  return (x + 0.05) / (y + 0.05)
}
export type Swatch = { name: string; hex: string }

/** system-07: contrast checker. Pick a text colour and a surface; the sample, the ratio and the WCAG levels update. */
export function SystemV07({ title, small, texts, surfaces, start, sample, p }: {
  title: string; small: string; texts: Swatch[]; surfaces: Swatch[]; start: [string, string]; sample: [string, string]; p?: string
}) {
  const [fg, setFg] = useState(texts.find((t) => t.name === start[0])!)
  const [bg, setBg] = useState(surfaces.find((t) => t.name === start[1])!)
  const r = ratio(fg.hex, bg.hex)
  const pills = (items: Swatch[], cur: Swatch, set: (s: Swatch) => void) => (
    <div className="pl">
      {items.map((s) => (
        <button className={s.name === cur.name ? 'a-pill ac' : 'a-pill line'} key={s.name} aria-pressed={s.name === cur.name} onClick={() => set(s)}>
          <i className="a-dot" style={{ background: s.hex, boxShadow: '0 0 0 1px var(--line)' }} />
          {s.name}
        </button>
      ))}
    </div>
  )
  return (
    <Vx fam="system" p={p}>
      <div className="a-card nest x07">
        <div className="col">
          <div className="a-row hdr">
            <span className="a-chip">
              <Ico n="eye" />
            </span>
            <div className="a-stack">
              <span className="a-title">{title}</span>
              <span className="a-small">{small}</span>
            </div>
          </div>
          <div className="a-stack gp">
            <span className="a-label">Text</span>
            {pills(texts, fg, setFg)}
          </div>
          <div className="a-stack gp">
            <span className="a-label">Surface</span>
            {pills(surfaces, bg, setBg)}
          </div>
        </div>
        <div className="a-panel col res" aria-live="polite">
          <div className="prev" style={{ background: bg.hex, color: fg.hex }}>
            <span className="a-title" style={{ color: 'inherit' }}>{sample[0]}</span>
            <span className="a-body" style={{ color: 'inherit' }}>{sample[1]}</span>
          </div>
          <div className="a-stack">
            <span className="a-label">Contrast ratio</span>
            <span className="a-big">
              {r.toFixed(1)}
              <small>: 1</small>
            </span>
          </div>
          <div className="pl">
            {([['Body text', 4.5], ['Large text', 3], ['AAA', 7]] as const).map(([t, need]) => (
              <span className={r >= need ? 'a-pill ac' : 'a-pill'} key={t}>
                <Ico n={r >= need ? 'tick' : 'x'} s />
                {t} {need}
              </span>
            ))}
          </div>
          <div className="a-foot">
            <span className="a-small">
              {fg.name} on {bg.name}
            </span>
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** system-14: lab report. Colour results (contrast on the surface each colour sits on, click to copy) and sizes against their minimum. */
export function SystemV14({ colours, sizes, p }: { colours: { name: string; hex: string; fg: string; bg: string }[]; sizes: { icon: string; label: string; px: number; min: number }[]; p?: string }) {
  const [copied, setCopied] = useState('')
  const copy = (hex: string) => {
    navigator.clipboard?.writeText(hex)
    setCopied(hex)
    setTimeout(() => setCopied(''), 1400)
  }
  return (
    <Vx fam="system" p={p}>
      <div className="x14">
        <div className="a-card col">
          <div className="a-row hdr">
            <span className="a-chip">
              <Ico n="eye" />
            </span>
            <div className="a-stack">
              <span className="a-title">Colour results</span>
              <span className="a-small">Contrast on the surface it sits on. Click a result to copy it.</span>
            </div>
          </div>
          <div className="list">
            {colours.map((c) => {
              const r = ratio(c.fg, c.bg)
              return (
                <button className="tr" key={c.name} onClick={() => copy(c.hex)} aria-label={`Copy ${c.hex}, ${c.name}, ${r.toFixed(1)} to 1`}>
                  <span className="aa" style={{ background: c.bg, color: c.fg }}>Aa</span>
                  <span className="a-stack">
                    <span className="a-body">{c.name}</span>
                    <span className="a-label">{copied === c.hex ? 'Copied' : c.hex}</span>
                  </span>
                  <span className="a-bar">
                    <i style={{ width: `${Math.min(r / 21, 1) * 100}%` }} />
                  </span>
                  <span className="a-body">{r.toFixed(1)} : 1</span>
                  <span className={r >= 4.5 ? 'a-pill ac' : 'a-pill'}>{r >= 4.5 ? 'AA' : 'Low'}</span>
                </button>
              )
            })}
          </div>
        </div>
        <div className="a-card col">
          <div className="a-row hdr">
            <span className="a-chip">
              <Ico n="ruler" />
            </span>
            <div className="a-stack">
              <span className="a-title">Size against the minimum</span>
              <span className="a-small">The tick marks the minimum; 100 px fills the track.</span>
            </div>
          </div>
          <div className="list">
            {sizes.map((s) => (
              <div className="sz" key={s.label}>
                <div className="a-row sp">
                  <span className="a-row nm">
                    <span className="a-chip sm n">
                      <Ico n={s.icon} />
                    </span>
                    <span className="a-body">{s.label}</span>
                  </span>
                  <span className="a-small">{s.px} px</span>
                </div>
                <div className="trk">
                  <div className="a-bar">
                    <i style={{ width: `${s.px}%` }} />
                  </div>
                  <u style={{ left: `${s.min}%` }} />
                </div>
                <span className="a-label">min {s.min} px</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Vx>
  )
}

/** A live widget in the variants' white card (20px in), for parts that are built, not pictured. */
export function SystemLive({ children, p }: { children: ReactNode; p?: string }) {
  return (
    <Vx fam="system" p={p}>
      <div className="a-card live">{children}</div>
    </Vx>
  )
}

/** system-06: one token card with tabs for colour, type, shape and space. */
export function SystemV06({ title, small, colours, type, shapes, space, spaceNote, p }: {
  title: string; small: string; colours: { name: string; hex: string; use: string }[]
  type: { name: string; size: number; line: number; weight: number; family: string; ac?: boolean }[]
  shapes: { name: string; px: number; use: string }[]; space: number[]; spaceNote: string; p?: string
}) {
  const [on, setOn] = useState(0)
  const tabs = ['Colour', 'Type', 'Shape', 'Space']
  return (
    <Vx fam="system" p={p}>
      <div className="a-card x06">
        <div className="hd">
          <div className="a-row hdr">
            <span className="a-chip">
              <Ico n="palette" />
            </span>
            <div className="a-stack">
              <span className="a-title">{title}</span>
              <span className="a-small">{small}</span>
            </div>
          </div>
          <Seg items={tabs} on={on} set={setOn} label="Token groups" />
        </div>
        {on === 0 ? (
          <div className="cgrid" role="tabpanel">
            <div className="strip" aria-hidden="true">
              {colours.map((c) => (
                <i key={c.name} style={{ background: c.hex }} />
              ))}
            </div>
            {colours.map((c) => (
              <div className="cr" key={c.name}>
                <i className="sw rd" style={{ width: 32, height: 32, background: c.hex }} />
                <div className="a-stack">
                  <span className="a-body">{c.name}</span>
                  <span className="a-label">
                    {c.hex} · {c.use}
                  </span>
                </div>
              </div>
            ))}
          </div>
        ) : on === 1 ? (
          <div role="tabpanel">
            <div className="tr th">
              <span className="a-label">Style</span>
              <span className="a-label">Size / line</span>
              <span className="a-label">Weight</span>
              <span className="a-label">Family</span>
            </div>
            {type.map((t) => (
              <div className="tr" key={t.name}>
                <span className="a-body">{t.name}</span>
                <span className="a-small">
                  {t.size} / {t.line}
                </span>
                <span className="a-small">{t.weight}</span>
                <span>
                  <span className={t.ac ? 'a-pill ac' : 'a-pill'}>{t.family}</span>
                </span>
              </div>
            ))}
          </div>
        ) : on === 2 ? (
          <div className="rrow" role="tabpanel">
            {shapes.map((s) => (
              <div className="rs" key={s.name}>
                <i style={{ borderRadius: s.px >= 999 ? 32 : s.px }} />
                <span className="a-body">{s.name}</span>
                <span className="a-label">{s.px >= 999 ? 'pill' : `${s.px} px`}</span>
                <span className="a-label">{s.use}</span>
              </div>
            ))}
          </div>
        ) : (
          <div role="tabpanel">
            <div className="sqrow">
              {space.map((s) => (
                <div className="sq" key={s}>
                  <i style={{ width: s * 3, height: s * 3 }} />
                  <span className="a-label">{s}</span>
                </div>
              ))}
            </div>
            <p className="a-small note">{spaceNote}</p>
          </div>
        )}
      </div>
    </Vx>
  )
}

/** system-10: the colour list with copy beside the type pair, then icons and motion rules stacked on the right. No backdrop. */
export function SystemV10({ title, small, colours, type, icons, iconsText, rules, p }: {
  title: string; small: string; colours: { name: string; value: string; use: string; swatch: string; copy?: boolean }[]
  type: { icon: string; label: string; text: string }[]; icons: { src: string; alt: string }[]; iconsText: string
  rules: { icon: string; title: string; text: string }[]; p?: string
}) {
  const [copied, setCopied] = useState('')
  const copy = (v: string) => { void navigator.clipboard?.writeText(v); setCopied(v) }
  return (
    <Vx fam="system" p={p}>
      <div className="x10">
        <div className="a-glass col">
          <div className="a-row hdr">
            <span className="a-chip">
              <Ico n="palette" />
            </span>
            <div className="a-stack">
              <span className="a-title">{title}</span>
              <span className="a-small">{small}</span>
            </div>
          </div>
          <div className="list">
            {colours.map((c) => (
              <div className="tr" key={c.name}>
                <i className="sw rd" style={{ width: 36, height: 36, background: c.swatch }} />
                <div className="a-stack">
                  <span className="a-body">{c.name}</span>
                  <span className="a-label">{c.value}</span>
                </div>
                <span className="a-small">{c.use}</span>
                {c.copy ? (
                  <button className="a-pill line" onClick={() => copy(c.value)} aria-label={`Copy ${c.value}`}>
                    <Ico n={copied === c.value ? 'check' : 'copy'} s />
                    <span>{copied === c.value ? 'Copied' : 'Copy'}</span>
                  </button>
                ) : (
                  <span />
                )}
              </div>
            ))}
          </div>
          <div className="a-foot">
            {type.map((t) => (
              <div className="a-row" key={t.label}>
                <span className="a-chip sm n">
                  <Ico n={t.icon} />
                </span>
                <div className="a-stack">
                  <span className="a-label">{t.label}</span>
                  <span className="a-body">{t.text}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
        <div className="side">
          <div className="a-glass">
            <div className="a-row">
              <span className="a-chip">
                <Ico n="grid" />
              </span>
              <span className="a-title">Icons</span>
            </div>
            <div className="a-row ir">
              {icons.map((x) => (
                <span className="a-chip" key={x.src}>
                  <img src={x.src} alt={x.alt} width={18} height={18} />
                </span>
              ))}
            </div>
            <p className="a-small">{iconsText}</p>
          </div>
          <div className="a-glass grow">
            <div className="a-row">
              <span className="a-chip">
                <Ico n="wave" />
              </span>
              <span className="a-title">Motion rules</span>
            </div>
            <div className="rules">
              {rules.map((r) => (
                <div className="rule" key={r.title}>
                  <span className="a-chip sm">
                    <Ico n={r.icon} />
                  </span>
                  <div className="a-stack">
                    <span className="a-body">{r.title}</span>
                    <span className="a-small">{r.text}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </Vx>
  )
}
