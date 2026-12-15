import { useRef, useState, type CSSProperties, type MouseEvent, type ReactNode } from 'react'
import { ShippedBadge } from '../components/ShippedBadge.tsx'
import { Block, ChapterHead } from './caseStudyBlocks.tsx'
import './case-study-system.css'
import './case-study-type.css'
import './case-study-5.css'
import './case-study-18.css'

/** The concept case-study page (Agent Control Room and the projects after it): chapters as tabs, overview, sections, outcome. */
export type Chapter = { name: string; detail: string; id: string }
export type Section = { id: string; label: string; title: string; lead: string; blocks: { title: string; text: string; ratios: string[]; figure?: ReactNode }[] }
export type ConceptProps = {
  title: string
  summary: string
  meta: [string, string]
  prototype: string
  hero: ReactNode
  role: string
  glance: { summary: string; bento: ReactNode }
  chapters: Chapter[]
  sections: Section[]
  outcome: { lead: string; targets: ReactNode; demo: string; compromises: string; next: string; figures?: { demo?: ReactNode; compromises?: ReactNode; next?: ReactNode } }
  /** Page-level colours, e.g. --q-metric for the stat tiles, so each project keeps its own look. */
  theme?: CSSProperties
}

export function ConceptStudy({ title, summary, meta, prototype, hero, role, glance, chapters, sections, outcome, theme }: ConceptProps) {
  const rootRef = useRef<HTMLDivElement>(null)
  const [activeId, setActiveId] = useState(chapters[0].id)
  const nextChapter = chapters[chapters.findIndex(({ id }) => id === activeId) + 1]
  const section = sections.find(({ id }) => id === activeId)
  const [overviewId, outcomeId] = [chapters[0].id, chapters[chapters.length - 1].id]
  const p = overviewId.split('-')[0]

  // Chapters are tabs, and a link to one that isn't rendered would change the route.
  const onChapterLink = (event: MouseEvent) => {
    const href = (event.target as Element).closest('a')?.getAttribute('href')
    if (!chapters.some(({ id }) => `#${id}` === href)) return
    event.preventDefault()
    setActiveId(href!.slice(1))
    rootRef.current?.closest('.project-drawer-scroll')?.scrollTo(0, 0)
  }

  const prototypeLink = (
    <a className="cs-next-button ac-cta" href={prototype} target="_blank" rel="noreferrer">
      Try the live prototype
    </a>
  )

  return (
    <div ref={rootRef} className="cs-system q-page" style={theme} onClick={onChapterLink}>
      <div className="cs-shell">
        <nav className="cs-toc" aria-label="Case study sections">
          <ol className="cs-toc-list">
            {chapters.map(({ name, detail, id }, index) => {
              const current = id === activeId
              return (
                <li key={id} className={current ? 'is-current' : undefined}>
                  <a className="cs-toc-row" href={`#${id}`} aria-current={current ? 'page' : undefined}>
                    <span className="cs-toc-number">{index + 1}</span>
                    <span className="cs-toc-text">
                      <span className="cs-toc-name">{name}</span>
                      {current ? <span className="cs-toc-detail">{detail}</span> : null}
                    </span>
                  </a>
                </li>
              )
            })}
          </ol>
        </nav>

        <div className="cs-content">
          {/* The drawer is named by this heading, so every tab needs it. */}
          {activeId === overviewId ? (
            <div id={overviewId} className="cs-chapter">
              <section className="cs-opening" aria-labelledby="case-title">
                <div className="q-intro">
                  <header className="cs-opening-head">
                    <div className="cs-opening-copy">
                      <span className="cs-chapter-label">
                        <ShippedBadge>Concept case study</ShippedBadge>
                      </span>
                      <h1 id="case-title" className="cs-h1">
                        {title}
                      </h1>
                    </div>
                    <div className="cs-opening-meta">
                      <p className="cs-meta-title">{meta[0]}</p>
                      <p className="cs-meta-detail">{meta[1]}</p>
                    </div>
                  </header>
                  <p className="cs-b1 cs-opening-summary">{summary}</p>
                  {prototypeLink}
                </div>
                {hero}
              </section>
              <Block id={`${p}-role`} title="My role" text={role} ratios={[]} />
              <section className="cs-block" aria-labelledby={`${p}-glance`}>
                <div className="cs-block-head">
                  <h3 id={`${p}-glance`} className="cs-h2">
                    At a glance
                  </h3>
                  <p className="cs-b1 cs-block-summary">{glance.summary}</p>
                </div>
                <div className="q-bento">{glance.bento}</div>
              </section>
            </div>
          ) : (
            <h1 id="case-title" className="visually-hidden">
              {title}
            </h1>
          )}

          {section ? (
            <div id={section.id} className="cs-chapter">
              <ChapterHead id={section.id} label={section.label} title={section.title} lead={section.lead} />
              {section.blocks.map((block, index) => (
                <Block key={block.title} id={`${section.id}-${index}`} title={block.title} text={block.text} ratios={block.ratios} figure={block.figure} />
              ))}
            </div>
          ) : null}

          {activeId === outcomeId ? (
            <div id={outcomeId} className="cs-chapter">
              <ChapterHead
                id={outcomeId}
                label={`${String(chapters.length).padStart(2, '0')} Outcome`}
                title="Outcome"
                lead={outcome.lead}
              />
              <section className="cs-block" aria-labelledby={`${p}-targets`}>
                <div className="cs-block-head">
                  <h3 id={`${p}-targets`} className="cs-h2">
                    Targets
                  </h3>
                  <p className="cs-b1 cs-block-summary">This is a concept, so these are the targets a pilot would test, not measured results.</p>
                </div>
                <div className="q-bento">{outcome.targets}</div>
              </section>
              <Block
                id={`${p}-demo`}
                title="Demo"
                text={outcome.demo}
                ratios={outcome.figures?.demo ? ['auto'] : []}
                figure={outcome.figures?.demo}
              />
              <div className="ac-demo-link">{prototypeLink}</div>
              <Block
                id={`${p}-compromises`}
                title="Challenges and compromises"
                text={outcome.compromises}
                ratios={outcome.figures?.compromises ? ['auto'] : []}
                figure={outcome.figures?.compromises}
              />
              <Block
                id={`${p}-next`}
                title="What I would test next"
                text={outcome.next}
                ratios={outcome.figures?.next ? ['auto'] : []}
                figure={outcome.figures?.next}
              />
            </div>
          ) : null}

          {nextChapter ? (
            <nav className="cs-next" aria-label="Next chapter">
              <a className="cs-next-button" href={`#${nextChapter.id}`}>
                Next: {nextChapter.name}
              </a>
              <p className="cs-next-text">{nextChapter.detail}</p>
            </nav>
          ) : null}
        </div>
      </div>
    </div>
  )
}
