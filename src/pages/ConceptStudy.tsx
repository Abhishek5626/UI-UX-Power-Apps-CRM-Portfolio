import { useEffect, useRef, useState, type CSSProperties, type MouseEvent, type ReactNode } from 'react'
import { ShippedBadge } from '../components/ShippedBadge.tsx'
import { Block, ChapterHead } from './caseStudyBlocks.tsx'
import { Ico, Logo } from '../components/variants/parts.tsx'
import './case-v10.css'
import './case-v10-dark.css'
import './case-v10-motion.css'
import { watchReading } from './v10Motion.ts'
import './case-study-system.css'
import './case-study-type.css'
import './case-study-5.css'
import './case-study-18.css'

/** The concept case-study page (Agent Control Room and the projects after it): chapters as tabs, overview, sections, outcome. */
export type Chapter = { name: string; detail: string; id: string }
export type Section = { id: string; label: string; title: string; lead: string; blocks: { title: string; text: string; ratios: string[]; figure?: ReactNode; icon?: string }[] }
export type ConceptProps = {
  title: string
  summary: string
  meta: [string, string]
  /** Work studies (shipped client work) have no prototype; without one the opening button and the last "Try it" card drop. */
  prototype?: string
  hero: ReactNode
  role?: string
  /** `more`: blocks after At a glance in the first chapter (Agentic AI, whose first chapter carries the situation). */
  glance: { summary: string; bento: ReactNode; more?: Section['blocks'] }
  chapters: Chapter[]
  sections: Section[]
  /** Without an outcome the last chapter is an ordinary section (work studies: their results are real, not concept targets). */
  outcome?: { lead: string; targets: ReactNode; demo: string; compromises: string; next: string; figures?: { demo?: ReactNode; compromises?: ReactNode; next?: ReactNode } }
  /** Page-level colours, e.g. --q-metric for the stat tiles, so each project keeps its own look. */
  theme?: CSSProperties
  /** Round-10 look (opening-10, headings-05, icon block heads, prev/next cards): the variant accent key, e.g. 'acr'.
   *  `tools` fills the role bar; `icons` maps the shell's own blocks (glance, targets, demo, compromises, next). */
  v10?: { p: string; tools: { logo?: string; label: string }[]; icons: Record<string, string>; heroLabel: string; badge?: ReactNode; metaIcons?: [string, string] }
}

export function ConceptStudy({ title, summary, meta, prototype, hero, role, glance, chapters, sections, outcome, theme, v10 }: ConceptProps) {
  const rootRef = useRef<HTMLDivElement>(null)
  const [activeId, setActiveId] = useState(chapters[0].id)
  const nextChapter = chapters[chapters.findIndex(({ id }) => id === activeId) + 1]
  const section = sections.find(({ id }) => id === activeId)
  const [overviewId, outcomeId] = [chapters[0].id, outcome ? chapters[chapters.length - 1].id : undefined]
  const p = overviewId.split('-')[0]
  const at = chapters.findIndex(({ id }) => id === activeId)
  const prevChapter = at > 0 ? chapters[at - 1] : undefined
  // v10 props for the shared heads: icon per block, an "n of N" count per chapter.
  const vh = (icon: string | undefined) => (v10 ? { icon: icon ?? 'spark', p: v10.p } : {})
  const count = (): { count?: [number, number]; p?: string } => (v10 ? { count: [at + 1, chapters.length], p: v10.p } : {})

  // v10 nav: minutes per chapter from its words (200 a minute) plus half a minute per figure, and how far the reader is through this one.
  const words = (...t: string[]) => t.join(' ').split(/\s+/).filter(Boolean).length
  const mins = chapters.map(({ id }, i) => {
    const sec = sections.find((x) => x.id === id)
    const [w, figs] = sec ? [words(sec.lead, ...sec.blocks.map((b) => `${b.title} ${b.text}`)), sec.blocks.filter((b) => b.figure).length]
      : i === 0 ? [words(summary, v10 ? '' : role ?? '', glance.summary, ...(glance.more ?? []).map((b) => `${b.title} ${b.text}`)), 2 + (glance.more ?? []).filter((b) => b.figure).length] : outcome ? [words(outcome.lead, outcome.demo, outcome.compromises, outcome.next), 4] : [0, 0]
    return Math.max(1, Math.round(w / 200 + figs / 2))
  })
  const total = mins.reduce((a, b) => a + b, 0)
  const [read, setRead] = useState(0)
  // Phone nav (round 11c, pick 8): one glass row that slides away while scrolling down, back on scroll up or at the end.
  const [open, setOpen] = useState(false)
  const navRef = useRef<HTMLElement>(null)
  const closedH = useRef(0)
  // Phones: the open chapter list hangs over the page instead of pushing it down.
  useEffect(() => {
    const n = navRef.current
    if (n) n.style.marginBottom = open && closedH.current ? `${closedH.current - n.offsetHeight}px` : ''
  }, [open])
  const [gone, setGone] = useState(false)
  useEffect(() => {
    const el = rootRef.current?.closest('.project-drawer-scroll')
    if (!v10 || !el) return
    let last = el.scrollTop
    const on = () => {
      const y = el.scrollTop, max = el.scrollHeight - el.clientHeight
      setRead(Math.min(1, y / Math.max(1, max)))
      if (Math.abs(y - last) < 6) return
      setGone(y > last && y > 140 && y < max - 24); last = y
    }
    on(); el.addEventListener('scroll', on, { passive: true })
    return () => el.removeEventListener('scroll', on)
  }, [v10, activeId])
  useEffect(() => {
    const root = rootRef.current
    if (!v10 || !root) return
    return watchReading(root, root.closest('.project-drawer-scroll'))
  }, [v10, activeId])
  const left = Math.max(0, Math.ceil(total - mins.slice(0, at).reduce((a, b) => a + b, 0) - mins[at] * read))

  // Chapters are tabs, and a link to one that isn't rendered would change the route.
  const onChapterLink = (event: MouseEvent) => {
    const href = (event.target as Element).closest('a')?.getAttribute('href')
    if (!chapters.some(({ id }) => `#${id}` === href)) return
    event.preventDefault()
    setActiveId(href!.slice(1))
    setOpen(false)
    rootRef.current?.closest('.project-drawer-scroll')?.scrollTo(0, 0)
  }

  const prototypeLink = (
    <a className="cs-next-button ac-cta" href={prototype} target="_blank" rel="noreferrer">
      Try the live prototype
    </a>
  )

  return (
    <div ref={rootRef} className={v10 ? 'cs-system q-page v10-page' : 'cs-system q-page'} style={theme} onClick={onChapterLink}>
      <div className="cs-shell">
        <nav ref={navRef} className={v10 ? `cs-toc v10-nav${open ? ' open' : gone ? ' gone' : ''}` : 'cs-toc'} aria-label="Case study sections">
          {v10 ? (
            <button type="button" className="v10-mbar" aria-expanded={open} aria-controls={`${p}-toc-list`} onClick={() => { if (!open && navRef.current) closedH.current = navRef.current.offsetHeight; setOpen((o) => !o) }}>
              <svg className="v10-ring" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="11" pathLength="100" /><circle className="f" cx="13" cy="13" r="11" pathLength="100" style={{ strokeDashoffset: 100 - read * 100 }} /></svg>
              <span className="t"><small>Chapter {at + 1} of {chapters.length} · {left} min left</small><b>{chapters[at].name}</b></span>
              <span className="all">All {chapters.length} <Ico n="arrow" s /></span>
            </button>
          ) : null}
          {v10 ? (
            <div className="v10-toc-h">
              <b>{left} min left</b>
              <small>{chapters.length} chapters · {total} min</small>
            </div>
          ) : null}
          <ol className="cs-toc-list" id={`${p}-toc-list`}>
            {chapters.map(({ name, detail, id }, index) => {
              const current = id === activeId
              return (
                <li key={id} className={current ? 'is-current' : v10 && index < at ? 'is-read' : undefined}>
                  <a className="cs-toc-row" href={`#${id}`} aria-current={current ? 'page' : undefined}>
                    <span className="cs-toc-number">
                      {v10 && current ? (
                        <svg className="v10-ring" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="11" pathLength="100" /><circle className="f" cx="13" cy="13" r="11" pathLength="100" style={{ strokeDashoffset: 100 - read * 100 }} /></svg>
                      ) : null}
                      {index + 1}
                    </span>
                    <span className="cs-toc-text">
                      <span className="cs-toc-name">{name}</span>
                      {current || v10 ? <span className="cs-toc-detail">{detail}</span> : null}
                    </span>
                    {v10 ? <span className="v10-toc-m">{index < at ? <Ico n="tick" s /> : `${mins[index]} min`}</span> : null}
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
              {v10 ? (
                <section className="cs-opening v10-open vx" data-p={v10.p} aria-labelledby="case-title">
                  <div className="copy">
                    {v10.badge}
                    <h1 id="case-title" className="a-display">
                      {title}
                    </h1>
                    <p className="a-body">{summary}</p>
                    <div className="pills">
                      <span className="a-pill line">
                        <Ico n={v10.metaIcons?.[0] ?? 'spark'} s />
                        {meta[0]}
                      </span>
                      <span className="a-pill line">
                        <Ico n={v10.metaIcons?.[1] ?? 'calendar'} s />
                        {meta[1]}
                      </span>
                    </div>
                  </div>
                  {/* Round 15 pick (h03): the prototype button on the right, the tools as logo chips under it. */}
                  <div className="side">
                    {prototype ? (
                      <a className="a-btn" href={prototype} target="_blank" rel="noreferrer">
                        Try the live prototype <Ico n="external" s />
                      </a>
                    ) : null}
                    {v10.tools.length ? (
                      <div className="pills tools">
                        {v10.tools.map((t) => (
                          <span className="a-pill line" key={t.label}>
                            {t.logo ? <Logo n={t.logo} /> : <span className="mob" aria-hidden="true" />}
                            {t.label}
                          </span>
                        ))}
                      </div>
                    ) : null}
                  </div>
                  <div className="a-win shot">
                    <div className="bar">
                      <i />
                      <i />
                      <i />
                      <span>{v10.heroLabel}</span>
                    </div>
                    {hero}
                  </div>
                </section>
              ) : (
                <>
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
              {role ? <Block id={`${p}-role`} title="My role" text={role} ratios={[]} /> : null}
                </>
              )}
              {v10 ? (
                <>
                  {/* Keeps heading levels in order for screen readers: the blocks below are h3s under this chapter. */}
                  <h2 className="visually-hidden">Overview</h2>
                  <Block id={`${p}-glance`} title="At a glance" text={glance.summary} ratios={['auto']} figure={glance.bento} {...vh(v10.icons.glance)} />
                  {glance.more?.map((block, index) => (
                    <Block key={block.title || index} id={`${p}-more-${index}`} title={block.title} text={block.text} ratios={block.ratios} figure={block.figure} {...vh(block.icon)} />
                  ))}
                </>
              ) : (
                <section className="cs-block" aria-labelledby={`${p}-glance`}>
                  <div className="cs-block-head">
                    <h3 id={`${p}-glance`} className="cs-h2">
                      At a glance
                    </h3>
                    <p className="cs-b1 cs-block-summary">{glance.summary}</p>
                  </div>
                  <div className="q-bento">{glance.bento}</div>
                </section>
              )}
            </div>
          ) : (
            <h1 id="case-title" className="visually-hidden">
              {title}
            </h1>
          )}

          {section ? (
            <div id={section.id} key={section.id} className="cs-chapter">
              <ChapterHead id={section.id} label={section.label} title={section.title} lead={section.lead} {...count()} />
              {section.blocks.map((block, index) => (
                <Block key={block.title || index} id={`${section.id}-${index}`} title={block.title} text={block.text} ratios={block.ratios} figure={block.figure} {...vh(block.icon)} />
              ))}
            </div>
          ) : null}

          {outcome && activeId === outcomeId ? (
            <div id={outcomeId} className="cs-chapter">
              <ChapterHead
                id={outcomeId}
                label={`${String(chapters.length).padStart(2, '0')} Outcome`}
                title="Outcome"
                lead={outcome.lead}
                {...count()}
              />
              {v10 ? (
                <Block id={`${p}-targets`} title="Targets" text="These are the targets set for the project, not measured results." ratios={['auto']} figure={outcome.targets} {...vh(v10.icons.targets)} />
              ) : (
                <section className="cs-block" aria-labelledby={`${p}-targets`}>
                  <div className="cs-block-head">
                    <h3 id={`${p}-targets`} className="cs-h2">
                      Targets
                    </h3>
                    <p className="cs-b1 cs-block-summary">These are the targets set for the project, not measured results.</p>
                  </div>
                  <div className="q-bento">{outcome.targets}</div>
                </section>
              )}
              <Block
                id={`${p}-demo`}
                title="Demo"
                text={outcome.demo}
                ratios={outcome.figures?.demo ? ['auto'] : []}
                figure={outcome.figures?.demo}
                {...vh(v10?.icons.demo)}
              />
              {v10 ? null : <div className="ac-demo-link">{prototypeLink}</div>}
              <Block
                id={`${p}-compromises`}
                title="Challenges and compromises"
                text={outcome.compromises}
                ratios={outcome.figures?.compromises ? ['auto'] : []}
                figure={outcome.figures?.compromises}
                {...vh(v10?.icons.compromises)}
              />
              <Block
                id={`${p}-next`}
                title="What I would test next"
                text={outcome.next}
                ratios={outcome.figures?.next ? ['auto'] : []}
                figure={outcome.figures?.next}
                {...vh(v10?.icons.next)}
              />
            </div>
          ) : null}

          {v10 ? (
            <nav className="v10-nx vx" data-p={v10.p} aria-label="Chapters">
              {prevChapter ? (
                <a className="a-card" href={`#${prevChapter.id}`}>
                  <span className="a-chip n">
                    <Ico n="back" />
                  </span>
                  <span className="a-stack">
                    <span className="a-label">Previous</span>
                    <span className="a-title">{prevChapter.name}</span>
                    <span className="a-small">{prevChapter.detail}</span>
                  </span>
                </a>
              ) : (
                <span />
              )}
              {nextChapter ? (
                <a className="a-card r" href={`#${nextChapter.id}`}>
                  <span className="a-chip">
                    <Ico n="arrow" />
                  </span>
                  <span className="a-stack">
                    <span className="a-label">Next</span>
                    <span className="a-title">{nextChapter.name}</span>
                    <span className="a-small">{nextChapter.detail}</span>
                  </span>
                </a>
              ) : prototype ? (
                <a className="a-card r" href={prototype} target="_blank" rel="noreferrer">
                  <span className="a-chip">
                    <Ico n="external" />
                  </span>
                  <span className="a-stack">
                    <span className="a-label">Try it</span>
                    <span className="a-title">Open the live prototype</span>
                    <span className="a-small">The whole story, clickable</span>
                  </span>
                </a>
              ) : null}
            </nav>
          ) : nextChapter ? (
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
