import { useRef, useState, type CSSProperties, type MouseEvent } from 'react'
import { ShippedBadge } from '../components/ShippedBadge.tsx'
import { useReveal } from './caseStudyMotion.tsx'
import { DecisionNote } from './caseStudyParts.tsx'
import { claimApp, complexApp, erpSync, mcpAgent, officeSupply, pmApp, relexAi, relexExceptions, relexHypercare, relexRollout, relexSku, relexWaste, type Block, type Diagram, type DomainStudy } from './domainCaseStudies.ts'
import './case-study-system.css'
import './case-study-type.css'
import './case-study-5.css'
import './domain-case-study.css'

/** Diagram icons, picked from each box's wording; the first matching rule wins. */
const ICONS: [RegExp, string][] = [
  [/copilot|agent|\bai\b|ml forecast|machine/i, 'M12 3v3M7 8h10a3 3 0 0 1 3 3v5a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3v-5a3 3 0 0 1 3-3zM9.5 13v1M14.5 13v1'],
  [/automate|flow|retry|run\b|rerun|update|sync/i, 'M13 3 5 14h6l-1 7 8-11h-6z'],
  [/mcp|connector|erp|business central|d365|system|tool|integration/i, 'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1'],
  [/teams|chat|ask|question|“/i, 'M4 5h16v11H9l-5 4z'],
  [/remind|notif|alert|escalat/i, 'M6 16v-5a6 6 0 0 1 12 0v5l2 2H4zM10 21h4'],
  [/photo|gauge|camera/i, 'M4 8h4l2-3h4l2 3h4v11H4zM12 17a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z'],
  [/role|permission|security|identity|sign/i, 'M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z'],
  [/approv|confirm|accept|pass\b|done|decid|decision|won\b|fixed|closed|retest|proper models/i, 'M5 12l4 4 10-10'],
  [/exception|flag|risk|unusual|fail|blind|late|lost|error|fallback|stuck|missing|empty|wrong/i, 'M5 21V4M5 4h11l-2 4 2 4H5'],
  [/lookup|search|query|filter|find|look/i, 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM16 16l5 5'],
  [/invoice|form|document|json|timesheet|request|claim|excel|paper|email|inbox|response|field|ticket|jira|runbook|guide|checklist|report/i, 'M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6'],
  [/dataverse|data|record|table|sharepoint/i, 'M5 6c0-1.7 3.1-3 7-3s7 1.3 7 3-3.1 3-7 3-7-1.3-7-3zM5 6v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3'],
  [/supplier|deliver|warehouse/i, 'M3 6h11v10H3zM14 10h4l3 3v3h-7M7 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM17 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4z'],
  [/store|shelf|office/i, 'M4 9l2-5h12l2 5M4 9h16v11H4zM9 20v-6h6v6'],
  [/order|stock|product|pack|sku|unit|minimum/i, 'M4 7l8-4 8 4v10l-8 4-8-4zM4 7l8 4 8-4M12 11v10'],
  [/forecast|sales|history|demand|result|pipeline|accura|baseline|season|promotion|uplift|dip/i, 'M4 20V4M4 20h16M8 16l4-5 3 3 5-6'],
  [/lead time|time|due|overdue|week|daily|wait/i, 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2'],
  [/config|parameter|setting|rule|hierarch|categor|calendar|group|safety|review period|reference|price class|estimation|factor|correction/i, 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9 7 7M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1'],
  [/planner|staff|user|manager|rep\b|claimant|approver|team|people|person|operator|owner/i, 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM4 21c1-4 4-6 8-6s7 2 8 6'],
]
const FALLBACK = 'M12 4l2 6 6 2-6 2-2 6-2-6-6-2 6-2z'

function Box({ text }: { text: string }) {
  const path = ICONS.find(([rule]) => rule.test(text))?.[1] ?? FALLBACK
  return (
    <span className="qd-box">
      <svg className="qd-icon" viewBox="0 0 24 24" aria-hidden="true"><path d={path} /></svg>
      {text}
    </span>
  )
}

const tone = (index: number) => ({ '--i': index }) as CSSProperties

function DiagramView({ diagram }: { diagram: Diagram }) {
  if ('versus' in diagram) {
    const [first, second] = diagram.labels ?? ['Chose', 'Over']
    return (
      <div className={`cs-media qd qd-versus${diagram.labels ? ' has-labels' : ''}`}>
        <div className="qd-box t0" style={tone(0)}><small>{first}</small>{diagram.versus[0]}</div>
        <div className="qd-box is-other" style={tone(1)}><small>{second}</small>{diagram.versus[1]}</div>
      </div>
    )
  }
  if ('bar' in diagram)
    return (
      <div className="cs-media qd qd-bar-wrap">
        <div className="qd-bar">
          {diagram.bar.map((part, index) => (
            <div key={part.label} className={`qd-part t${index % 5}`} style={{ ...tone(index), flexGrow: part.size }}>
              <strong>{part.label}</strong>
              {part.detail ? <span>{part.detail}</span> : null}
            </div>
          ))}
        </div>
        {diagram.ends ? (
          <p className="qd-ends"><span>← {diagram.ends[0]}</span><span>{diagram.ends[1]} →</span></p>
        ) : null}
        {diagram.total ? <p className="qd-total">{diagram.total}</p> : null}
      </div>
    )
  if ('chart' in diagram) return diagram.chart === 'stock' ? <StockChart /> : <ElasticityChart />
  return (
    <div className="cs-media qd qd-flow-wrap">
      <ol className="qd-flow" aria-label="Diagram">
        {diagram.steps.map((step, index) => (
          <li key={index} className={`t${index % 5}${Array.isArray(step) ? ' qd-group' : ''}`} style={tone(index)}>
            {Array.isArray(step) ? step.map((item) => <Box key={item} text={item} />) : <Box text={step} />}
          </li>
        ))}
      </ol>
      {diagram.loop ? <p className="qd-loop" style={tone(diagram.steps.length)}>↺ {diagram.loop}</p> : null}
    </div>
  )
}

function ElasticityChart() {
  return (
    <figure className="cs-media qd qd-chart">
      <svg viewBox="0 0 320 200" role="img" aria-label="Demand against price: from today's price, demand for an elastic product rises steeply as the price falls, while a staple's barely moves">
        <path d="M40 20V170H300" className="qd-axis" />
        <path d="M60 140C150 132 220 80 290 30" pathLength={1} className="qd-line t0" />
        <path d="M60 140L290 122" pathLength={1} className="qd-line t1" />
        <circle cx="60" cy="140" r="4" className="qd-dot" />
        <text x="296" y="188" textAnchor="end">Price falls →</text>
        <text x="40" y="12">Demand</text>
        <text x="66" y="160">Today’s price</text>
        <text x="180" y="62" textAnchor="end" className="t0">Elastic: treats</text>
        <text x="290" y="142" textAnchor="end" className="t1">Inelastic: staples</text>
      </svg>
    </figure>
  )
}

/** Stock falls with sales; an order goes out at the order point and lands one lead time later. */
function StockChart() {
  return (
    <figure className="cs-media qd qd-chart">
      <svg viewBox="0 0 360 200" role="img" aria-label="Stock over time: stock falls with sales, an order is placed when it reaches the order point, and the delivery arrives one lead time later, just before stock falls into the safety stock">
        <rect x="30" y="145" width="320" height="25" className="qd-band" />
        <path d="M30 20V170H350" className="qd-axis" />
        <path d="M30 105H350" className="qd-dash" />
        <path d="M30 50L125 145L125 55L215 145L215 55L305 145L305 55L335 85" pathLength={1} className="qd-line t0" />
        {[85, 175, 265].map((x) => <circle key={x} cx={x} cy="105" r="4" className="qd-dot t3" />)}
        <path d="M85 186H125M85 182V190M125 182V190" className="qd-bracket" />
        <text x="105" y="198" textAnchor="middle">Lead time</text>
        <text x="346" y="100" textAnchor="end">Order point</text>
        <text x="346" y="162" textAnchor="end">Safety stock</text>
        <text x="80" y="118" textAnchor="end" className="t3">Order placed</text>
        <text x="129" y="50">Delivery</text>
        <text x="30" y="12">Stock</text>
      </svg>
    </figure>
  )
}

function BlockView({ id, block }: { id: string; block: Block }) {
  const body = block.diagram || block.screenshot || block.points || block.decision
  return (
    <section className="cs-block" aria-labelledby={id}>
      <div className="cs-block-head">
        <h3 id={id} className="cs-h2">{block.title}</h3>
        <p className="cs-b1 cs-block-summary">{block.text}</p>
      </div>
      {body ? (
        <div className="cs-block-body">
          {block.diagram ? <DiagramView diagram={block.diagram} /> : null}
          {block.screenshot ? <div className="cs-media q-blank" style={{ aspectRatio: '16 / 9' }} aria-label="App screenshot to come" /> : null}
          {block.points ? (
            <ul className="qd-points cs-b1">
              {block.points.map((point) => <li key={point}>{point}</li>)}
            </ul>
          ) : null}
          {block.decision ? <DecisionNote decision={block.decision[0]}><p>{block.decision[1]}</p></DecisionNote> : null}
        </div>
      ) : null}
    </section>
  )
}

/** The Quik shell (chapter tabs, trail, type), with each study's own chapters. */
function DomainCaseStudy({ study }: { study: DomainStudy }) {
  const rootRef = useRef<HTMLDivElement>(null)
  const chapters = [
    { name: 'Overview', detail: 'What was built, and for whom', id: `${study.key}-overview` },
    ...study.chapters.map((chapter, index) => ({ name: chapter.name, detail: chapter.detail, id: `${study.key}-${index + 2}` })),
  ]
  const [activeId, setActiveId] = useState(chapters[0].id)
  useReveal(rootRef, activeId)
  const activeIndex = chapters.findIndex(({ id }) => id === activeId)
  const nextChapter = chapters[activeIndex + 1]
  const chapter = activeIndex > 0 ? study.chapters[activeIndex - 1] : null

  // Chapters are tabs, and a link to one that isn't rendered would change the route.
  const onChapterLink = (event: MouseEvent) => {
    const href = (event.target as Element).closest('a')?.getAttribute('href')
    if (!chapters.some(({ id }) => `#${id}` === href)) return
    event.preventDefault()
    setActiveId(href!.slice(1))
    rootRef.current?.closest('.project-drawer-scroll')?.scrollTo(0, 0)
  }

  return (
    <div ref={rootRef} className="cs-system q-page" onClick={onChapterLink}>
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
          {chapter ? (
            <>
              {/* The drawer is named by this heading, so every tab needs it. */}
              <h1 id="case-title" className="visually-hidden">{study.title}</h1>
              <div id={activeId} className="cs-chapter">
                <section className="cs-block" aria-labelledby={`${activeId}-title`}>
                  <div className="cs-block-head">
                    <span className="cs-chapter-label">
                      <ShippedBadge>{`${String(activeIndex + 1).padStart(2, '0')} ${chapter.name}`}</ShippedBadge>
                    </span>
                    <h2 id={`${activeId}-title`} className="cs-h1">{chapter.title}</h2>
                    <p className="cs-b1 cs-block-summary">{chapter.lead}</p>
                  </div>
                </section>
                {chapter.blocks.map((block, index) => <BlockView key={block.title} id={`${activeId}-${index}`} block={block} />)}
              </div>
            </>
          ) : (
            <div id={activeId} className="cs-chapter">
              <section className="cs-opening" aria-labelledby="case-title">
                <div className="q-intro">
                  <header className="cs-opening-head">
                    <div className="cs-opening-copy">
                      <span className="cs-chapter-label">
                        <ShippedBadge>Case study</ShippedBadge>
                      </span>
                      <h1 id="case-title" className="cs-h1">{study.title}</h1>
                    </div>
                    <div className="cs-opening-meta">
                      <p className="cs-meta-title">{study.meta[0]}</p>
                      <p className="cs-meta-detail">{study.meta[1]}</p>
                    </div>
                  </header>
                  <p className="cs-b1 cs-opening-summary">{study.summary}</p>
                </div>
                <dl className="qd-facts">
                  {study.facts.map(([label, value]) => (
                    <div key={label}>
                      <dt>{label}</dt>
                      <dd>{value}</dd>
                    </div>
                  ))}
                </dl>
                <DiagramView diagram={study.overview} />
              </section>
              {study.intro.map((block, index) => <BlockView key={block.title} id={`${activeId}-${index}`} block={block} />)}
            </div>
          )}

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

export const CaseStudyRelexRollout = () => <DomainCaseStudy study={relexRollout} />
export const CaseStudyRelexAi = () => <DomainCaseStudy study={relexAi} />
export const CaseStudyRelexExceptions = () => <DomainCaseStudy study={relexExceptions} />
export const CaseStudyRelexWaste = () => <DomainCaseStudy study={relexWaste} />
export const CaseStudyRelexSku = () => <DomainCaseStudy study={relexSku} />
export const CaseStudyRelexHypercare = () => <DomainCaseStudy study={relexHypercare} />
export const CaseStudyOfficeSupply = () => <DomainCaseStudy study={officeSupply} />
export const CaseStudyPm = () => <DomainCaseStudy study={pmApp} />
export const CaseStudyComplex = () => <DomainCaseStudy study={complexApp} />
export const CaseStudyClaim = () => <DomainCaseStudy study={claimApp} />
export const CaseStudyMcp = () => <DomainCaseStudy study={mcpAgent} />
export const CaseStudyErp = () => <DomainCaseStudy study={erpSync} />
