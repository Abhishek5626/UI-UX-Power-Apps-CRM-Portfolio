import { Fragment, type ReactNode } from 'react'
import { ShippedBadge } from '../components/ShippedBadge.tsx'
import { Ico } from '../components/variants/parts.tsx'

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

/** A chapter's title, as in Agentic AI: grey badge, h1-sized heading, larger body text.
 *  With `count` (round-10 headings-05): title with an "n of N" bar on the right, lead below, no badge. */
export function ChapterHead({ id, label, title, lead, count, p }: { id: string; label: string; title: string; lead: string; count?: [number, number]; p?: string }) {
  if (count)
    return (
      <section className="cs-block v10-ch vx" data-p={p} aria-labelledby={`${id}-title`}>
        <div className="tr">
          <h2 id={`${id}-title`} className="a-mid">
            {title}
          </h2>
          <span className="cnt">
            <span className="seg" aria-hidden="true">
              {Array.from({ length: count[1] }, (_, k) => <i key={k} className={k < count[0] ? 'on' : undefined} />)}
            </span>
            <span className="a-small">
              {count[0]} of {count[1]}
            </span>
          </span>
        </div>
        <p className="a-body ld">{lead}</p>
      </section>
    )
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

/** Header, then body text, then the image. With `icon` (round-10 headings-05): icon, title, body stacked.
 *  An empty title renders the figure alone, for a figure that already carries the words. */
export function Block({ id, title, text, ratios, figure, icon, p }: { id: string; title: string; text: string; ratios: string[]; figure?: ReactNode; icon?: string; p?: string }) {
  const body = (
    <div className="cs-block-body">
      {/* A figure (or an array of them) fills the image slots in order; empty slots stay as placeholders. */}
      {ratios.map((ratio, index) => {
        const slot = (Array.isArray(figure) ? figure : [figure])[index]
        return slot ? <Fragment key={index}>{slot}</Fragment> : <Blank ratio={ratio} key={index} />
      })}
    </div>
  )
  if (!title) return <section className="cs-block v10-b">{body}</section>
  return (
    <section className={icon ? 'cs-block v10-b' : 'cs-block'} aria-labelledby={id}>
      {icon ? (
        <div className="v10-bh vx" data-p={p}>
          <span className="a-chip sm">
            <Ico n={icon} />
          </span>
          <h3 id={id} className="a-title">
            {title}
          </h3>
          <p className="a-body">{text}</p>
        </div>
      ) : (
        <div className="cs-block-head">
          <h3 id={id} className="cs-h2">
            {title}
          </h3>
          <p className="cs-b1 cs-block-summary">{text}</p>
        </div>
      )}
      {body}
    </section>
  )
}
