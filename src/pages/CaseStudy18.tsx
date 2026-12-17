/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/.
 *   Overview        · At a glance              -> results-14     ResultsV14
 *   The challenge   · Who it is for            -> profile-12     ProfileV12
 *                   · The problem              -> problem-02     ProblemV02
 *                   · Constraints              -> limits-05      LimitsV05
 *   Discovery       · Inspiration board        -> inspiration-03 InspirationV03
 *                   · Competitive patterns     -> inspiration-16 InspirationV16
 *                   · The insight              -> problem-04     ProblemV04
 *   Ideation        · Wireframes and collages  -> compared-08    ComparedV08
 *                   · Three directions         -> compared-09    ComparedV09
 *   How it works    · all four steps            -> screens-02     ScreensV02 (the chapter's only block)
 *   Designing trust · all four notes           -> decisions-07   DecisionsV07 (the chapter's only block)
 *   Design system   · Foundations              -> system-15      SystemV15
 *                   · Components               -> system-11      SystemV11
 *                   · On a phone               -> screens-03     ScreensV03
 *   Outcome         · Targets                  -> results-04     ResultsV04
 *                   · Demo                     -> timeline-14    TimelineV14
 *                   · Compromises + test next  -> limits-12      LimitsV12 (under "What I would test next")
 *   Shell (v10 prop): opening -> opening-10 (role bar holds My role + tools), chapter + block heads -> headings-05, prev/next cards.
 */
import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { type Direction } from '../components/case-kit/Directions.tsx'
import { ResultsV04, ResultsV14 } from '../components/variants/Results.tsx'
import { ProfileV12 } from '../components/variants/Profile.tsx'
import { ProblemV02, ProblemV04 } from '../components/variants/Problem.tsx'
import { LimitsV05, LimitsV12, Sketch } from '../components/variants/Limits.tsx'
import { InspirationV03, InspirationV16 } from '../components/variants/Inspiration.tsx'
import { ComparedV08, ComparedV09, Wireframe } from '../components/variants/Compared.tsx'
import { TimelineV14 } from '../components/variants/Timeline.tsx'
import { ScreensV02, ScreensV03 } from '../components/variants/Screens.tsx'
import { DecisionsV07, Keys } from '../components/variants/Decisions.tsx'
import { SystemV11, SystemV15, Viz } from '../components/variants/System.tsx'
import { AcrFilters, AcrIncident, AcrNav, AcrPills, AcrRange, AcrSearch } from '../components/variants/AcrParts.tsx'
import data from './case-data/agent-control-room.json'

/**
 * Agent Control Room (OpsPilot): freelance client project under NDA, problem first; no review-round quotes. Story order mixes three sources: Quik's chapters and left nav,
 * Elly Hsieh's process story (challenge, discovery, ideation, review, compromises, next steps) and
 * Dousan Miao's impact story (stats, constraints, how it works, demo, impact).
 */
const PROTOTYPE = 'https://agentcontrolroom.vercel.app'
const BASE = '/case-study-18'

// Quick sketches of the three directions compared in Ideation.
const DIRECTIONS: Direction[] = [
  { name: 'Log viewer', idea: 'Alerts on top, a searchable stream of run logs below.', good: 'Familiar to engineers; nothing new to learn.', bad: 'Shows what happened, never asks "is the answer right?".',
    sketch: [[4, 6, 92, 14, 'alert'], [4, 26, 30, 6, 'line'], [4, 38, 92, 6, 'line'], [4, 48, 80, 6, 'line'], [4, 58, 88, 6, 'line'], [4, 68, 70, 6, 'line'], [4, 78, 84, 6, 'line'], [4, 88, 60, 6, 'line']] },
  { name: 'Chat assistant', idea: 'Ask why a run failed and get an explanation back.', good: 'Friendly, and quick for one-off questions.', bad: 'Hides the evidence behind a summary you still have to trust.',
    sketch: [[30, 8, 62, 14, 'me'], [8, 28, 70, 22, 'bubble'], [40, 56, 52, 12, 'me'], [8, 72, 56, 10, 'bubble'], [6, 86, 88, 10, 'input']] },
  { name: 'Review queue', idea: 'Alerts and traces feed a queue where a person checks each answer.', good: 'Puts the human decision first, with the sources beside it.', bad: 'More to build: queue, scoring and bulk actions.', chosen: true,
    sketch: [[4, 6, 92, 9, 'alert'], [4, 20, 26, 74, 'panel'], [34, 20, 40, 74, 'panel'], [37, 26, 30, 5, 'line'], [37, 35, 34, 5, 'line'], [37, 44, 24, 5, 'line'], [78, 20, 18, 74, 'panel'], [80, 26, 14, 8, 'accent'], [80, 37, 14, 8, 'input'], [80, 48, 14, 8, 'input']] },
]

const chapters = [
  { name: 'Overview', detail: 'Wrong answers, not crashes', id: 'ac-overview' },
  { name: 'The challenge', detail: 'Agents fail quietly', id: 'ac-challenge' },
  { name: 'Discovery', detail: 'What others got right', id: 'ac-discovery' },
  { name: 'Ideation', detail: 'From wireframes to a direction', id: 'ac-ideation' },
  { name: 'How it works', detail: 'Alert, trace, review', id: 'ac-flows' },
  { name: 'Designing trust', detail: 'Approve only what you checked', id: 'ac-trust' },
  { name: 'Design system', detail: 'Tokens and components', id: 'ac-system' },
  { name: 'Outcome', detail: 'What I would test next', id: 'ac-outcome' },
]

const shot = (name: string, alt: string, width = 2000, height = 1250) => (
  <img className="cs-media ac-shot" src={`/case-study-18/${name}.webp`} width={width} height={height} alt={alt} loading="lazy" />
)
const img = (name: string, alt: string) => ({ src: `${BASE}/${name}.webp`, alt })
const AUTO = ['auto']

// ---- data for the variants, all from this case study (this file + agent-control-room.json) ----
const SCREENS = [
  { key: 'runs', label: 'Runs list', icon: 'list' },
  { key: 'trace', label: 'Run trace', icon: 'flow' },
  { key: 'review', label: 'Review queue', icon: 'checklist' },
  { key: 'alerts', label: 'Alerts', icon: 'alert' },
].map((s) => ({
  ...s,
  image: img(`design-${s.key}`, `The designed ${s.label} screen`),
  refs: data.refs
    .filter((r) => r.usedIn.some((u) => u.screen === s.label))
    .map((r) => ({ src: `${BASE}/refs/${r.id}.webp`, app: r.app, take: r.take, part: r.usedIn.filter((u) => u.screen === s.label).map((u) => u.part).join(' · ') })),
}))
const refShot = (id: string) => `${BASE}/refs/${id}.webp`
const review = data.screens[2]
const reviewNote = (n: number) => review.notes.find((x) => x.n === n)!
const colors = data.tokens.colors.flatMap((g) => g.items)
const token = (name: string) => colors.find((c) => c.name === name)!
const STEPS = [
  { icon: 'alert', title: '1. Spot it', text: 'The alert names the problem in plain words: "Refunds API rate limited", the agent and how long it has been firing. Firing rows are tinted red. Clicking a row opens the run that caused it.', video: { src: `${BASE}/alert-open.mp4`, label: 'Switching the chart range, hovering the firing refunds alert, and clicking it to open its run' } },
  { icon: 'search', title: '2. Understand it', text: 'The trace shows the run as a timeline and a list of eleven steps. The failed step is red. Its detail shows the error, the request, and the agent’s own reasoning in plain language: it hit a rate limit, waited, and retried with smaller pages.', video: { src: `${BASE}/replay.mp4`, label: 'Replaying the run: a playhead sweeps the timeline as each step lights up, then steps and tabs are opened and the response is copied' } },
  { icon: 'checklist', title: '3. Check and fix it', text: 'The agent recovered, but it was unsure of its answer and sent it for review. The answer is split into claims to check. One is flagged: the refund total. Opening it shows the sum, with one refund that should not be in it.', video: { src: `${BASE}/fix-total.mp4`, label: 'Hovering claims highlights their sentences; Approve is blocked while the total is flagged; the total opens, and $1,860 replaces $2,140' } },
  { icon: 'check', title: '4. Close the loop', text: 'The reviewer approves the corrected answer. The replies go out, the item leaves the queue, and the alert that started it all turns to Resolved, with the fix recorded in the incident history.', video: { src: `${BASE}/approve.mp4`, label: 'Approving the corrected answer: the tick draws in, the item leaves the queue, and View alert shows the refunds alert turning to Resolved' } },
]
const TRUST = [
  { icon: 'checklist', title: 'Claims, not paragraphs', text: 'A paragraph is hard to verify. A list of claims is easy. Each claim links to the sentence it came from, so hovering a claim highlights its source in the answer, and sources are always one click away.', alt: 'The corrected answer: all three claims checked, the total now $1,860 in green, Partly correct selected and a comment explaining the fix', file: 'review-fixed.webp' },
  { icon: 'coins', title: 'Show the math', text: 'When the agent adds things up, the reviewer sees the sum. One click replaces the wrong total, and the reason is written into the comment automatically, so the agent learns from the correction.', alt: 'The flagged total opened: four refunds listed, #8809 struck out as under $500, and the correct total of $1,860 with a Use $1,860 button', file: 'review-flag.webp' },
  { icon: 'hand', title: 'Friction in the right place', text: 'Approve stays disabled while any claim is flagged: it shakes and points to the problem instead. Reject needs a short press and hold instead of a confirm dialog. Approving a clean answer is instant, and every decision can be undone from the toast.', alt: 'Ticking two items raises the bulk bar; a short tap on Hold to reject does nothing, a full hold sends the run back with an Undo toast', file: 'hold-reject.mp4' },
  { icon: 'grid', title: 'Keyboard first', text: 'Reviewers clear many runs a day. A approves, E edits, J and K move through the queue, 1 to 3 set the verdict and holding X rejects, so the hands never leave the keyboard.', alt: 'Keys in the review queue', file: '' },
]
const KEYS: [string, string][] = [['A', 'approves'], ['E', 'edits'], ['J K', 'move through the queue'], ['1–3', 'set the verdict'], ['hold X', 'rejects']]
const ON_PHONE = 'The top bar keeps only icons, panels stack, and the review actions stay pinned at the bottom of the screen within thumb reach.'
const ALERTS_ALT = 'Alerts page: two alerts firing, a 30-day chart of failed runs with three red spikes, and the alerts table'

const sections: Section[] = [
  {
    id: 'ac-challenge',
    label: '02 The challenge',
    title: 'Agents rarely crash. They return confident, wrong answers.',
    lead: 'Teams now run AI agents for support, invoices and research. When one goes wrong, the logs show what it ran but not whether its answer was right, so the team often hears about it from a customer.',
    blocks: [
      { title: 'Who it is for', icon: 'user', text: 'An operations lead at a 50-person company who runs six agents next to their real job. They need to know when an agent goes wrong, understand why, and fix it before a customer is affected. They are not an engineer, and they will not read raw JSON.', ratios: AUTO, figure: (
        <ProfileV12 icon="user" title="An operations lead at a 50-person company" body="Runs six agents next to their real job." image={img('alerts', ALERTS_ALT)}
          footLabel="From the prototype" footPill={{ icon: 'alert', text: 'Alerts' }} needsTitle="What they need" needsLabel="And what they will not do"
          needs={[{ icon: 'bell', text: 'Know when an agent goes wrong', picked: true }, { icon: 'search', text: 'Understand why', picked: true }, { icon: 'shield', text: 'Fix it before a customer is affected', picked: true }, { icon: 'bot', text: 'Six agents' }, { icon: 'user', text: 'Not an engineer' }, { icon: 'doc', text: 'No raw JSON' }]} />
      ) },
      { title: 'The problem', icon: 'alert', text: 'Monitoring tools treat agents like servers: up, down, slow. But an agent that is up can still send a customer the wrong refund. The real question is "can I trust this answer?", and no screen answered it. People checked answers in spreadsheets, or not at all.', ratios: AUTO, figure: (
        <ProblemV02 pill={{ icon: 'alert', text: 'Agents fail quietly' }} title="Agents rarely crash. They return confident, wrong answers." body="Monitoring tools treat agents like servers: up, down, slow."
          tags={[{ icon: 'up', text: 'Up' }, { icon: 'down', text: 'Down' }, { icon: 'clock', text: 'Slow' }]} quoteLabel="The real question" quote="“Can I trust this answer?”" note={{ icon: 'eye', text: 'No screen answered it' }}
          image={img('alerts', ALERTS_ALT)} />
      ) },
      { title: 'Constraints', icon: 'sliders', text: 'People check in between other work, so every screen has to make sense in a few seconds. A single run can have more than ten steps. A review must be possible without reading code. Approving must never be one careless click, yet a reviewer clearing fifty runs a day cannot be slowed down by dialogs.', ratios: AUTO, figure: (
        <LimitsV05 icon="sliders" title="Four constraints" small="What every screen had to work within" cards={[
          { icon: 'clock', pill: { icon: 'timer', text: 'A few seconds' }, title: 'Between other work', text: 'Every screen has to make sense in a few seconds.', sketch: Sketch.bar(0.15) },
          { icon: 'flow', pill: { icon: 'list', text: 'More than ten' }, title: 'Long runs', text: 'A single run can have more than ten steps.', sketch: Sketch.steps(11, 6) },
          { icon: 'doc', pill: { icon: 'eye', text: 'No code' }, title: 'Without reading code', text: 'A review must be possible without reading code.', sketch: Sketch.doc() },
          { icon: 'hand', pill: { icon: 'checklist', text: 'Fifty runs a day' }, title: 'Never one careless click', text: 'Yet a reviewer clearing fifty runs a day cannot be slowed down by dialogs.', sketch: Sketch.rise(10) },
        ]} />
      ) },
    ],
  },
  {
    id: 'ac-discovery',
    label: '03 Discovery',
    title: 'What others got right, and the gap they left',
    lead: 'I studied the tools this audience already uses for agents, evaluation and incidents, then mapped which patterns to keep for each screen.',
    blocks: [
      { title: 'Inspiration board', icon: 'image', text: 'I collected references for every screen on a Mobbin board, grouped by screen and by element: alert tables, run timelines, step details, review queues, scoring and bulk actions. Each group ended with a note on what to build. Pick a screen: each row says what I took and which part of the product it became. Open a row to see the reference large.', ratios: AUTO, figure: (
        <InspirationV03 title={`${data.refs.length} references on a Mobbin board`} small="Each one sits beside the part of the product it became" source="Mobbin" product="Agent Control Room" screens={SCREENS} />
      ) },
      { title: 'Competitive patterns', icon: 'search', text: 'Browserbase showed a run as a timeline. LangChain made each step inspectable. Braintrust scored answers against a rubric. incident.io kept alerts calm and scannable. Relevance AI handled bulk actions. Each solved one part well, but none joined them into one path from alert to fix.', ratios: AUTO, figure: (
        <InspirationV16 image={img('patterns', 'Six references with what each taught: Browserbase run timeline, LangChain inspectable steps, Braintrust scoring, incident.io alert table, Relevance AI bulk actions, OpenAI Platform health view')}
          imageLabel="What each reference taught" count="5" countLabel="tools, each solved one part well" label="None joined them into one path from alert to fix" rows={[
            { src: refShot('a70eca33'), app: 'Browserbase', text: 'Showed a run as a timeline.', icon: 'flow', part: 'Run trace · Mini timeline' },
            { src: refShot('530a288a'), app: 'LangChain', text: 'Made each step inspectable.', icon: 'search', part: 'Run trace · Selected step' },
            { src: refShot('40ea921b'), app: 'Braintrust', text: 'Scored answers against a rubric.', icon: 'checklist', part: 'Review queue · Scoring card' },
            { src: refShot('17cf085a'), app: 'incident.io', text: 'Kept alerts calm and scannable.', icon: 'alert', part: 'Alerts · Alerts table' },
            { src: refShot('860b4d5d'), app: 'Relevance AI', text: 'Handled bulk actions.', icon: 'layers', part: 'Review queue · Bulk bar' },
          ]} />
      ) },
      { title: 'The insight', icon: 'idea', text: 'Every tool shows what the agent did. None helps a person decide whether its answer is right. So the review, not the log, became the centre of the product, and alerts and traces became the way in.', ratios: AUTO, figure: (
        <ProblemV04 icon="bulb" label="The insight" title="None helps a person decide whether its answer is right." body="So the review, not the log, became the centre of the product."
          panels={[{ icon: 'list', label: 'Every tool shows', value: 'What the agent did', neutral: true }, { icon: 'checklist', label: 'Became the centre', value: 'The review' }]}
          image={<img src={`${BASE}/review-fixed.webp`} alt="The review queue: the agent's answer split into claims, with the reviewer's checklist beside it" loading="lazy" />} />
      ) },
    ],
  },
  {
    id: 'ac-ideation',
    label: '04 Ideation',
    title: 'From wireframes to a direction',
    lead: 'I sketched each screen as a wireframe and a collage of references, then compared three directions against one question: can a person tell whether the answer is right?',
    blocks: [
      { title: 'Wireframes and collages', icon: 'layout', text: 'Each screen started as a wireframe built from the board, next to a collage of the references it borrowed from, so every layout decision traced back to a pattern people already know. Step through the decisions to see why each part is there and where it came from, or press Build it to watch the screen come together.', ratios: AUTO, figure: (
        <ComparedV08 icon="checklist" title="Review queue" small={`${review.boxes.length} numbered boxes, each traced to a reference`} win="Agent Control Room · Review queue"
          states={[
            { label: 'Wireframe', icon: 'grid', view: <Wireframe boxes={review.boxes} ratio={`${review.frame[0]} / ${review.frame[1]}`} label={`Review queue wireframe: ${review.boxes.length} numbered boxes`} /> },
            { label: 'Screen', icon: 'spark', view: <img src={`${BASE}/design-review.webp`} alt="The designed Review queue screen" /> },
          ]}
          notes={[5, 6].map((n, k) => ({ icon: k ? 'spark' : 'quote', neutral: !k, label: `${n} · ${reviewNote(n).what}`, text: reviewNote(n).why }))}
          refsLabel="References in this screen" refs={[...new Set(review.boxes.map((b) => data.refs.find((r) => r.id === b.ref)?.app).filter((a): a is string => !!a))]} />
      ) },
      { title: 'Three directions', icon: 'route', text: 'A log viewer with alerts on top was familiar but left the "is it right?" question open. A chat assistant that explains failures was friendly but hid the evidence. A review queue at the centre, fed by alerts and traces, put the human decision first. I took the third one forward.', ratios: AUTO, figure: (
        <ComparedV09 chosenLabel="Taken forward" items={DIRECTIONS.map((d, k) => ({ ...d, icon: ['list', 'chat', 'checklist'][k] }))} />
      ) },
    ],
  },
  {
    id: 'ac-flows',
    label: '05 How it works',
    title: 'From alert to fix in four steps',
    lead: 'One path joins the three screens. Each step answers one question, and the next step is always one click away.',
    // screens-02 carries all four steps, their words and recordings, so it is the chapter's only block (no repeated text).
    blocks: [{ title: '', text: '', ratios: AUTO, figure: (
      <ScreensV02 icon="flow" title="One incident, start to finish" small="Four steps, each a real screen recording." win="Agent Control Room" steps={STEPS} cta={{ href: PROTOTYPE, text: 'Open the prototype' }} />
    ) }],
  },
  {
    id: 'ac-trust',
    label: '06 Designing trust',
    title: 'Approve only what you checked',
    lead: 'Trust in AI output comes from evidence a person can check quickly, and from putting friction exactly where a mistake would be costly.',
    // decisions-07 carries all four notes and their words, so it is the chapter's only block.
    blocks: [{ title: '', text: '', ratios: AUTO, figure: (
      <DecisionsV07 title="Design notes" notes={TRUST.map((n) => ({ icon: n.icon, title: n.title, screen: 'Review queue', text: n.text, sourceLabel: 'In the prototype', source: n.alt,
        figure: !n.file ? <Keys keys={KEYS} /> : (
          <div className="a-frame">
            {n.file.endsWith('.mp4') ? <video src={`${BASE}/${n.file}`} muted loop playsInline autoPlay aria-label={n.alt} /> : <img src={`${BASE}/${n.file}`} alt={n.alt} loading="lazy" />}
          </div>
        ) }))} />
    ) }],
  },
  {
    id: 'ac-system',
    label: '07 Design system',
    title: 'A quiet system for a dense tool',
    lead: 'People work in this tool all day, so the interface stays calm: one frosted sage panel on warm light, orange for the one main action on a screen, and colour saved for status and data.',
    blocks: [
      { title: 'Foundations', icon: 'palette', text: '22 colour tokens, 14 text styles in Manrope, a spacing scale from 2 to 32 and five corner radii (8 to 22, and pills). Token names match the Figma variables, and the prototype uses the same names in CSS, so design and code stay in step. Click a colour to copy it, or type your own words into the type scale.', ratios: AUTO, figure: (
        <SystemV15 title="Same names in Figma and CSS" text="Token names match the Figma variables, so design and code stay in step."
          kpis={[
            { icon: 'palette', label: 'Colour tokens', value: String(colors.length), unit: 'tokens', viz: Viz.swatches(data.tokens.colors.map((g) => g.items[0].hex)), foot: `${data.tokens.colors.length} groups` },
            { icon: 'ruler', label: 'Spacing scale', value: String(data.tokens.space.length), unit: 'steps', viz: Viz.spacing(data.tokens.space), foot: '2 to 32 px' },
            { icon: 'shapes', label: 'Corner radii', value: String(data.tokens.radius.length), unit: 'radii', viz: Viz.radii(data.tokens.radius.map((r) => Math.min(r.px, 16))), foot: '8 to 22, and pills' },
            { icon: 'type', label: 'Typeface', value: 'Aa', unit: data.tokens.fonts.body, viz: Viz.sizes([...new Set(data.tokens.type.map((t) => t.size))].sort((a, b) => a - b)), foot: `${data.tokens.type.length} text styles` },
          ]}
          tokens={['surface/page', 'text/primary', 'accent/default', 'accent/hover', 'status/failed/fg', 'status/firing-row'].map((n) => ({ name: n, css: `var(${token(n).var})`, value: token(n).hex }))} />
      ) },
      { title: 'Components', icon: 'layers', text: 'Ten component sets cover the product: buttons by type, state and size, status pills, filter chips, tabs, nav items, search, checkboxes, review options and avatars. Each one uses auto layout, so padding is exact and widths follow the label. Everything below works: click, toggle and type.', ratios: AUTO, figure: (
        <SystemV11 title="Components in the product" text="Built live from the Alerts screen: click and type." pill="10 sets" parts={[
          { label: 'Nav items with counts', screen: 'Alerts', node: <AcrNav /> },
          { label: 'Search with shortcut', screen: 'Alerts', node: <AcrSearch /> },
          { label: 'Filter chips', screen: 'Alerts', node: <AcrFilters /> },
          { label: 'Severity and status pills', screen: 'Alerts', node: <AcrPills /> },
          { label: 'Range control', screen: 'Alerts', node: <AcrRange /> },
          { label: 'Incident history item', screen: 'Alerts', node: <AcrIncident /> },
        ]} />
      ) },
      { title: 'On a phone', icon: 'mobile', text: ON_PHONE, ratios: AUTO, figure: (
        <ScreensV03 icon="mobile" title="On a phone" small="Two screens, the same tokens." shots={[
          { image: img('mobile-review', 'Review queue on a phone'), label: 'Review queue', icon: 'checklist', title: 'Review queue on a phone', text: ON_PHONE },
          { image: img('mobile-trace', 'Run trace on a phone'), label: 'Run trace', icon: 'flow', title: 'Run trace on a phone', text: ON_PHONE },
        ]} />
      ) },
    ],
  },
]

export function CaseStudy18() {
  return (
    <ConceptStudy
      title="Agent Control Room"
      summary="AI agents rarely crash; they return confident, wrong answers, and teams hear about it from a customer. Agent Control Room takes a non-engineer from the alert, to the step that failed, to a review where they check the answer and approve the fix."
      meta={['Freelance client project, NDA', '2025–2026, AI operations']}
      prototype={PROTOTYPE}
      theme={{ '--cs-next': '#C2540C', '--cs-next-hover': '#A9480A' } as CSSProperties}
      hero={shot('review-flag', 'The review queue: an agent answer split into claims, with a flagged refund total open to show the correct sum')}
      role="Solo product designer on a freelance client project under NDA, with the visuals rebuilt for this portfolio: research, flows, UI, the design system in Figma, and the coded prototype."
      v10={{ p: 'acr', heroLabel: 'Agent Control Room · Review queue', tools: [{ logo: 'figma', label: 'Figma' }, { label: 'Mobbin' }, { logo: 'claude', label: 'Claude Code' }],
        icons: { glance: 'chart', targets: 'target', demo: 'play', compromises: 'alert', next: 'test' } }}
      glance={{ summary: 'The scope of the project, from the first alert to the last approval.', bento: (
        <ResultsV14 pill="One path" lead="From the alert, to the step that failed, to a review where you approve the fix." flow={[{ icon: 'alert', label: 'Alert' }, { icon: 'search', label: 'Trace' }, { icon: 'checklist', label: 'Review' }]} tiles={[
          { icon: 'window', label: 'Screens in one flow: alerts, trace, review', value: '3' },
          { icon: 'flow', label: 'Steps in the run the story follows', value: '11', ac: true },
          { icon: 'layers', label: 'Component sets in the design system', value: '10' },
          { icon: 'palette', label: 'Figma variables, mirrored in code', value: '38' },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'A person who is not an engineer can go from an alert to a checked, corrected answer in one path, without reading logs or code.',
        targets: (
          <ResultsV04 icon="target" label="Target: planted errors caught in review" pill="Pilot target" value="90" unit="%" caught={9} planted={10}
            foot="A moderated test with five operations leads, then a pilot with one team." othersLabel="Other targets" others={[
              { icon: 'timer', label: 'From alert to resolved', value: '5 min' },
              { icon: 'checklist', label: 'Reviews one person clears a day', value: '50+' },
              { icon: 'redo', label: 'Repeat failures after feedback', value: '−30%' },
            ]} />
        ),
        demo: 'The prototype runs the whole story: open the firing alert, read the failed step, fix the refund total and approve. An orange ring shows the next step.',
        compromises: 'Users, agents and data are renamed under NDA, so the data here is realistic but invented, and the story follows one persona. The runs list, agent settings and alert rules are left out of this case study to go deep on the path that builds trust. The prototype is hand-coded, not connected to real agents.',
        next: 'A moderated test with five operations leads: time to find the failed step, whether they catch a planted wrong total, and whether hold-to-reject feels safe or slow. Then a pilot with one team, measuring the targets above and how often the agent repeats a corrected mistake.',
        figures: {
          demo: (
            <TimelineV14 title="The whole story, in the prototype" small="An orange ring shows the next step." stops={[
              { title: 'Open the firing alert', icon: 'alert', image: img('alerts', ALERTS_ALT), screen: 'Alerts', win: 'Agent Control Room · Alerts' },
              { title: 'Read the failed step', icon: 'search', image: img('trace', 'Run trace: the run as a timeline and a list of steps, with the failed step'), screen: 'Run trace', win: 'Agent Control Room · Run trace' },
              { title: 'Fix the refund total', icon: 'checklist', image: img('review-flag', TRUST[1].alt), screen: 'Review queue', win: 'Agent Control Room · Review queue' },
              { title: 'Approve', icon: 'check', image: img('alerts-resolved', 'Alerts page with the refunds alert Resolved'), screen: 'Alerts', win: 'Agent Control Room · Alerts' },
            ]} />
          ),
          next: (
            <LimitsV12
              limits={{ icon: 'alert', pill: '4 limits', label: 'Under NDA', title: 'Challenges and compromises', foot: 'Left out to go deep on the path that builds trust.', rows: [
                { icon: 'users', text: 'Users and agents', status: 'Renamed (NDA)', tone: 'muted' },
                { icon: 'user', text: 'One well-researched persona', status: 'Narrow', tone: 'ac' },
                { icon: 'list', text: 'Runs list, agent settings, alert rules', status: 'Left out', tone: 'warn' },
                { icon: 'link', text: 'Connection to real agents', status: 'Hand-coded', tone: 'warn' },
              ] }}
              tests={[
                { icon: 'eye', pill: 'First', label: 'Test 1 · moderated', value: '5', unit: 'operations leads', people: 5, lift: true, footLabel: 'Then', foot: <span className="a-small">A pilot with one team</span>,
                  checks: [{ icon: 'clock', text: 'Time to find the failed step' }, { icon: 'search', text: 'Whether they catch a planted wrong total' }, { icon: 'hand', text: 'Whether hold-to-reject feels safe or slow' }] },
                { icon: 'team', pill: 'Second', label: 'Test 2 · pilot', value: '1', unit: 'team', footLabel: 'Measures', foot: <span className="a-small">2 things</span>,
                  checks: [{ icon: 'target', text: 'The targets above' }, { icon: 'redo', text: 'How often the agent repeats a corrected mistake' }] },
              ]} />
          ),
        },
      }}
    />
  )
}
