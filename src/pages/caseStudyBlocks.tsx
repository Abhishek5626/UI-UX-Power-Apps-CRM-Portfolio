import { Fragment, type ReactNode } from 'react'
import { ShippedBadge } from '../components/ShippedBadge.tsx'

/** Chapter head, text-and-figure block, metric tile and empty image slot, shared by the case studies on the cs-system layout. */
export function Blank({ ratio }: { ratio: string }) {
  return <div className="cs-media q-blank" style={{ aspectRatio: ratio }} aria-hidden="true" />
}

export function Metric({ value, label, art }: { value: string; label: string; art?: ReactNode }) {
  return (
    <div className="q-metric">
      <strong>{value}</strong>
      {art}
      <span>{label}</span>
    </div>
  )
}

/** A chapter's title, as in Agentic AI: grey badge, h1-sized heading, larger body text. */
export function ChapterHead({ id, label, title, lead }: { id: string; label: string; title: string; lead: string }) {
  return (
    <section className="cs-block" aria-labelledby={`${id}-title`}>
      <div className="cs-block-head">
        <span className="cs-chapter-label">
          <ShippedBadge>{label}</ShippedBadge>
        </span>
        <h2 id={`${id}-title`} className="cs-h1">
          {title}
        </h2>
        <p className="cs-b1 cs-block-summary">{lead}</p>
      </div>
    </section>
  )
}

/** Header, then body text, then the image. */
export function Block({ id, title, text, ratios, figure }: { id: string; title: string; text: string; ratios: string[]; figure?: ReactNode }) {
  return (
    <section className="cs-block" aria-labelledby={id}>
      <div className="cs-block-head">
        <h3 id={id} className="cs-h2">
          {title}
        </h3>
        <p className="cs-b1 cs-block-summary">{text}</p>
      </div>
      <div className="cs-block-body">
        {/* A figure (or an array of them) fills the image slots in order; empty slots stay as placeholders. */}
        {ratios.map((ratio, index) => {
          const slot = (Array.isArray(figure) ? figure : [figure])[index]
          return slot ? <Fragment key={index}>{slot}</Fragment> : <Blank ratio={ratio} key={index} />
        })}
      </div>
    </section>
  )
}
