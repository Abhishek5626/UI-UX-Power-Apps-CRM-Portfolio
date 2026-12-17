import type { ReactNode } from 'react'
import { Ico, Vx } from '../components/variants/parts.tsx'
import { Lozenge } from '../components/Lozenge.tsx'

/** The "Why I decided this" callout, with one decision and its reasoning. */
export function DecisionNote({
  decision,
  assumption = false,
  children,
}: {
  decision: string
  assumption?: boolean
  children: ReactNode
}) {
  const label = 'Why I decided this'
  return (
    <aside className="cs-decision" aria-label={label}>
      <p className="cs-decision-label">
        <span className="cs-marker" aria-hidden="true">
          i
        </span>
        {label}
        {assumption ? <Lozenge appearance="moved" className="cs-tag cs-tag-soft">Assumption</Lozenge> : null}
      </p>
      <div className="cs-decision-body">
        <p className="cs-h4">{decision}</p>
        <div className="cs-decision-why">{children}</div>
      </div>
    </aside>
  )
}

export function ShowAll({
  open,
  label,
  controls,
  onToggle,
}: {
  open: boolean
  label: string
  controls: string
  onToggle: () => void
}) {
  return (
    <button
      type="button"
      className="cs-show-all"
      aria-expanded={open}
      aria-controls={controls}
      onClick={onToggle}
    >
      {open ? 'Show fewer' : label}
      <svg width="10" height="10" viewBox="0 0 10 10" fill="none" aria-hidden="true">
        <path
          d={open ? 'M2 6.5 5 3.5 8 6.5' : 'M2 3.5 5 6.5 8 3.5'}
          stroke="currentColor"
          strokeWidth="1.2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </button>
  )
}

/* ---- Agentic AI (CS4) on the round-10 shell: a live part in a plain white card, and the work studies' note card ---- */
/** A built part (diagram, demo) in a white card. Not inside .vx, so the atoms' reset leaves its own styles alone. */
export function Live({ children, scroll }: { children: ReactNode; scroll?: string }) {
  return scroll ? (
    <div className="cs4-live fg-scroll" tabIndex={0} role="region" aria-label={scroll}>
      {children}
    </div>
  ) : (
    <div className="cs4-live">{children}</div>
  )
}

/** The work studies' "Why I decided this" card (wk-why), here for any labelled note; `tag` adds a pill such as Assumption. */
export function Note({ label, icon = 'idea', tag, title, points, children }: { label?: string; icon?: string; tag?: string; title?: string; points?: string[]; children?: ReactNode }) {
  return (
    <Vx fam="work" p="saga">
      <aside className="a-card wk-d wk-why" aria-label={label}>
        {label ? (
          <span className="a-row">
            <span className="a-chip sm">
              <Ico n={icon} />
            </span>
            <span className="a-label">{label}</span>
            {tag ? <span className="a-pill line">{tag}</span> : null}
          </span>
        ) : null}
        {title ? <p className="a-title">{title}</p> : null}
        {points ? (
          <ul className="wk-pts">
            {points.map((t) => (
              <li key={t} className="a-row">
                <span className="a-check">
                  <Ico n="tick" s />
                </span>
                <span className="a-small">{t}</span>
              </li>
            ))}
          </ul>
        ) : null}
        {children}
      </aside>
    </Vx>
  )
}

/** One v10 block: every figure gets an auto slot. */
export const blk = (title: string, icon: string, text: string, ...figs: ReactNode[]) => ({ title, icon, text, ratios: figs.map(() => 'auto'), figure: figs.length > 1 ? figs : figs[0] })
