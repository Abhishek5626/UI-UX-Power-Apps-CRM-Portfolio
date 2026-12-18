/*
 * Work studies (case studies 6–17: Power Apps, RELEX, automation) on the round-10 look, all through ConceptStudy's `v10` shell.
 * Client screens can't be shown, so these keep their diagrams; none of the image- or number-led kept variants fit them,
 * so each Block/Diagram kind gets a v10-styled version of the old diagram (white card, 20px padding, Inter, accent `work`):
 *   opening (title, summary, meta)    -> opening-10, ShippedBadge kept above the title; hero = the overview diagram, no window bar
 *   intro[0] (At a glance)            -> glance block: facts as label/value panels + its points
 *   chapter                            -> a section: headings-05 chapter head (n of N), block heads with an icon chip
 *   steps (+ groups, loop)             -> wk-steps: icon panels left to right with arrows, options stacked, loop in the foot
 *   versus (+ labels)                  -> wk-vs: two panels, the chosen one in the accent
 *   bar (+ ends, total)                -> wk-bar: accent segments sized by `size`, label and detail under each
 *   chart (stock, elasticity)          -> wk-chart: the same SVGs in a white card
 *   points                             -> wk-pts: ticked rows in a white card
 *   decision                           -> wk-why: "Why I decided this" card
 *   text-only block                    -> block head only
 * No prototype and no outcome chapter: these are real shipped projects, so the concept-only parts of the shell stay off.
 */
import type { CSSProperties, ReactNode } from 'react'
import { ShippedBadge } from '../components/ShippedBadge.tsx'
import { Ico, Vx } from '../components/variants/parts.tsx'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { claimApp, complexApp, erpSync, mcpAgent, officeSupply, pmApp, relexAi, relexExceptions, relexHypercare, relexRollout, relexSku, relexWaste, type Block, type Diagram, type DomainStudy } from './domainCaseStudies.ts'

const P = 'work'

/** Icon for a box or a block, picked from its wording; the first matching rule wins. */
const ICONS: [RegExp, string][] = [
  [/copilot|agent|\bai\b|ml forecast|machine/i, 'ai'],
  [/automate|flow|retry|run\b|rerun|update|sync/i, 'bolt'],
  [/mcp|connector|erp|business central|d365|system|tool|integration/i, 'link'],
  [/teams|chat|\bask|question|“/i, 'chat'],
  [/remind|notif|alert|escalat/i, 'bell'],
  [/photo|gauge|camera/i, 'image'],
  [/role|permission|security|identity|sign/i, 'shield'],
  [/approv|confirm|accept|pass\b|done|decid|decision|won\b|fixed|closed|retest|proper models/i, 'check'],
  [/exception|flag|risk|unusual|fail|blind|late|lost|error|fallback|stuck|missing|empty|wrong/i, 'flag'],
  [/lookup|search|query|filter|find|look/i, 'search'],
  [/invoice|form|document|json|timesheet|request|claim|excel|paper|email|inbox|response|field|ticket|jira|runbook|guide|checklist|report/i, 'doc'],
  [/dataverse|\bdata\b|record|\btables?\b|sharepoint/i, 'layers'],
  [/supplier|deliver|warehouse/i, 'route'],
  [/store|shelf|office/i, 'building'],
  [/order|stock|product|pack|sku|unit|minimum/i, 'box'],
  [/forecast|sales|history|demand|result|pipeline|accura|baseline|season|promotion|uplift|dip/i, 'line'],
  [/lead time|time|due|overdue|week|daily|wait/i, 'clock'],
  [/config|parameter|setting|rule|hierarch|categor|calendar|group|safety|review period|reference|price class|estimation|factor|correction/i, 'settings'],
  [/planner|staff|user|manager|rep\b|claimant|approver|team|people|person|operator|owner/i, 'user'],
]
const ico = (...texts: string[]) => texts.map((t) => ICONS.find(([rule]) => rule.test(t))?.[1]).find(Boolean) ?? 'spark'

function Steps({ d }: { d: Extract<Diagram, { steps: unknown }> }) {
  return (
    <div className="a-card wk-d wk-steps">
      <ol aria-label="Diagram">
        {d.steps.map((step, k) => (
          <li key={k} className={Array.isArray(step) ? 'g' : undefined}>
            {(Array.isArray(step) ? step : [step]).map((t, j) => (
              <span className="a-panel" key={`${t}-${j}`}>
                <span className="a-chip sm">
                  <Ico n={ico(t)} />
                </span>
                <span className="a-small">{t}</span>
              </span>
            ))}
          </li>
        ))}
      </ol>
      {d.loop ? (
        <div className="a-foot">
          <span className="a-row">
            <span className="a-chip sm n">
              <Ico n="loop" />
            </span>
            <span className="a-small">{d.loop}</span>
          </span>
        </div>
      ) : null}
    </div>
  )
}

function Versus({ d }: { d: Extract<Diagram, { versus: unknown }> }) {
  // Unlabelled: the choice and what it was chosen over. Labelled: two sides, neither one wrong.
  const [a, b] = d.labels ?? ['Chose', 'Over']
  return (
    <div className="a-card nest wk-d wk-vs">
      <div className="a-panel ac">
        <span className="a-pill ac">
          <Ico n={d.labels ? ico(a) : 'check'} s />
          {a}
        </span>
        <p className="a-title">{d.versus[0]}</p>
      </div>
      <div className="a-panel">
        <span className="a-pill line">
          <Ico n={d.labels ? ico(b) : 'x'} s />
          {b}
        </span>
        <p className="a-title">{d.versus[1]}</p>
      </div>
    </div>
  )
}

function Bar({ d }: { d: Extract<Diagram, { bar: unknown }> }) {
  const max = Math.max(...d.bar.map((x) => x.size))
  return (
    <div className="a-card wk-d wk-bar">
      <div className="segs">
        {d.bar.map((x, k) => (
          <div key={x.label} style={{ flexGrow: x.size, '--w': `${(x.size / max) * 100}%`, '--o': 1 - k * 0.2 } as CSSProperties}>
            <i aria-hidden="true" />
            <span className="a-title">{x.label}</span>
            {x.detail ? <span className="a-small">{x.detail}</span> : null}
          </div>
        ))}
      </div>
      {d.ends ? (
        <div className="a-foot">
          <span className="a-label">← {d.ends[0]}</span>
          <span className="a-label">{d.ends[1]} →</span>
        </div>
      ) : null}
      {d.total ? <p className="a-small tot">{d.total}</p> : null}
    </div>
  )
}

function ElasticityChart() {
  return (
    <figure className="a-card wk-d wk-chart">
      <svg viewBox="0 0 320 200" role="img" aria-label="Demand against price: from today's price, demand for an elastic product rises steeply as the price falls, while a staple's barely moves">
        <path d="M40 20V170H300" className="ax" />
        <path d="M60 140C150 132 220 80 290 30" className="ln" />
        <path d="M60 140L290 122" className="ln t1" />
        <circle cx="60" cy="140" r="4" className="dt" />
        <text x="296" y="188" textAnchor="end">Price falls →</text>
        <text x="40" y="12">Demand</text>
        <text x="66" y="160">Today’s price</text>
        <text x="180" y="62" textAnchor="end" className="ac">Elastic: treats</text>
        <text x="290" y="142" textAnchor="end">Inelastic: staples</text>
      </svg>
    </figure>
  )
}

/** Stock falls with sales; an order goes out at the order point and lands one lead time later. */
function StockChart() {
  return (
    <figure className="a-card wk-d wk-chart">
      <svg viewBox="0 0 360 200" role="img" aria-label="Stock over time: stock falls with sales, an order is placed when it reaches the order point, and the delivery arrives one lead time later, just before stock falls into the safety stock">
        <rect x="30" y="145" width="320" height="25" className="bd" />
        <path d="M30 20V170H350" className="ax" />
        <path d="M30 105H350" className="ds" />
        <path d="M30 50L125 145L125 55L215 145L215 55L305 145L305 55L320 70" className="ln" />
        {[85, 175, 265].map((x) => <circle key={x} cx={x} cy="105" r="4" className="dt" />)}
        <path d="M85 186H125M85 182V190M125 182V190" className="ax" />
        <text x="105" y="198" textAnchor="middle">Lead time</text>
        <text x="346" y="100" textAnchor="end">Order point</text>
        <text x="346" y="162" textAnchor="end">Safety stock</text>
        <text x="80" y="118" textAnchor="end" className="ac">Order placed</text>
        <text x="129" y="50">Delivery</text>
        <text x="30" y="12">Stock</text>
      </svg>
    </figure>
  )
}

function DiagramView({ d }: { d: Diagram }) {
  if ('versus' in d) return <Versus d={d} />
  if ('bar' in d) return <Bar d={d} />
  if ('chart' in d) return d.chart === 'stock' ? <StockChart /> : <ElasticityChart />
  return <Steps d={d} />
}

const Points = ({ items }: { items: string[] }) => (
  <ul className="a-card wk-d wk-pts">
    {items.map((t, i) => (
      <li key={`${t}-${i}`} className="a-row">
        <span className="a-check">
          <Ico n="tick" s />
        </span>
        <span className="a-small">{t}</span>
      </li>
    ))}
  </ul>
)

/** A block's cards, stacked 16px apart. `screenshot` slots are left out: no study fills one yet, and an empty frame reads as broken. */
function figure(block: Block): ReactNode {
  if (!block.diagram && !block.points && !block.decision) return undefined
  return (
    <Vx fam="work" p={P}>
      <div className="wk-stack">
        {block.diagram ? <DiagramView d={block.diagram} /> : null}
        {block.points ? <Points items={block.points} /> : null}
        {block.decision ? (
          <aside className="a-card wk-d wk-why" aria-label="Why I decided this">
            <span className="a-row">
              <span className="a-chip sm">
                <Ico n="idea" />
              </span>
              <span className="a-label">Why I decided this</span>
            </span>
            <p className="a-title">{block.decision[0]}</p>
            <p className="a-small">{block.decision[1]}</p>
          </aside>
        ) : null}
      </div>
    </Vx>
  )
}

const toBlock = (b: Block) => {
  const fig = figure(b)
  return { title: b.title, text: b.text, icon: ico(b.title, b.text), ratios: fig ? ['auto'] : [], figure: fig }
}

/** Adapter: a DomainStudy as ConceptStudy props. Every study has exactly one intro block, shown as At a glance. */
function DomainCaseStudy({ study }: { study: DomainStudy }) {
  const glance = study.intro[0]
  const chapters = [
    { name: 'Overview', detail: 'What was built, and for whom', id: `${study.key}-overview` },
    ...study.chapters.map((c, k) => ({ name: c.name, detail: c.detail, id: `${study.key}-${k + 2}` })),
  ]
  const sections: Section[] = study.chapters.map((c, k) => ({ id: chapters[k + 1].id, label: c.name, title: c.title, lead: c.lead, blocks: c.blocks.map(toBlock) }))
  return (
    <ConceptStudy
      title={study.title}
      summary={study.summary}
      meta={study.meta}
      hero={
        <Vx fam="work" p={P}>
          <DiagramView d={study.overview} />
        </Vx>
      }
      theme={{ '--q-metric': '#E4EFF4', '--cs-next': '#2F6F8F', '--cs-next-hover': '#255A75' } as CSSProperties}
      v10={{ p: P, heroLabel: study.title, tools: [], icons: { glance: 'grid' }, badge: <ShippedBadge>Case study</ShippedBadge>,
        metaIcons: [/KPMG/.test(study.meta[0]) ? 'building' : 'spark', /\d{4}/.test(study.meta[1]) ? 'calendar' : 'layers'] }}
      glance={{ summary: glance.text, bento: (
        <Vx fam="work" p={P}>
          <div className="wk-stack">
            <dl className="a-card nest wk-d wk-facts">
              {study.facts.map(([label, value], i) => (
                <div className="a-panel" key={`${label}-${i}`}>
                  <dt className="a-label">{label}</dt>
                  <dd className="a-title">{value}</dd>
                </div>
              ))}
            </dl>
            {glance.points ? <Points items={glance.points} /> : null}
          </div>
        </Vx>
      ) }}
      chapters={chapters}
      sections={sections}
    />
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
