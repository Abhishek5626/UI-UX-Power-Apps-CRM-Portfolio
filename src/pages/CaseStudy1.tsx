/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/. Accent `[data-p=paux]`.
 *   Overview  · At a glance                 -> results-07     ResultsV07 (four of the site's numbers beside its live-classes card in a phone)
 *             · The end result              -> note card (work studies' wk-why) with the link to the site, figure-only
 *             · Why I started this?         -> the three student posts, built live (were the WhyStage scene), beside a note card
 *   Research  · What students said          -> three quote cards and the note under them (were the ProblemReel marquee), figure-only
 *             · Mapping the Student Journey -> limits-07      LimitsV07 (42+ interviewed, the two major issues) + the journey map, live, sideways scroll
 *   Product   · Product Vision              -> the feature board, whole in the 4px glass frame
 *             · Product Strategy            -> problem-14     ProblemV14 (the three roadmap phases; two shipped, the LMS next)
 *             · Program features            -> screens-03     ScreensV03 (the site's seven feature cards on a phone), figure-only
 *   Design    · Funnel Design               -> the pricing plans, whole in the 4px glass frame
 *             · Course Modules Section      -> CourseModulesBoard, live, in a white card
 *             · Proof Section               -> the proof tiles, static (were the ProofWall marquee)
 *   Results   · Results                     -> results-05     ResultsV05 (50+ students, 90% placement), figure-only
 *             · Next steps                  -> block head only
 *   Shell (v10 prop): opening-10 (the homepage as the hero, ShippedBadge kept), headings-05, chapter nav, prev/next cards.
 *   No prototype and no outcome: this is a shipped site, and its results are real.
 *   Left out: the glow video and floating emojis (looping decoration), the two "ARR 10,000,00 RPS" placeholder stats, the
 *   "@reflectnotes" placeholder quote, the repeated chat message and journey issue, the dead "Get in Touch" button and the
 *   next-project card (the shell's chapter cards and the drawer do that job).
 */
import { useEffect, useState, type CSSProperties, type ReactNode } from 'react'
import { ShippedBadge } from '../components/ShippedBadge.tsx'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { Live, blk } from './caseStudyParts.tsx'
import { Ico, Vx, type Img } from '../components/variants/parts.tsx'
import { ResultsV05, ResultsV07, R05 } from '../components/variants/Results.tsx'
import { LimitsV07 } from '../components/variants/Limits.tsx'
import { ProblemV14 } from '../components/variants/Problem.tsx'
import { ScreensV03 } from '../components/variants/Screens.tsx'

const P = 'paux'
const BASE = '/case-study-1'
const siteUrl = 'https://wonderful-button-387226.framer.app/'

/** A whole screenshot in the 4px glass frame. */
function Shot({ image, phone }: { image: Img & { width: number; height: number }; phone?: Img[] }) {
  return (
    <Vx fam="work" p={P}>
      <div className={phone ? 'a-frame glass px-shot px-desk' : 'a-frame glass px-shot'}>
        <img src={image.src} alt={image.alt} width={image.width} height={image.height} loading="lazy" decoding="async" />
      </div>
      {/* on a phone, the site's own phone versions of the same picture */}
      {phone ? (
        <div className="px-phones">
          {phone.map((x) => (
            <div className="a-frame glass" key={x.src}>
              <img src={x.src} alt={x.alt} loading="lazy" decoding="async" />
            </div>
          ))}
        </div>
      ) : null}
    </Vx>
  )
}

/** The work studies' note card (wk-why) in this page's accent. */
function Note({ label, icon, children }: { label?: string; icon?: string; children: ReactNode }) {
  return (
    <aside className="a-card wk-d wk-why" aria-label={label}>
      {label && icon ? (
        <span className="a-row">
          <span className="a-chip sm">
            <Ico n={icon} />
          </span>
          <span className="a-label">{label}</span>
        </span>
      ) : null}
      {children}
    </aside>
  )
}

/* ---- Overview: why I started this ---- */

/** What students posted, as it was shown on the old page (chat, post, review), built live and still. */
function Voices() {
  const avatar = (name: string) => <img className="px-av" src={`${BASE}/avatar-${name}.webp`} alt="" width={40} height={40} loading="lazy" />
  return (
    <div className="px-voices">
      <div className="a-card px-voice">
        <div className="a-row">
          {avatar('shreyasi')}
          <span className="a-stack">
            <span className="a-title">Shreyasi</span>
            <span className="a-label">10:31 PM</span>
          </span>
          <span className="a-chip sm px-src">
            <Ico n="chat" />
          </span>
        </div>
        <blockquote>
          <p className="a-small">My experience with that bootcamp was very average</p>
          <p className="a-small">the classes felt like recorded session</p>
        </blockquote>
      </div>
      <div className="a-card px-voice">
        <div className="a-row">
          {avatar('aniket')}
          <span className="a-stack">
            <span className="a-title">Aniket Kale</span>
            <span className="a-label">Making each pixel counts. · 2nd · 22h</span>
          </span>
          <span className="a-chip sm px-src">
            <Ico n="comment" />
          </span>
        </div>
        <blockquote>
          <p className="a-small">I got into a bootcamp due to their marketing but the actual experience of learning was so underdelivered</p>
        </blockquote>
      </div>
      <div className="a-card px-voice">
        <div className="a-row">
          <span className="px-stars" role="img" aria-label="5 stars">
            {[0, 1, 2, 3, 4].map((k) => <Ico key={k} n="star" s />)}
          </span>
          <span className="a-stack">
            <span className="a-title">Rhutuja Palav</span>
            <span className="a-label">12/04/2024</span>
          </span>
          <span className="a-chip sm px-src">
            <Ico n="star" />
          </span>
        </div>
        <blockquote>
          <p className="a-small">This felt more like a youtube recroded sessions rather then bootcamp. I felt midway that I could have gotten better ROI from youtube.</p>
        </blockquote>
      </div>
    </div>
  )
}

/* ---- Research ---- */

const quotes = [
  'I felt like I was paying for YouTube with a high price tag.',
  'The syllabus was outdated and felt obsolete.',
  'The knowledge that was shared was very basic and entry level.',
]

const journeyIssues = [
  {
    title: 'Low awareness of what good UX education looks like',
    body: 'Most students believed paying for a course meant they would be job ready. The reality hit after rejections. Portfolios and case studies were often surface level and did not match employer expectations.',
  },
  {
    title: 'Scattered, low quality learning resources',
    body: 'Students were bouncing between YouTube clips, MOOCs, and expensive bootcamps. There was lots of content but no structure, no feedback loop, and no clear progression to build real skills.',
  },
]

const journeyStages = ['Awareness', 'Consideration', 'Enroll & Learn', 'Practice & Apply', 'Placement Ready']

const journeyRows = [
  [
    'Sees ads or posts about design courses',
    'Browses multiple courses (bootcamps, MOOCs, YouTube)',
    'Joins a course expecting structured learning',
    'Works on projects or assignments',
    'Builds a case study or portfolio',
  ],
  [
    'Reads student success stories online',
    'Compares costs, benefits, reviews',
    'Watches pre-recorded videos or attends generic lectures',
    'Unsure if the work is good enough',
    'Applies for jobs but feels underprepared',
  ],
  [
    'Considers investing in a course',
    'Tries to guess which one will actually help',
    'Struggles to keep up without guidance',
    'Has no direct feedback from mentors',
    'Confidence drops after rejections',
  ],
]

const journeyPains = [
  { title: 'Analysis paralysis', lines: ['Confused by too many options', 'Unsure which courses are actually worth the cost'] },
  { title: 'Should I Enroll?.?', lines: ['Distrust from seeing many overpriced courses with weak outcomes', 'Fear of wasting money'] },
  { title: 'Creeks started…', lines: ['Feels isolated without real feedback', 'Lectures are generic and not tailored to individual struggles'] },
  { title: 'Outcasted..', lines: ['Struggles to know what “good” design looks like', 'No community to ask for advice or support'] },
  { title: 'Placement Readiness', lines: ['Case studies feel weak compared to job expectations', 'Lacks technical edge (coding, Framer, React)'] },
]

function JourneyMap() {
  return (
    <div className="px-map">
      <p className="px-map-cap">Journey Mapping of these 2 Persona</p>
      <table>
        <thead>
          <tr>
            <td />
            {journeyStages.map((stage) => (
              <th key={stage} scope="col">
                {stage}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {journeyRows.map((row, r) => (
            <tr key={r}>
              {r === 0 ? (
                <th scope="rowgroup" rowSpan={3} className="px-who">
                  <span className="px-who-h">Key Steps</span>
                  <span>
                    <img loading="lazy" src={`${BASE}/persona-aspiring.png`} alt="" width={40} height={40} />
                    Aspiring Designer
                  </span>
                  <span>
                    <img loading="lazy" src={`${BASE}/persona-junior.png`} alt="" width={40} height={40} />
                    Junior Designer
                  </span>
                </th>
              ) : null}
              {row.map((step) => (
                <td key={step}>{step}</td>
              ))}
            </tr>
          ))}
          <tr className="px-pain">
            <th scope="row">Painpoint</th>
            {journeyPains.map((pain) => (
              <td key={pain.title}>
                <strong>{pain.title}</strong>
                {pain.lines.map((line) => (
                  <span key={line}>{line}</span>
                ))}
              </td>
            ))}
          </tr>
        </tbody>
      </table>
    </div>
  )
}

/* ---- Design: the course modules section, live ---- */

const moduleFilters = ['All', 'UX Research', 'Case Study', 'AI', 'Design System', 'UI', 'UX'] as const
type ModuleFilter = (typeof moduleFilters)[number]
type CourseModule = { id: string; number: string; title: string; category: Exclude<ModuleFilter, 'All'>; image: string; imageWidth: number; imageHeight: number; alt: string }

const courseModules: CourseModule[] = [
  { id: 'case-study-1', number: '1', title: 'Case Study 1 – With Guidance', category: 'Case Study', image: `${BASE}/hub-card-case-study.webp`, imageWidth: 536, imageHeight: 213, alt: 'Collaborative case study document with Abhishek and Shreyasii cursors.' },
  { id: 'chatgpt', number: '1', title: 'AI Research with ChatGPT', category: 'AI', image: `${BASE}/hub-card-chatgpt.png`, imageWidth: 536, imageHeight: 213, alt: 'ChatGPT prompt card asking for a four-week UX research plan.' },
  { id: 'interviews', number: '1', title: 'Stakeholder Interviews', category: 'UX Research', image: `${BASE}/hub-card-interviews.webp`, imageWidth: 536, imageHeight: 213, alt: 'Video call window with stakeholder avatars for an interview session.' },
  { id: 'foundation', number: '1', title: 'UX Foundation', category: 'UX', image: `${BASE}/hub-card-foundation.webp`, imageWidth: 512, imageHeight: 203, alt: 'Purple chips labeled Core Product Statement and User Personas.' },
  { id: 'design-system', number: '1', title: 'Building an MVP Design System', category: 'Design System', image: `${BASE}/hub-card-design-system.jpg`, imageWidth: 512, imageHeight: 203, alt: 'Design system canvas with tooltip, status, and pagination components.' },
  { id: 'buttons', number: '1', title: 'Button Components & Interaction States', category: 'UI', image: `${BASE}/hub-card-buttons.webp`, imageWidth: 512, imageHeight: 203, alt: 'Primary, outlined, and text Button CTA variants on a dark field.' },
]

const modulesPageSize = 6

function CourseModulesBoard() {
  const [filter, setFilter] = useState<ModuleFilter>('All')
  const [visibleCount, setVisibleCount] = useState(modulesPageSize)
  const [expandedId, setExpandedId] = useState<string | null>(null)

  const filtered = filter === 'All' ? courseModules : courseModules.filter((module) => module.category === filter)
  const visible = filtered.slice(0, visibleCount)
  const canLoadMore = visibleCount < filtered.length

  useEffect(() => {
    setVisibleCount(modulesPageSize)
    setExpandedId(null)
  }, [filter])

  return (
    <div className="cs1-modules" aria-label="Course modules">
      <div className="cs1-modules-filters" role="tablist" aria-label="Module categories">
        {moduleFilters.map((item) => {
          const selected = filter === item
          return (
            <button key={item} type="button" role="tab" aria-selected={selected} className={selected ? 'cs1-modules-filter is-active' : 'cs1-modules-filter'} onClick={() => setFilter(item)}>
              {item}
            </button>
          )
        })}
      </div>

      <ul className="cs1-modules-grid">
        {visible.map((module) => {
          const expanded = expandedId === module.id
          return (
            <li key={module.id} className="cs1-modules-card">
              <div className="cs1-modules-media">
                <img src={module.image} alt={module.alt} width={module.imageWidth} height={module.imageHeight} loading="lazy" decoding="async" />
              </div>
              <div className="cs1-modules-meta">
                <div className="cs1-modules-copy">
                  <p className="cs1-modules-number">{module.number}</p>
                  <h3 className="cs1-modules-title">{module.title}</h3>
                  {expanded ? <p className="cs1-modules-category">{module.category}</p> : null}
                </div>
                <button
                  type="button"
                  className={expanded ? 'cs1-modules-chevron is-open' : 'cs1-modules-chevron'}
                  aria-expanded={expanded}
                  aria-label={expanded ? `Hide category for ${module.title}` : `Show category for ${module.title}`}
                  onClick={() => setExpandedId(expanded ? null : module.id)}
                >
                  <span aria-hidden="true" />
                </button>
              </div>
            </li>
          )
        })}
      </ul>

      {filtered.length === 0 ? <p className="cs1-modules-empty">No modules in this category yet.</p> : null}

      <button
        type="button"
        className="cs1-modules-more"
        disabled={!canLoadMore}
        aria-disabled={!canLoadMore}
        onClick={() => {
          if (!canLoadMore) return
          setVisibleCount((count) => count + modulesPageSize)
        }}
      >
        Load More
      </button>
    </div>
  )
}

/** The proof section: success numbers and what students get, as on the site (only copy from this page). */
const proof = {
  stats: [
    { icon: 'target', value: '90%', label: 'Placement success rate.' },
    { icon: 'users', value: '50+', label: 'Students trained so far.' },
  ],
  notes: [
    { icon: 'comment', title: 'Personal Feedback', body: 'Receive weekly feedback on your bootcamp progress in Figma.' },
    { icon: 'compass', title: 'Career Mentorship', body: 'Gain career mentorship from Abhishek and the community of 50+ students.' },
    { icon: 'team', title: 'Cohort Based Learning', body: 'Stay motivated in cohort of like-minded designer around the world.' },
  ],
}

function ProofTiles() {
  return (
    <Vx fam="work" p={P}>
      <div className="px-proof">
        {proof.stats.map((s) => (
          <div className="a-card px-stat" key={s.label}>
            <span className="a-chip sm">
              <Ico n={s.icon} />
            </span>
            <p className="a-big">{s.value}</p>
            <p className="a-small">{s.label}</p>
          </div>
        ))}
        {proof.notes.map((n) => (
          <div className="a-card" key={n.title}>
            <span className="a-chip sm">
              <Ico n={n.icon} />
            </span>
            <p className="a-title">{n.title}</p>
            <p className="a-small">{n.body}</p>
          </div>
        ))}
      </div>
    </Vx>
  )
}

/* ---- Product: the site's feature cards, as on a phone ---- */

const featureCards = [
  { label: 'Live classes', icon: 'play', title: 'Live Figma classes', text: '', image: { src: `${BASE}/phone-live.webp`, alt: 'Live Figma classes: presenter video grid above Figma mobile app screens.' } },
  { label: 'Feedback', icon: 'comment', title: 'Personal Feedback', text: 'Receive weekly feedback on your bootcamp progress in Figma.', image: { src: `${BASE}/phone-feedback.webp`, alt: 'Personal Feedback: receive weekly feedback on your bootcamp progress in Figma.' } },
  { label: 'Cohort', icon: 'team', title: 'Cohort Based Learning', text: 'Stay motivated in cohort of like-minded designer around the world.', image: { src: `${BASE}/phone-cohort.webp`, alt: 'Cohort Based Learning: stay motivated in cohort of like-minded designer around the world.' } },
  { label: 'Mentorship', icon: 'compass', title: 'Career Mentorship', text: 'Gain career mentorship from Abhishek and the community of 50+ students.', image: { src: `${BASE}/phone-mentor.webp`, alt: 'Career Mentorship: gain career mentorship from Abhishek and the community of 50+ students.' } },
  { label: 'Expert', icon: 'medal', title: 'Industry Expert Educator', text: 'Learn live from Industry Expert Designer working in KPMG.', image: { src: `${BASE}/phone-expert.webp`, alt: 'Industry Expert Educator: learn live from Industry Expert Designer working in KPMG.' } },
  { label: 'Coding', icon: 'laptop', title: 'Core Coding Sessions', text: 'Keep it consistent. Build flexible, scalable design systems that make every project smoother and easier to manage.', image: { src: `${BASE}/phone-coding.webp`, alt: 'HTML, CSS, and React logos on a dark purple coding strip.' } },
  { label: 'Learning hub', icon: 'school', title: 'Your Personal Learning Hub', text: 'Learn the exact Figma workflow I use to build clean, scalable UI—smart text styles, auto layout, and color systems that just make sense. Curated with real design scenarios in mind.', image: { src: `${BASE}/phone-hub.webp`, alt: 'Personal learning hub MasterClass dashboard with sidebar navigation, search, and Continue Learning empty state.' } },
]

const chapters = [
  { name: 'Overview', detail: 'The front door to my learning program', id: 'px-overview' },
  { name: 'Research', detail: 'What students told me', id: 'px-research' },
  { name: 'Product', detail: 'Vision, strategy and roadmap', id: 'px-product' },
  { name: 'Design', detail: 'From strategy to design features', id: 'px-design' },
  { name: 'Results', detail: 'Results and next steps', id: 'px-results' },
]

const overviewMore: Section['blocks'] = [
  blk('', '', '',
    <Vx fam="work" p={P}>
      <Note label="The end result" icon="external">
        <p className="a-small">
          The end result is <a href={siteUrl} target="_blank" rel="noreferrer">this site</a>. But the process wasn’t just about visuals, it started way earlier, with
          research, strategy, and figuring out if this course even needed to exist.
        </p>
      </Note>
    </Vx>),
  blk('Why I started this?', 'idea',
    'This whole thing started because of what I kept seeing on LinkedIn. Students were spending a lot of money on bootcamps and online programs, yet when they shared their portfolios, their work looked basic. Their case studies were weak, their design thinking wasn’t strong, and many of them still struggled to land jobs.',
    <Vx fam="work" p={P}>
      <div className="px-why">
        <Voices />
        <Note>
          <p className="a-small">
            It wasn’t their fault. They were trying. The problem was that the courses they joined were not teaching them properly. No real feedback, no sense of
            community, no placement guidance. Watching this over and over was frustrating, and it made me want to create a better way.
          </p>
          <p className="a-small">
            That’s when I started my own program. At first it was only about UI and UX, but the new redesign now expands it to cover Framer, React, CSS, and HTML.
          </p>
        </Note>
      </div>
    </Vx>),
]

const sections: Section[] = [
  {
    id: 'px-research',
    label: '02 Research',
    title: 'The Problem',
    lead: 'Before creating anything, I interviewed aspiring designers and junior designers. I mapped their frustrations into simple journey maps and validated the findings in small workshops.',
    blocks: [
      // The three quotes and what came of them carry their own words, so this block is figure-only.
      blk('', '', '',
        <Vx fam="work" p={P}>
          <div className="px-quotes">
            {quotes.map((q, k) => (
              <figure className="a-card" key={q}>
                <span className="a-row">
                  <span className="a-chip sm">
                    <Ico n="quote" />
                  </span>
                  <span className="a-label">{['First', 'Second', 'Third'][k]}</span>
                </span>
                <blockquote className="a-body ink">{q}</blockquote>
              </figure>
            ))}
            <Note label="What came of it" icon="idea">
              <p className="a-small">
                The first two became the foundation of the original program. The third one is what pushed me to expand into technical modules like Framer, HTML, CSS, and
                React in the redesign.
              </p>
            </Note>
          </div>
        </Vx>),
      blk('Mapping the Student Journey', 'route',
        'I interviewed 42 plus aspiring and junior designers to better understand where current UX education is failing learners. What we heard repeatedly shaped the course and the redesign.',
        <LimitsV07 p={P} lead={{ icon: 'users', label: 'Designers interviewed', value: '42', unit: '+' }}
          cards={journeyIssues.map((issue, k) => ({ icon: k ? 'layers' : 'school', pill: { icon: 'alert', text: 'Major issue' }, title: issue.title, text: issue.body }))} />,
        <Live scroll="Journey map, scrolls sideways">
          <JourneyMap />
        </Live>),
    ],
  },
  {
    id: 'px-product',
    label: '03 Product',
    title: 'Thinking Like a Product Owner',
    lead: 'At this point I stopped thinking like “just a designer” and started thinking like a product manager. If this was a product, what was its vision, strategy, and roadmap?',
    blocks: [
      blk('Product Vision', 'target', 'A program that transforms motivated learners into job-ready designers with mentorship, community, and technical skills.',
        <Shot image={{ src: `${BASE}/owner-bento.webp`, width: 1024, height: 452, alt: 'Product owner feature board showing 48+ comprehensive modules, exclusive community, get certified, and 12+ hands-on lessons.' }} phone={[
          { src: `${BASE}/owner-community.webp`, alt: 'Exclusive community.' },
          { src: `${BASE}/owner-modules.webp`, alt: '48+ comprehensive modules.' },
          { src: `${BASE}/owner-certified.webp`, alt: 'Get certified: build the skills you need to deep dive practical courses.' },
          { src: `${BASE}/owner-lessons.webp`, alt: '12+ hands on lessons, learn by designing.' },
        ]} />),
      blk('Product Strategy', 'compass', 'Focus on student needs (mentorship, community, technical edge), study the market (bootcamps, MOOCs, YouTube), and stand out with live sessions, Discord support, and coding modules.',
        <ProblemV14 p={P} builtLabel="Shipped" plannedLabel="Next step" steps={[
          { icon: 'users', title: 'Phase 1', text: 'Launch live UI/UX program with mentorship and community.', built: true },
          { icon: 'laptop', title: 'Phase 2', text: 'Redesign website and introduce coding modules (Framer, HTML, CSS, React).', built: true },
          { icon: 'school', title: 'Phase 3', text: 'Expand into LMS for structured learning and scale placements.', built: false },
        ]} />),
      // screens-03 carries each feature's name and words, so it is figure-only.
      blk('', '', '',
        <ScreensV03 p={P} icon="mobile" title="Program features" small="The site’s feature cards, on a phone." shots={featureCards} />),
    ],
  },
  {
    id: 'px-design',
    label: '04 Design',
    title: 'From Strategy to Design Features',
    lead: 'Translating product goals into design features was one of those moments where the product and UX roles blended together.',
    blocks: [
      blk('Funnel Design', 'filter', 'Users move from awareness of their pain points to seeing proof to signing up without friction.',
        <Shot image={{ src: `${BASE}/strategy-pricing-plans.webp`, width: 1078, height: 622, alt: 'Two pricing cards for Gen Alpha Academy Full Course, showing ₹13,500 and ₹62,500 one-time plans with enroll and feature lists.' }} phone={[
          { src: `${BASE}/phone-price-course.webp`, alt: 'Gen Alpha Academy Full Course, ₹13,500 one time payment: PAUx Academy full course, community access, certification and 5 personal sessions with the mentor.' },
          { src: `${BASE}/phone-price-mentorship.webp`, alt: 'Full Course + Personal Mentorship, ₹60,000 one time payment: PAUx Academy full course, community access, certification and 5 personal sessions with the mentor.' },
        ]} />),
      blk('Course Modules Section', 'grid', 'Clear split between design fundamentals and new coding modules so students know exactly what they’re getting.',
        <Live>
          <CourseModulesBoard />
        </Live>),
      blk('Proof Section', 'star', 'Success stories and placement stats up front to build trust.', <ProofTiles />),
    ],
  },
  {
    id: 'px-results',
    label: '05 Results',
    title: 'Results and Next Steps',
    lead: 'Within 1 year of establishing the Academy.',
    blocks: [
      blk('', '', '',
        <ResultsV05 p={P} pill="" cards={[
          { icon: 'users', label: 'Students trained so far.', value: '50', unit: '+', viz: R05.ring('school') },
          { icon: 'target', label: 'Placement success rate.', value: '90', unit: '%', viz: R05.gauge(90) },
        ]} />),
      blk('HTML, CSS, React', 'laptop', 'New redesign introduces coding modules to give students an extra edge. Next step is to roll out an LMS while keeping the live mentorship and community at the core.'),
    ],
  },
]

export function CaseStudy1() {
  useEffect(() => {
    const previousTitle = document.title
    document.title = 'PAUx Academy — Abhishek Kashid'
    return () => {
      document.title = previousTitle
    }
  }, [])

  return (
    <ConceptStudy
      title="PAUx Academy"
      summary="I built a website that acts as the front door to my UX/UI learning program."
      meta={['Website', 'Q2 2023 - Q2 2024']}
      role="Sole Designer"
      theme={{ '--cs-next': '#8B3DC8', '--cs-next-hover': '#7230A6' } as CSSProperties}
      hero={
        <img
          src={`${BASE}/hero-ui.webp`}
          width={1024}
          height={469}
          alt="Designer OS homepage hero reading “Be an Gen Alpha Designer,” with live-class stats, Request a Callback and Download Curriculum actions, and a glowing purple portal."
          fetchPriority="high"
          decoding="async"
        />
      }
      v10={{
        p: P,
        heroLabel: 'PAUx Academy · Homepage',
        tools: [{ label: 'Product Design' }, { label: 'Website Design' }, { label: 'Strategy & Execution' }],
        icons: { glance: 'chart' },
        badge: <ShippedBadge>SHIPPED</ShippedBadge>,
        metaIcons: ['window', 'calendar'],
      }}
      glance={{
        summary:
          'This wasn’t just a landing page project. The site had to explain what I teach, show how it’s different from every other design course, build trust, and guide visitors into becoming students.',
        more: overviewMore,
        bento: (
          <ResultsV07 p={P} image={{ src: `${BASE}/phone-live.webp`, alt: 'Live Figma classes: presenter video grid above Figma mobile app screens.' }} items={[
            { icon: 'users', label: 'Students enrolled', value: '100', unit: '+' },
            { icon: 'target', label: 'Placement rate', value: '90', unit: '%' },
            { icon: 'layers', label: 'Comprehensive modules', value: '48', unit: '+' },
            { icon: 'edit', label: 'Hands on lessons', value: '12', unit: '+' },
          ]} />
        ),
      }}
      chapters={chapters}
      sections={sections}
    />
  )
}
