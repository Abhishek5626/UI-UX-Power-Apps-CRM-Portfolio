import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import { Icon } from './Icon.tsx'
import type { Tokens } from './types.ts'
import './case-kit.css'

/** The product's tokens as CSS custom properties, so the parts below render in the product's own colours. */
export function themeVars(t: Tokens) {
  const v: Record<string, string> = {}
  t.colors.forEach((g) => g.items.forEach((c) => { v[c.var] = c.hex }))
  t.radius.forEach((r) => { v[`--radius-${r.name}`] = `${r.px}px` })
  v['--ck-body'] = `"${t.fonts?.body ?? 'Inter'}", sans-serif`
  v['--ck-display'] = `"${t.fonts?.display ?? t.fonts?.body ?? 'Inter'}", serif`
  return v as CSSProperties
}

// Load the product's typefaces (Inter by default) only when a live system is on screen.
export function useInter(fonts: string[] = ['Inter']) {
  const key = fonts.join(',')
  useEffect(() => {
    for (const f of key.split(',')) {
      const id = 'ck-font-' + f.replace(/\W/g, '')
      if (document.getElementById(id)) continue
      document.head.append(Object.assign(document.createElement('link'), { id, rel: 'stylesheet', href: `https://fonts.googleapis.com/css2?family=${f.replace(/ /g, '+')}:wght@400;500;600;700&display=swap` }))
    }
  }, [key])
}

// WCAG contrast ratio between two hex colours.
export function contrast(a: string, b: string) {
  const lum = (hex: string) => {
    const [r, g, bl] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * bl
  }
  const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m)
  return (x + 0.05) / (y + 0.05)
}

function Shell({ tokens, children }: { tokens: Tokens; children: ReactNode }) {
  useInter(tokens.fonts ? [...new Set([tokens.fonts.body, tokens.fonts.display])] : undefined)
  return <div className="ck-sys" style={themeVars(tokens)}>{children}</div>
}

/** Colour, type and spacing as real, inspectable elements. */
export function Foundations({ tokens }: { tokens: Tokens }) {
  const [tab, setTab] = useState('Colour')
  const [copied, setCopied] = useState('')
  const [words, setWords] = useState('')
  const card = tokens.colors.flatMap((g) => g.items).find((c) => c.name === 'surface/card')?.hex ?? '#FFFFFF'
  const copy = (hex: string) => { navigator.clipboard?.writeText(hex).catch(() => {}); setCopied(hex); window.setTimeout(() => setCopied((c) => (c === hex ? '' : c)), 1300) }

  return (
    <Shell tokens={tokens}>
      <Tabs items={['Colour', 'Type', 'Spacing']} value={tab} onChange={setTab} />
      {tab === 'Colour' && (
        <div className="ck-pane">
          {tokens.colors.map((g) => (
            <div key={g.group} className="ck-group">
              <h5>{g.group}</h5>
              <div className="ck-swatches">
                {g.items.map((c) => {
                  const ink = /^(text|status\/.*\/fg)/.test(c.name) ? contrast(c.hex, card) : 0
                  return (
                    <button key={c.name} className="ck-swatch" onClick={() => copy(c.hex)} aria-label={`${c.name} ${c.hex}, copy`}>
                      <span className="ck-chipcolor" style={{ background: c.hex }}>
                        {ink > 0 && <em>{ink >= 4.5 ? 'AA' : 'AA large'} {ink.toFixed(1)}</em>}
                      </span>
                      <b>{c.name}</b>
                      <span className="ck-hex">{copied === c.hex ? <><Icon name="check" size={12} />Copied</> : c.hex}</span>
                      <small>{c.use}</small>
                    </button>
                  )
                })}
              </div>
            </div>
          ))}
        </div>
      )}
      {tab === 'Type' && (
        <div className="ck-pane">
          <label className="ck-try">
            <Icon name="sparkles" size={14} />
            <input value={words} onChange={(e) => setWords(e.target.value)} placeholder="Type your own words to try the scale" />
          </label>
          <div className="ck-type">
            {tokens.type.map((t) => (
              <div key={t.name} className="ck-type-row">
                <span><b>{t.name}</b><small>{(t.font === 'display' ? tokens.fonts?.display : tokens.fonts?.body) ?? 'Inter'} {t.weight} · {t.size}/{t.lh}</small></span>
                <span style={{ font: `${t.weight} ${t.size}px/${t.lh}px var(${t.font === 'display' ? '--ck-display' : '--ck-body'})` }}>{words || t.sample}</span>
              </div>
            ))}
          </div>
        </div>
      )}
      {tab === 'Spacing' && (
        <div className="ck-pane ck-space">
          <div>
            <h5>Space</h5>
            {tokens.space.map((v) => (
              <div key={v} className="ck-space-row"><code>space/{v}</code><i style={{ width: v * 4 }} /><small>{v}px</small></div>
            ))}
          </div>
          <div>
            <h5>Radius</h5>
            <div className="ck-radii">
              {tokens.radius.map((r) => (
                <div key={r.name}><i style={{ borderRadius: Math.min(r.px, 36) }} /><code>radius/{r.name}</code><small>{r.px > 100 ? 'pill' : `${r.px}px`}</small></div>
              ))}
            </div>
          </div>
        </div>
      )}
    </Shell>
  )
}

function Tabs({ items, value, onChange }: { items: string[]; value: string; onChange: (v: string) => void }) {
  const row = useRef<HTMLDivElement>(null)
  const [ink, setInk] = useState({ x: 0, w: 0 })
  useLayoutEffect(() => {
    const b = row.current?.querySelector<HTMLElement>('[aria-selected="true"]')
    if (b) setInk({ x: b.offsetLeft, w: b.offsetWidth })
  }, [value])
  return (
    <div className="ck-tabs" role="tablist" ref={row}>
      {items.map((t) => <button key={t} role="tab" aria-selected={t === value} onClick={() => onChange(t)}>{t}</button>)}
      <span className="ck-ink" style={{ translate: `${ink.x}px 0`, width: ink.w }} aria-hidden="true" />
    </div>
  )
}

/** The words each part shows. Defaults are Agent Control Room's; another project passes its own in its case-data JSON. */
const P1_COPY = {
  button: ['Rerun', 'Rerunning', 'Edit'],
  status: [['success', 'Success'], ['running', 'Running'], ['failed', 'Failed'], ['needs-review', 'Needs review']],
  chips: [['All', 1284], ['Failed', 12], ['Needs review', 7]] as [string, number][],
  tabs: ['Output', 'Input', 'Raw'],
  verdict: [['circle-check', 'Correct', 'success'], ['circle-minus', 'Partly correct', 'needs-review'], ['circle-x', 'Wrong', 'failed']],
  checks: ['Facts match the sources', 'Tone fits the customer', 'Refund policy followed'],
  nav: [['house', 'Home', 0], ['play', 'Runs', 0], ['inbox', 'Review queue', 3], ['bell', 'Alerts', 2]] as [string, string, number][],
  search: 'Search runs, agents, tasks',
  meta: [['clock', '1m 11s'], ['bot', 'Agent: All']],
}
export type Copy = Partial<typeof P1_COPY>

/** The component set, working: every part responds the way it does in the product. */
export function Components({ tokens, copy }: { tokens: Tokens; copy?: Copy }) {
  const C = { ...P1_COPY, ...copy }
  const [chip, setChip] = useState(C.chips[1][0])
  const [tab, setTab] = useState(C.tabs[0])
  const [checks, setChecks] = useState([true, true, false])
  const [verdict, setVerdict] = useState(1)
  const [nav, setNav] = useState((C.nav.find((x) => x[2] > 0) ?? C.nav[0])[1])
  const [busy, setBusy] = useState(false)
  const rerun = () => { setBusy(true); window.setTimeout(() => setBusy(false), 1400) }

  return (
    <Shell tokens={tokens}>
      <div className="ck-parts">
        <Part title="Button" hint={`Primary for the one main action, secondary for the rest. Click ${C.button[0]}.`}>
          <div className="ck-row">
            <button className="ck-btn primary" onClick={rerun} disabled={busy}><span className={busy ? 'ck-spin' : ''}><Icon name="rotate-ccw" /></span>{busy ? C.button[1] : C.button[0]}</button>
            <button className="ck-btn">{C.button[2]}</button>
            <button className="ck-btn" disabled>Disabled</button>
          </div>
        </Part>
        <Part title="Status pill" hint="Colour, dot and word together, never colour alone.">
          <div className="ck-row">{C.status.map(([k, l]) => <span key={k} className="ck-pill" style={{ color: `var(--status-${k}-fg)`, background: `var(--status-${k}-bg)` }}><i />{l}</span>)}</div>
        </Part>
        <Part title="Filter chip" hint="Pick one; the selected chip turns solid.">
          <div className="ck-row">
            {C.chips.map(([l, n]) => (
              <button key={l} className="ck-fchip" aria-pressed={chip === l} onClick={() => setChip(l)}>{l}<em>{n}</em></button>
            ))}
          </div>
        </Part>
        <Part title="Tab" hint="The underline slides and matches the label width.">
          <Tabs items={C.tabs} value={tab} onChange={setTab} />
        </Part>
        <Part title="Review option" hint="Single choice. Focus one and press 1, 2 or 3.">
          <div className="ck-options" role="radiogroup" aria-label="Verdict" onKeyDown={(e) => { if ('123'.includes(e.key)) setVerdict(+e.key - 1) }}>
            {C.verdict.map(([icon, l, tone], i) => (
              <button key={l} role="radio" aria-checked={verdict === i} onClick={() => setVerdict(i)}>
                <span style={{ color: `var(--status-${tone}-fg)`, display: 'flex' }}><Icon name={icon} /></span>{l}<kbd>{i + 1}</kbd>
              </button>
            ))}
          </div>
        </Part>
        <Part title="Checkbox" hint="The tick draws itself in.">
          <div className="ck-checks">
            {C.checks.map((l, i) => (
              <label key={l}><input type="checkbox" checked={checks[i]} onChange={() => setChecks((c) => c.map((x, j) => (j === i ? !x : x)))} /><span className="ck-box-check" />{l}</label>
            ))}
          </div>
        </Part>
        <Part title="Nav item" hint="Sidebar navigation with count badges. Click one.">
          <div className="ck-nav">
            {C.nav.map(([icon, l, n]) => (
              <button key={l} aria-current={nav === l || undefined} onClick={() => setNav(l)}>
                <Icon name={icon} /><span>{l}</span>{n > 0 && <b>{n}</b>}
              </button>
            ))}
          </div>
        </Part>
        <Part title="Search and meta chips" hint="Focus the field to see the accent ring.">
          <label className="ck-search"><Icon name="search" /><input placeholder={C.search} /><kbd>⌘K</kbd></label>
          <div className="ck-row">
            <span className="ck-meta"><Icon name={C.meta[0][0]} size={14} />{C.meta[0][1]}</span>
            <span className="ck-meta"><Icon name={C.meta[1][0]} size={14} />{C.meta[1][1]}<Icon name="chevron-down" size={14} /></span>
            <span className="ck-avatar">AK</span>
          </div>
        </Part>
      </div>
    </Shell>
  )
}

function Part({ title, hint, children }: { title: string; hint: string; children: ReactNode }) {
  return (
    <section className="ck-part">
      <header><h5>{title}</h5><small>{hint}</small></header>
      <div className="ck-part-body">{children}</div>
    </section>
  )
}
