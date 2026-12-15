import type { CSSProperties } from 'react'
import { InViewVideo } from '../components/InViewVideo.tsx'
import { Metric } from './caseStudyBlocks.tsx'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { MoodBoard } from '../components/case-kit/MoodBoard.tsx'
import { Directions, type Direction } from '../components/case-kit/Directions.tsx'
import { Frame, SketchToScreen } from '../components/case-kit/SketchToScreen.tsx'
import { IconScene, PaddingScene, PolishScene, ReviewTimeline, type Round } from '../components/case-kit/ReviewTimeline.tsx'
import { Components, Foundations } from '../components/case-kit/LiveSystem.tsx'
import data from './case-data/agent-control-room.json'

/**
 * Agent Control Room: a labelled concept. Story order mixes three sources: Quik's chapters and left nav,
 * Elly Hsieh's process story (challenge, discovery, ideation, review, compromises, next steps) and
 * Dousan Miao's impact story (stats, constraints, how it works, demo, impact).
 */
const PROTOTYPE = 'https://agentcontrolroom.vercel.app'
const SCREEN = '2000 / 1250'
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

const runs = data.screens[0]
const ROUNDS: Round[] = [
  { title: 'Wireframes', phase: 'Ideate', start: 4, end: 6, showed: 'Grey-box wireframes for the four screens, built from the inspiration board.', feedback: "I don't know what I should do on this screen.", changed: 'Numbered every box and wrote which part of which reference fills it, so each screen came with clear directions.', after: <Frame s={runs} base={BASE} stage={0} /> },
  { title: 'Collages', phase: 'Ideate', start: 6, end: 7, showed: 'Numbered wireframes with a note for each box.', feedback: 'Cut the UI elements out of the references and put them next to the wireframe.', changed: 'Made a collage for each screen: the exact crop of each reference, placed inside its box.', after: <Frame s={runs} base={BASE} stage={1} /> },
  { title: 'First screen', phase: 'Design', start: 7, end: 9, showed: 'The Runs list collage, ready to design.', feedback: "Design one screen first, and don't redo everything from scratch each time.", changed: 'Designed Runs list from a shared kit of parts (sidebar, buttons, pills, table rows), so the next three screens reused them.', after: <img src={`${BASE}/design-runs.webp`} alt="The first designed screen: Runs list" loading="lazy" /> },
  { title: 'Button padding', phase: 'Review', start: 9, end: 10, showed: 'Runs list, the first designed screen.', feedback: 'The padding looks inconsistent across the buttons.', changed: 'Every control now uses auto layout: 16 px on both sides and a fixed height, so the width follows the label.', before: <PaddingScene fixed={false} />, after: <PaddingScene fixed /> },
  { title: 'Icon alignment', phase: 'Review', start: 10, end: 11, showed: 'Sidebar and buttons with icons.', feedback: "The icon isn't perfectly aligned with the text.", changed: 'Icon size is now tied to the text size (16 px next to 13 to 14 px text) and centred on the line.', before: <IconScene fixed={false} />, after: <IconScene fixed /> },
  { title: 'Polish review', phase: 'Review', start: 11, end: 13, showed: 'All four screens, checked one by one.', feedback: 'A design critique flagged grey text at 2.9:1, a coloured stripe doing the job of a label, gutters of 16 and 20 px, and two title sizes.', changed: 'Grey text went from 2.9:1 to AA contrast, the coloured stripe on the selected step was removed (the tint already marks it), and gutters became one 16 px.', before: <PolishScene fixed={false} tokens={data.tokens} />, after: <PolishScene fixed tokens={data.tokens} /> },
  { title: 'Final screens', phase: 'Build', start: 13, end: 17, showed: 'Alerts, Run trace, Review queue and Runs list.', changed: 'Built the four screens as a working prototype, with the same tokens and names as the Figma file.', after: <img src={`${BASE}/figma-screens.webp`} alt="The four final screens" loading="lazy" /> },
]

const chapters = [
  { name: 'Overview', detail: 'What was built, and for whom', id: 'ac-overview' },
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

// A recording of the live prototype: muted, looping, and only playing while on screen.
const clip = (name: string, label: string) => (
  <InViewVideo className="cs-media ac-shot" src={`/case-study-18/${name}.mp4`} width={1600} height={1000} aria-label={label} />
)
const CLIP = '1600 / 1000'

// A block with a ratio but no figure shows an empty slot: drop the Figma export in and pass it as the figure.

const sections: Section[] = [
  {
    id: 'ac-challenge',
    label: '02 The challenge',
    title: 'Agents rarely crash. They return confident, wrong answers.',
    lead: 'Teams now run AI agents for support, invoices and research. When one goes wrong, the logs show what it ran but not whether its answer was right, so the team often hears about it from a customer.',
    blocks: [
      { title: 'Who it is for', text: 'An operations lead at a 50-person company who runs six agents next to their real job. They need to know when an agent goes wrong, understand why, and fix it before a customer is affected. They are not an engineer, and they will not read raw JSON.', ratios: [] },
      { title: 'The problem', text: 'Monitoring tools treat agents like servers: up, down, slow. But an agent that is up can still send a customer the wrong refund. The real question is "can I trust this answer?", and no screen answered it. People checked answers in spreadsheets, or not at all.', ratios: [SCREEN], figure: shot('alerts', 'Alerts page: two alerts firing, a 30-day chart of failed runs with three red spikes, and the alerts table') },
      { title: 'Constraints', text: 'People check in between other work, so every screen has to make sense in a few seconds. A single run can have more than ten steps. A review must be possible without reading code. Approving must never be one careless click, yet a reviewer clearing fifty runs a day cannot be slowed down by dialogs.', ratios: [] },
    ],
  },
  {
    id: 'ac-discovery',
    label: '03 Discovery',
    title: 'What others got right, and the gap they left',
    lead: 'I studied the tools this audience already uses for agents, evaluation and incidents, then mapped which patterns to keep for each screen.',
    blocks: [
      { title: 'Inspiration board', text: 'I collected references for every screen on a Mobbin board, grouped by screen and by element: alert tables, run timelines, step details, review queues, scoring and bulk actions. Each group ended with a note on what to build. Pick a screen, hover a card to read what I took, and open it to see where it went.', ratios: ['auto'], figure: <MoodBoard refs={data.refs} base={BASE} /> },
      { title: 'Competitive patterns', text: 'Browserbase showed a run as a timeline. LangChain made each step inspectable. Braintrust scored answers against a rubric. incident.io kept alerts calm and scannable. Relevance AI handled bulk actions. Each solved one part well, but none joined them into one path from alert to fix.', ratios: ['2400 / 1318'], figure: shot('patterns', 'Six references with what each taught: Browserbase run timeline, LangChain inspectable steps, Braintrust scoring, incident.io alert table, Relevance AI bulk actions, OpenAI Platform health view', 2400, 1318) },
      { title: 'The insight', text: 'Every tool shows what the agent did. None helps a person decide whether its answer is right. So the review, not the log, became the centre of the product, and alerts and traces became the way in.', ratios: [] },
    ],
  },
  {
    id: 'ac-ideation',
    label: '04 Ideation',
    title: 'From wireframes to a direction',
    lead: 'I sketched each screen as a wireframe and a collage of references, compared three directions, then reviewed and tightened the chosen one over several rounds.',
    blocks: [
      { title: 'Wireframes and collages', text: 'Each screen started as a wireframe built from the board, next to a collage of the references it borrowed from, so every layout decision traced back to a pattern people already know. Step through the decisions to see why each part is there and where it came from, or press Build it to watch the screen come together.', ratios: ['auto'], figure: <SketchToScreen screens={data.screens} refs={data.refs} base={BASE} /> },
      { title: 'Three directions', text: 'A log viewer with alerts on top was familiar but left the "is it right?" question open. A chat assistant that explains failures was friendly but hid the evidence. A review queue at the centre, fed by alerts and traces, put the human decision first. I took the third one forward.', ratios: ['auto'], figure: <Directions items={DIRECTIONS} /> },
      { title: 'Review and iterate', text: 'Each round started with something I showed, the feedback it got, and what I changed. The plan shows where each round sits in a four-week build. Click a numbered bar to see that round, and flip between Before and After where the change is a detail.', ratios: ['auto'], figure: <ReviewTimeline rounds={ROUNDS} tokens={data.tokens} title="Project plan · 4 weeks" note="How I'd schedule this as a real build. The concept itself came together faster." before={[{ title: 'Research', phase: 'Discover', start: 0, end: 2 }, { title: 'Inspiration board', phase: 'Discover', start: 2, end: 4 }]} after={[{ title: 'Case study', phase: 'Build', start: 17, end: 19 }]} /> },

    ],
  },
  {
    id: 'ac-flows',
    label: '05 How it works',
    title: 'From alert to fix in four steps',
    lead: 'One path joins the three screens. Each step answers one question, and the next step is always one click away.',
    blocks: [
      { title: '1. Spot it', text: 'The alert names the problem in plain words: "Refunds API rate limited", the agent and how long it has been firing. Firing rows are tinted and pulse gently. Clicking a row opens the run that caused it.', ratios: [CLIP], figure: clip('alert-open', 'Switching the chart range, hovering the firing refunds alert, and clicking it to open its run') },
      { title: '2. Understand it', text: 'The trace shows the run as a timeline and a list of eleven steps. The failed step is red. Its detail shows the error, the request, and the agent’s own reasoning in plain language: it hit a rate limit, waited, and retried with smaller pages.', ratios: [CLIP], figure: clip('replay', 'Replaying the run: a playhead sweeps the timeline as each step lights up, then steps and tabs are opened and the response is copied') },
      { title: '3. Check and fix it', text: 'The agent recovered, but it was unsure of its answer and sent it for review. The answer is split into claims to check. One is flagged: the refund total. Opening it shows the sum, with one refund that should not be in it.', ratios: [CLIP], figure: clip('fix-total', 'Hovering claims highlights their sentences; Approve is blocked while the total is flagged; the total opens, and $1,860 replaces $2,140') },
      { title: '4. Close the loop', text: 'The reviewer approves the corrected answer. The replies go out, the item leaves the queue, and the alert that started it all turns to Resolved, with the fix recorded in the incident history.', ratios: [CLIP], figure: clip('approve', 'Approving the corrected answer: the tick draws in, the item leaves the queue, and View alert shows the refunds alert turning to Resolved') },
    ],
  },
  {
    id: 'ac-trust',
    label: '06 Designing trust',
    title: 'Approve only what you checked',
    lead: 'Trust in AI output comes from evidence a person can check quickly, and from putting friction exactly where a mistake would be costly.',
    blocks: [
      { title: 'Claims, not paragraphs', text: 'A paragraph is hard to verify. A list of claims is easy. Each claim links to the sentence it came from, so hovering a claim highlights its source in the answer, and sources are always one click away.', ratios: [SCREEN], figure: shot('review-fixed', 'The corrected answer: all three claims checked, the total now $1,860 in green, Partly correct selected and a comment explaining the fix') },
      { title: 'Show the math', text: 'When the agent adds things up, the reviewer sees the sum. One click replaces the wrong total, and the reason is written into the comment automatically, so the agent learns from the correction.', ratios: [SCREEN], figure: shot('review-flag', 'The flagged total opened: four refunds listed, #8809 struck out as under $500, and the correct total of $1,860 with a Use $1,860 button') },
      { title: 'Friction in the right place', text: 'Approve stays disabled while any claim is flagged: it shakes and points to the problem instead. Reject needs a short press and hold instead of a confirm dialog. Approving a clean answer is instant, and every decision can be undone from the toast.', ratios: [CLIP], figure: clip('hold-reject', 'Ticking two items raises the bulk bar; a short tap on Hold to reject does nothing, a full hold sends the run back with an Undo toast') },
      { title: 'Keyboard first', text: 'Reviewers clear many runs a day. A approves, E edits, J and K move through the queue, 1 to 3 set the verdict and holding X rejects, so the hands never leave the keyboard.', ratios: [] },
    ],
  },
  {
    id: 'ac-system',
    label: '07 Design system',
    title: 'A quiet system for a dense tool',
    lead: 'People work in this tool all day, so the interface stays calm: a warm neutral base, one violet accent for actions, and colour saved for status.',
    blocks: [
      { title: 'Foundations', text: '22 colour tokens, 14 text styles in Inter, a spacing scale from 2 to 32 and five corner radii. Every token is a Figma variable, and the prototype uses the same names in CSS, so design and code stay in step. Click a colour to copy it, or type your own words into the type scale.', ratios: ['auto'], figure: <Foundations tokens={data.tokens} /> },
      { title: 'Components', text: 'Ten component sets cover the product: buttons by type, state and size, status pills, filter chips, tabs, nav items, search, checkboxes, review options and avatars. Each one uses auto layout, so padding is exact and widths follow the label. Everything below works: click, toggle and type.', ratios: ['auto'], figure: <Components tokens={data.tokens} /> },
      { title: 'On a phone', text: 'The sidebar becomes a top bar, panels stack, and the review actions stay pinned at the bottom of the screen within thumb reach.', ratios: ['1 / 1'], figure: <div className="ac-pair">{shot('mobile-review', 'Review queue on a phone', 780, 1688)}{shot('mobile-trace', 'Run trace on a phone', 780, 1688)}</div> },
    ],
  },
]

export function CaseStudy18() {
  return (
    <ConceptStudy
      title="Agent Control Room"
      summary="A dashboard for teams that run AI agents. When an agent goes wrong, it takes you from the alert, to the step that failed, to a review where you check the agent’s answer and approve the fix."
      meta={['Product design concept', '2026, AI operations']}
      prototype={PROTOTYPE}
      hero={shot('review-flag', 'The review queue: an agent answer split into claims, with a flagged refund total open to show the correct sum')}
      role="Solo product designer on a self-initiated concept: research, flows, UI, the design system in Figma, and the coded prototype. Tools: Figma, Mobbin and Claude Code."
      glance={{ summary: 'The scope of the concept, from the first alert to the last approval.', bento: (
        <>
          <Metric value="3" label="Screens in one flow: alerts, trace, review" />
          <i />
          <Metric value="11" label="Steps in the run the story follows" />
          <div className="q-bento-image">
            <img src="/case-study-18/mobile-review.webp" width={780} height={1688} alt="Review queue on a phone" />
          </div>
          <i />
          <Metric value="10" label="Component sets in the design system" />
          <Metric value="38" label="Figma variables, mirrored in code" />
          <i />
        </>
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'A person who is not an engineer can go from an alert to a checked, corrected answer in one path, without reading logs or code.',
        targets: (
          <>
          <Metric value="5 min" label="Target: from alert to resolved" art={
      <div className="ac-art ac-art-path" aria-hidden="true"><b>Alert</b><i /><b>Resolved</b></div>
    } />
          <i />
          <Metric value="90%" label="Target: planted errors caught in review" art={
      <div className="ac-art ac-art-catch" aria-hidden="true">{Array.from({ length: 10 }, (_, i) => <i key={i} style={{ '--i': i } as CSSProperties} data-miss={i === 7 || undefined} />)}</div>
    } />
          <div className="q-bento-image">
            <img src="/case-study-18/mobile-trace.webp" width={780} height={1688} alt="Run trace on a phone" />
          </div>
          <i />
          <Metric value="50+" label="Target: reviews one person clears a day" art={
      <div className="ac-art ac-art-stack" aria-hidden="true">{[0, 1, 2].map((i) => <i key={i} style={{ '--i': i } as CSSProperties} />)}</div>
    } />
          <Metric value="−30%" label="Target: repeat failures after feedback" art={
      <div className="ac-art ac-art-bars" aria-hidden="true">{[100, 92, 84, 78, 73, 70].map((h, i) => <i key={i} style={{ '--h': `${h}%`, '--i': i } as CSSProperties} />)}</div>
    } />
          <i />
          </>
        ),
        demo: 'The prototype runs the whole story: open the firing alert, read the failed step, fix the refund total and approve. A purple ring shows the next step.',
        compromises: 'There were no real users or agents, so the data is realistic but invented, and I designed for one well-researched persona. I left out the runs list, agent settings and alert rules to go deep on the path that builds trust. The prototype is hand-coded, not connected to real agents.',
        next: 'A moderated test with five operations leads: time to find the failed step, whether they catch a planted wrong total, and whether hold-to-reject feels safe or slow. Then a pilot with one team, measuring the targets above and how often the agent repeats a corrected mistake.',
      }}
    />
  )
}
