/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/. Accent `[data-p=qa]`.
 *   Overview         · At a glance                         -> profile-14     ProfileV14 (three of the page's numbers, each with a bar)
 *                    · My role                             -> block head only
 *   Why it started   · My goal                             -> block head only
 *                    · Interview themes                    -> the two themes, built live (were the ThemeSlide marquee)
 *   Research         · Stakeholder Alignment               -> the three key questions as cards, then the deliverables
 *                    · Persona Development                 -> problem-01     ProblemV01 (interview questions and the persona picture, three personas as tiles)
 *   As-is journey    · Mapping the As-Is Journey           -> the journey map, live, in a white card (sideways scroll on phones)
 *   Benchmarks       · Indirect Similar Pattern Flow Mapping -> the four competitor screens, whole in the 4px glass frame (were two marquees)
 *                    · Insights and Pain Points            -> the pain point beside the research tools
 *   Use cases, scope · High Level Use Cases                -> the four use cases as rows
 *                    · To-Be Journey Mapping               -> the four improvements as tiles
 *                    · Feature Prioritization and MVP Scope -> the MVP story map, live (activity, epics, user stories)
 *   Structure        · Core modules (figure only)          -> the IA modules and its legend, live
 *                    · Reflection and Learnings            -> three note cards (work studies' wk-why)
 *   Every section's "Deliverables" line is a pill row under its figure (were the draggable gravity bubbles).
 *   Shell (v10 prop): opening-10 (hero.png in the window, ShippedBadge kept), headings-05, chapter nav, prev/next cards.
 *   No prototype and no outcome: this is shipped work.
 *   Left out: the "ARR 5,00,000000 RPS" placeholder stat (as CS1), the 16 + 8 copies of the "Aspiring Designer" avatar (a leftover from
 *   another study; the picture is kept once), three of the four identical pain lines, the "Very high Level As -Is-Journey Mapping" caption
 *   under the to-be pills, the marquee motion, the dead "Get in Touch" button and the next-project card (the shell's chapter cards and
 *   the drawer do that job), and the shared footer.
 */
import { useEffect, type CSSProperties, type ReactNode } from 'react'
import { ShippedBadge } from '../components/ShippedBadge.tsx'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { Live, blk } from './caseStudyParts.tsx'
import { Ico, Logo, Vx } from '../components/variants/parts.tsx'
import { ProfileV14 } from '../components/variants/Profile.tsx'
import { ProblemV01 } from '../components/variants/Problem.tsx'

const P = 'qa'
const BASE = '/case-study-3'

/** The "Deliverables: …" line each section ended on, as a row of pills. */
function Deliverables({ items }: { items: string[] }) {
  return (
    <div className="a-card qa-dl">
      <span className="a-row">
        <span className="a-chip sm">
          <Ico n="docs" />
        </span>
        <span className="a-label">Deliverables</span>
      </span>
      <span className="qa-pills">
        {items.map((t) => (
          <span className="a-pill line" key={t}>
            <Ico n="doc" s />
            {t}
          </span>
        ))}
      </span>
    </div>
  )
}

/** A figure and its deliverables, stacked 16px apart in the page's accent. */
const Fig = ({ children, dl }: { children?: ReactNode; dl: string[] }) => (
  <Vx fam="work" p={P}>
    <div className="wk-stack">
      {children}
      <Deliverables items={dl} />
    </div>
  </Vx>
)

/* ---- Why it started: the two interview themes, as they were on the old page (two people each), built live and still ---- */
const themes = [
  { label: 'Interview theme 1', text: 'Not able to track progress and dates', panels: [{ src: 'theme-1', color: '#2d4354' }, { src: 'theme-2', color: '#e8e8e8' }] },
  { label: 'Interview theme 2', text: 'Not able to see what is happening where', panels: [{ src: 'theme-3', color: '#4d3c2c' }, { src: 'theme-4', color: '#e8e8e8' }] },
]

function Themes() {
  return (
    <Vx fam="work" p={P}>
      <div className="qa-two">
        {themes.map((t) => (
          <figure className="a-card qa-theme" key={t.label}>
            <span className="qa-avs">
              {t.panels.map((x) => (
                <img key={x.src} src={`${BASE}/${x.src}.webp`} alt="" width={56} height={56} loading="lazy" style={{ background: x.color }} />
              ))}
            </span>
            <span className="a-label">{t.label}</span>
            <blockquote className="a-mid">{t.text}</blockquote>
          </figure>
        ))}
      </div>
    </Vx>
  )
}

/* ---- Research ---- */
const questions = [
  { icon: 'clock', text: 'How much time should digitalization save?' },
  { icon: 'alert', text: 'What are the biggest bottlenecks we want to remove?' },
  { icon: 'target', text: 'What does success look like?' },
]

const personaQuestions = ['What are your Responsibilities?', 'What are your Frustrations?', 'What are the current tools you use?']

/* ---- As-is journey: the old page's journey map, live, on light cells ---- */
function JourneyMap() {
  return (
    <div className="qa-map">
      <p className="qa-map-cap">The QA process today, from inspection to approval</p>
      <div className="qa-map-g">
        <p className="lb">Stage</p>
        {['Inspection', 'Reporting', 'Approval'].map((t) => (
          <p className="ph" key={t}>
            {t}
          </p>
        ))}
        <p className="lb">How it was done</p>
        <div className="tps">
          {['Excel, used for everything', 'Physical paperwork', 'Word of mouth'].map((t) => (
            <p className="tp" key={t}>
              {t}
            </p>
          ))}
        </div>
        <p className="lb">Opportunity</p>
        <p className="op">Replace all of it with one in-house product, built from scratch</p>
      </div>
    </div>
  )
}

/* ---- Benchmarks ---- */
const shots = [1, 2, 3, 4].map((n) => ({ src: `${BASE}/research-${n}.webp`, alt: `Competitor interface screenshot ${n}` }))

/* ---- Use cases and scope ---- */
const useCases = [
  { icon: 'upload', text: 'Submitting Reports' },
  { icon: 'check', text: 'Approving Submissions' },
  { icon: 'route', text: 'Tracking Stages' },
  { icon: 'comment', text: 'Commenting' },
]
const toBe = [
  { icon: 'transfer', text: 'Reducing Handoffs' },
  { icon: 'bell', text: 'Automated Alerts' },
  { icon: 'eye', text: 'Improving Visibility' },
  { icon: 'chart', text: 'Status Tracking' },
]
const mvp = [
  { label: 'Activity', items: ['Activity 1', 'Activity 2', 'Activity 3'] },
  { label: 'Epics', items: ['Real-time QA Visibility', 'Role Based Permissions', 'Simplified Defect Report'], ac: true },
  { label: 'User stories', items: ['Story 1', 'Story 2', 'Story 3'] },
]

/* ---- Structure and learnings ---- */
const modules = [
  { icon: 'layout', text: 'Dashboard' },
  { icon: 'flow', text: 'Workflows' },
  { icon: 'doc', text: 'Reports' },
  { icon: 'settings', text: 'Settings' },
]
const legend = ['Most Important', 'Important', 'Less Important', 'Least Important']
const learnings = [
  { icon: 'users', title: 'Designer & Product Owner', text: 'This project taught me how to think like both a designer and a product manager. I had to manage stakeholders, align business goals, and translate user research into tangible features.' },
  { icon: 'rocket', title: 'Manual to Digital <> 0 - 1', text: 'The biggest win was watching a manual, fragmented workflow evolve into a connected digital product that could actually scale across plants.' },
  { icon: 'eye', title: 'Holistic Visibility', text: 'The redesigned QA system didn’t just reduce errors and turnaround time it also gave leadership real-time visibility, which was previously impossible.' },
]

const chapters = [
  { name: 'Overview', detail: 'What was built, and for whom', id: 'qa-overview' },
  { name: 'Why it started', detail: 'Excel sheets, email threads and paper', id: 'qa-why' },
  { name: 'Research', detail: 'Stakeholders and personas', id: 'qa-research' },
  { name: 'As-is journey', detail: 'Bottlenecks in the current process', id: 'qa-asis' },
  { name: 'Benchmarks and insights', detail: 'Competitors, pain points and tools', id: 'qa-bench' },
  { name: 'Use cases and scope', detail: 'Use cases, the to-be journey and the MVP', id: 'qa-scope' },
  { name: 'Structure and learnings', detail: 'Core modules and reflection', id: 'qa-ia' },
]

const sections: Section[] = [
  {
    id: 'qa-why',
    label: '02 Why it started',
    title: 'Why This Project Started',
    lead: 'Even though this company is a global leader, its QA process was still running on Excel sheets, email threads, and paper-based approvals. Every new vehicle part required multiple quality checks, reports, and sign-offs, and each of those steps was painfully slow and error-prone.',
    blocks: [
      blk('My goal', 'target', 'The management team wanted to digitize the process to save time, reduce errors, and gain visibility into where each quality issue stood. My goal was to design a platform that QA engineers, suppliers, and auditors could actually use without friction.'),
      blk('Interview themes', 'chat', '', <Themes />),
    ],
  },
  {
    id: 'qa-research',
    label: '03 Research',
    title: 'Research and Discovery',
    lead: 'The project started with a kickoff workshop to align the business, tech, and design teams.',
    blocks: [
      blk('Stakeholder Alignment', 'users', 'We defined the vision, success metrics, and constraints. The key questions were:',
        <Fig dl={['Vision statement', 'Success metrics', 'Stakeholder map']}>
          <div className="qa-qs">
            {questions.map((q) => (
              <div className="a-card" key={q.text}>
                <span className="a-chip sm">
                  <Ico n={q.icon} />
                </span>
                <p className="a-body ink">{q.text}</p>
              </div>
            ))}
          </div>
        </Fig>),
      blk('Persona Development', 'user',
        'We interviewed over 20 QA engineers, managers, suppliers, and auditors to understand how they work day to day. We asked about their responsibilities, frustrations, and current tools. The result was a set of personas that represented the core users of the system: QA Engineers (who execute), Managers (who monitor), and Auditors (who verify)',
        <Fig dl={['Persona profiles', 'Empathy maps']}>
          <ProblemV01 p={P} label="Questions and User Persona"
            body={
              <span className="qa-pills">
                {personaQuestions.map((q) => (
                  <span className="a-pill line" key={q}>
                    <Ico n="chat" s />
                    {q}
                  </span>
                ))}
              </span>
            }
            mark={{ image: <img src={`${BASE}/persona.png`} alt="" width={36} height={36} className="qa-mk" /> }}
            tiles={[
              { icon: 'checklist', label: 'QA Engineers', text: 'Who execute', ac: true },
              { icon: 'eye', label: 'Managers', text: 'Who monitor' },
              { icon: 'shield', label: 'Auditors', text: 'Who verify' },
            ]} />
        </Fig>),
    ],
  },
  {
    id: 'qa-asis',
    label: '04 As-is journey',
    title: 'As-Is Journey Mapping',
    lead: 'We mapped the existing QA process step-by-step from inspection to reporting to approval. It was a patchwork of emails, Excel files, and physical documents.',
    blocks: [
      blk('Mapping the As-Is Journey', 'route', 'We identified bottlenecks like unclear communication, broken handoffs, and repeated manual work',
        <Live scroll="Journey map, scrolls sideways">
          <JourneyMap />
        </Live>,
        <Fig dl={['As-Is Journey Maps', 'Annotated Pain Points']} />),
    ],
  },
  {
    id: 'qa-bench',
    label: '05 Benchmarks and insights',
    title: 'Research and Competitor Analysis',
    lead: 'To ground our solution, we shadowed the QA teams and benchmarked competitor platforms in manufacturing and logistics.',
    blocks: [
      blk('Indirect Similar Pattern Flow Mapping', 'images', 'We noted how other tools handled data tracking, reporting, and communication.',
        <Fig dl={['Observation Notes', 'Competitor Benchmarking Deck']}>
          <div className="qa-shots">
            {shots.map((s) => (
              <div className="a-frame glass" key={s.src}>
                <img src={s.src} alt={s.alt} width={1600} height={1100} loading="lazy" />
              </div>
            ))}
          </div>
        </Fig>),
      blk('Insights and Pain Points', 'alert', 'After synthesizing all the research, we found a few core pain points driving most of the inefficiencies:',
        <Fig dl={['Affinity Diagrams', 'Insights Summary']}>
          <div className="qa-two">
            <div className="a-card qa-pain">
              <span className="a-chip sm">
                <Ico n="alert" />
              </span>
              <p className="a-mid">Communication gaps between teams caused long approval cycles.</p>
            </div>
            <div className="a-card qa-tools">
              <span className="a-label">Tools used to conduct research and documentation</span>
              <span className="qa-pills">
                <span className="a-pill line">
                  <span className="mob" aria-hidden="true" />
                  Maze
                </span>
                <span className="a-pill line">
                  <Logo n="notion" />
                  Notion
                </span>
                <span className="a-pill line">
                  <span className="mob" aria-hidden="true" />
                  Dovetail
                </span>
              </span>
            </div>
          </div>
        </Fig>),
    ],
  },
  {
    id: 'qa-scope',
    label: '06 Use cases and scope',
    title: 'Use Case Analysis',
    lead: 'We listed every possible user action: submitting reports, approving, tracking, commenting and prioritized them by frequency and importance.',
    blocks: [
      blk('High Level Use Cases', 'list', '',
        <Fig dl={['Use Case Catalog', 'Prioritized Task List']}>
          <ul className="a-card qa-rows">
            {useCases.map((u) => (
              <li className="a-row" key={u.text}>
                <span className="a-chip sm n">
                  <Ico n={u.icon} />
                </span>
                <span className="a-title">{u.text}</span>
              </li>
            ))}
          </ul>
        </Fig>),
      blk('To-Be Journey Mapping', 'flow', 'Using insights and use cases, we designed the ideal digital workflow. This included reducing handoffs, adding automated alerts, and improving visibility into status tracking. We validated it through co-creation workshops with the QA team to ensure it aligned with real needs',
        <Fig dl={['To-Be Journey Maps', 'Gap Analysis']}>
          <div className="qa-tiles">
            {toBe.map((t) => (
              <div className="a-card" key={t.text}>
                <span className="a-chip">
                  <Ico n={t.icon} />
                </span>
                <p className="a-title">{t.text}</p>
              </div>
            ))}
          </div>
        </Fig>),
      blk('Feature Prioritization and MVP Scope', 'sliders', 'We plotted features on a Value vs Effort matrix to decide what to build first.',
        <Fig dl={['MVP Feature List', 'Prioritization Matrix']}>
          <div className="a-card qa-mvp" aria-label="MVP Scoping">
            <span className="a-label">MVP Scoping</span>
            {mvp.map((r) => (
              <div className="rw" key={r.label}>
                <p className="a-label">{r.label}</p>
                <span className="qa-pills">
                  {r.items.map((t) => (
                    <span className={r.ac ? 'a-pill ac' : 'a-pill line'} key={t}>
                      {t}
                    </span>
                  ))}
                </span>
              </div>
            ))}
          </div>
        </Fig>),
    ],
  },
  {
    id: 'qa-ia',
    label: '07 Structure and learnings',
    title: 'Information Architecture',
    lead: 'After validating the use cases, I clustered them into core modules: Dashboard, Workflows, Reports, and Settings.',
    blocks: [
      blk('', '', '',
        <Fig dl={['Sitemap Diagram', 'IA Documentation']}>
          <div className="a-card qa-ia">
            <div className="qa-tiles">
              {modules.map((m) => (
                <div className="a-panel" key={m.text}>
                  <span className="a-chip sm">
                    <Ico n={m.icon} />
                  </span>
                  <p className="a-title">{m.text}</p>
                </div>
              ))}
            </div>
            <div className="a-foot qa-legend">
              <span className="a-label">Legend</span>
              {legend.map((t, k) => (
                <span className="a-row" key={t}>
                  <i style={{ opacity: 1 - k * 0.25 }} aria-hidden="true" />
                  <span className="a-small">{t}</span>
                </span>
              ))}
            </div>
          </div>
        </Fig>),
      blk('Reflection and Learnings', 'idea', '',
        <Vx fam="work" p={P}>
          <div className="qa-notes">
            {learnings.map((l) => (
              <aside className="a-card wk-d wk-why" key={l.title}>
                <span className="a-chip sm">
                  <Ico n={l.icon} />
                </span>
                <p className="a-title">{l.title}</p>
                <p className="a-small">{l.text}</p>
              </aside>
            ))}
          </div>
        </Vx>),
    ],
  },
]

export function CaseStudy3() {
  useEffect(() => {
    const previousTitle = document.title
    document.title = 'QA Platform For a Trillion Dollar Company — Abhishek Kashid'
    return () => {
      document.title = previousTitle
    }
  }, [])

  return (
    <ConceptStudy
      title="QA Platform For a Trillion Dollar Company"
      summary="This project was about transforming a complex, manual quality assurance (QA) process for one of the world’s largest automobile manufacturers into a seamless digital system."
      meta={['Sole Designer', 'Q2 2025 - Q3 2025']}
      theme={{ '--cs-next': '#0E7490', '--cs-next-hover': '#0B5F75' } as CSSProperties}
      hero={<img src={`${BASE}/hero.png`} width={1492} height={1182} alt="Dark dashboard layout with a sidebar and six content panels." fetchPriority="high" decoding="async" />}
      v10={{
        p: P,
        heroLabel: 'QA Platform · Dashboard',
        tools: [{ label: 'Product Design' }, { label: 'Primary Research' }, { label: 'Workshop' }, { label: 'Information Architect' }],
        icons: { glance: 'chart' },
        badge: <ShippedBadge>SHIPPED</ShippedBadge>,
        metaIcons: ['user', 'calendar'],
      }}
      glance={{
        summary: 'Digitalizing the QA process for a trillion-dollar automobile manufacturer.',
        more: [blk('My role', 'user', 'My role was to drive the research, product vision, UX strategy, and interface design basically taking the product from a messy manual workflow to a clear, efficient digital experience.')],
        bento: (
          <ProfileV14 p={P} cards={[
            { icon: 'alert', value: '86', unit: '%', text: 'Error rate decreased', bar: 86 },
            { icon: 'checklist', value: '82', unit: '%', text: 'Task completion rate', bar: 82 },
            { icon: 'users', value: '90', unit: '%', text: 'Adoption rate', bar: 90 },
          ]} />
        ),
      }}
      chapters={chapters}
      sections={sections}
    />
  )
}
