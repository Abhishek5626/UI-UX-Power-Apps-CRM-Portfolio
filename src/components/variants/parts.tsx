import type { ReactNode } from 'react'
import './variants.css'

/** Shared bits for the round-10 variant components. Everything renders inside a .vx wrapper, so the atoms never leak. */
export type Img = { src: string; alt: string }

export function Ico({ n, s }: { n: string; s?: boolean }) {
  return (
    <svg className={s ? 'a-ico s' : 'a-ico'} aria-hidden="true">
      <use href={`/variants/icons.svg#${n}`} />
    </svg>
  )
}

export function Logo({ n, size }: { n: string; size?: number }) {
  return (
    <svg className="a-logo" aria-hidden="true" style={size ? { width: size, height: size } : undefined}>
      <use href={`/variants/logos.svg#${n}`} />
    </svg>
  )
}

/** The scoped wrapper: atoms under .vx, the family's own CSS under .vx-<family>; `p` picks the project accent. */
export function Vx({ fam, p = 'acr', children }: { fam: string; p?: string; children: ReactNode }) {
  return (
    <div className={`vx vx-${fam}`} data-p={p}>
      {children}
    </div>
  )
}

/** macOS-style window for app screenshots and recordings. */
export function Win({ label, children, className = '' }: { label: string; children: ReactNode; className?: string }) {
  return (
    <div className={`a-win ${className}`}>
      <div className="bar">
        <i />
        <i />
        <i />
        <span>{label}</span>
      </div>
      {children}
    </div>
  )
}

/** Enter / Space activate a non-button control, like a click. */
export const onKey = (go: () => void) => (e: { key: string; preventDefault: () => void }) => {
  if (e.key === 'Enter' || e.key === ' ') {
    e.preventDefault()
    go()
  }
}

/** The atoms' segmented switch, as tabs. */
export function Seg({ items, on, set, label }: { items: string[]; on: number; set: (k: number) => void; label: string }) {
  return (
    <div className="a-seg" role="tablist" aria-label={label}>
      {items.map((t, k) => (
        <b key={k} className={k === on ? 'on' : ''} role="tab" aria-selected={k === on} tabIndex={0} onClick={() => set(k)} onKeyDown={onKey(() => set(k))}>
          {t}
        </b>
      ))}
    </div>
  )
}

/** A whole screenshot in its frame, with an optional ring round one part (box in % of the image's width and height). */
export function Marked({ image, box }: { image: Img; box?: { x: number; y: number; w: number; h: number } }) {
  return (
    <span className="a-mark">
      <img src={image.src} alt={image.alt} loading="lazy" />
      {box
        ? // four frosted strips around the part (round 14, m10): above, below, left and right of it
          [
            { left: 0, right: 0, top: 0, height: `${box.y}%` },
            { left: 0, right: 0, top: `${box.y + box.h}%`, bottom: 0 },
            { left: 0, width: `${box.x}%`, top: `${box.y}%`, height: `${box.h}%` },
            { left: `${box.x + box.w}%`, right: 0, top: `${box.y}%`, height: `${box.h}%` },
          ].map((st, k) => <i key={k} style={st} />)
        : null}
    </span>
  )
}
