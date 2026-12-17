/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/.
 * Picked to differ from the case studies before it wherever a kept variant fits the content.
 *   Overview     · At a glance                          -> problem-13     ProblemV13 (four number cards, as Veer)
 *   Who and why  · Research process                     -> compared-08    ComparedV08 (switch between the research flow and the build flow, as ACR)
 *                · Target customers and their pain points -> problem-04   ProblemV04 (the one-pager beside the two customer types, as ACR)
 *   Foundation   · Design process                       -> compared-10    ComparedV10 (three directions as a check table, as Clinic Copilot)
 *                · Building blocks, Motion, Backend     -> screens-02     ScreensV02 (three steps, each its recording; one figure-only block, as ACR)
 *   Visual       · Visual exploration + Component decisions -> decisions-04 DecisionsV04 wide (two notes, each swaps its picture; one figure-only block)
 *   Outcome      · Results                              -> results-07     ResultsV07 (four targets beside the agents panel, as Lilt)
 *                · Flexible layout                      -> timeline-04    TimelineV04 (three layouts, one at a time, as Clinic Copilot)
 *                · Light and dark                       -> profile-09     ProfileV09 (both themes whole, side by side, as Clinic Copilot)
 *                · Core principle                       -> ExportFlow, live, in the variants' white card (SystemLive)
 *                · What changed                         -> block head only
 *   Shell (v10 prop): opening-10 (QuikDemo, live, as the hero), headings-05, chapter nav, prev/next cards. No prototype, no role:
 *   the old page had neither. Without `outcome` the last chapter is an ordinary section, so the old Outcome blocks keep their own titles.
 */
import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { QuikDemo } from './QuikDemo.tsx'
import { ExportFlow, OnePagerFocus } from './QuikFigures.tsx'
import { ProblemV04, ProblemV13 } from '../components/variants/Problem.tsx'
import { ComparedV08, ComparedV10 } from '../components/variants/Compared.tsx'
import { ScreensV02 } from '../components/variants/Screens.tsx'
import { DecisionsV04 } from '../components/variants/Decisions.tsx'
import { ResultsV07 } from '../components/variants/Results.tsx'
import { TimelineV04 } from '../components/variants/Timeline.tsx'
import { ProfileV09 } from '../components/variants/Profile.tsx'
import { SystemLive } from '../components/variants/System.tsx'

/** Quik assistant: a labelled concept. Quik's product and the targets are assumed. Every word, number and picture is the old page's. */
const BASE = '/case-study-5'
const P = 'quik'
const AUTO = ['auto']
const img = (name: string, alt: string) => ({ src: `${BASE}/${name}.webp`, alt })

const chapters = [
  { name: 'Overview', detail: 'What was built, and for whom', id: 'q-overview' },
  { name: 'Who and why', detail: 'The gap, and who it affected', id: 'q-who' },
  { name: 'Foundation', detail: 'The core experience', id: 'q-foundation' },
  { name: 'Visual', detail: 'Direction and components', id: 'q-visual' },
  { name: 'Outcome', detail: 'What changed', id: 'q-outcome' },
]

const RESEARCH_ALT = 'Research flow: a research knowledge base, trustworthy external sources and internal persona reports feed a research agent, a persona file and a user journey agent, which draft a one-pager that PM and UX review into the final one-pager'
const BUILD_ALT = 'Build flow: the one-pager goes through a plan skill into design, product and tasks files alongside the AWS codebase; design-system MCP, prototype, critique and deploy agents produce a prototype, which a deploy agent ships to Gamma, with UX and engineering review at each stage'

const STEPS = [
  { icon: 'grid', title: 'Identify building blocks and define interface layout', text: 'The experience needs four parts: a place to ask, a place to type commands, a plan to check, and a result to review. These became three panels. The terminal sits on the left, the conversation in the centre, and the plan and results on the right.',
    video: { src: `${BASE}/building-blocks.mp4`, label: 'The four building blocks, chat window, terminal, agent list and output panel, moving into a layout with an action bar on the left' } },
  { icon: 'sliders', title: 'Motion and interaction', text: 'Panels open and close as the work changes. Beginners start with the conversation alone, and the plan slides in once there is something to check. Experts can widen the terminal and keep the rest out of the way. Each move stays short, so it shows what changed without slowing anyone down.',
    video: { src: `${BASE}/motion.mp4`, label: 'The workspace panels opening, closing and resizing as the work changes' } },
  { icon: 'doc', title: 'Backend structure and syntax', text: 'Each assistant action needs a clear structure behind it: what it will do, what it needs, what it costs, and whether it can be undone. The same structure drives the plan on screen and the matching terminal command, so the two views always agree.',
    video: { src: `${BASE}/action-schema.mp4`, label: 'The project’s file structure, with the S3 bucket resource type file opening to show its JSON definition' } },
]

const sections: Section[] = [
  {
    id: 'q-who',
    label: '02 Who and why',
    title: 'Who and why',
    lead: 'Quik asks people to learn its menus before they can get anything done. Beginners stall at that step, and experts leave for their own tools.',
    blocks: [
      { title: 'Research process', icon: 'search', text: 'Fully embracing AI tools, I built a research knowledge base and used a research agent to pull from it alongside trustworthy external sources and internal persona reports. It synthesized the research in about an hour, work that usually takes days, and drafted a product requirement document in a few hours instead of the week it typically takes the team. I reviewed and refined both with the product team.', ratios: AUTO, figure: (
        <ComparedV08 p={P} icon="search" title="Two agent flows" small="Each stage reviewed by people" win="Quik · Agent flows"
          states={[
            // compared-08 opens on the second state, so the research flow (this block's subject) goes second
            { label: 'Build flow', icon: 'layers', view: <img src={`${BASE}/build-flow.webp`} width={2000} height={1026} alt={BUILD_ALT} loading="lazy" /> },
            { label: 'Research flow', icon: 'search', view: <img src={`${BASE}/research-flow.webp`} width={2000} height={932} alt={RESEARCH_ALT} loading="lazy" /> },
          ]}
          notes={[
            { icon: 'clock', label: 'Research synthesis', text: 'About an hour, work that usually takes days.' },
            { icon: 'doc', label: 'Product requirement document', text: 'A few hours, instead of a week.' },
          ]}
          refsLabel="Reviewed by" refs={['PM', 'UX', 'Engineering']} />
      ) },
      { title: 'Target customers and their pain points', icon: 'users', text: 'Two customer types shaped every decision. New and casual users want to state a purpose and explore AWS services through conversation. Power users live in the terminal and want conversational help layered on top, not a replacement. On the other hand, the console was organized around services rather than intent, so customers had to know which service to use before they could start. Common workflows were manual and fragmented, with no agentic path to complete them end to end.', ratios: AUTO, figure: (
        <ProblemV04 p={P} icon="alert" label="The pain point" title="Organized around services, not intent" body="No agentic path to complete a workflow end to end."
          panels={[{ icon: 'chat', label: 'New and casual users', value: 'Explore through conversation', neutral: true }, { icon: 'window', label: 'Power users', value: 'Help on top of the terminal' }]}
          image={<OnePagerFocus />} />
      ) },
    ],
  },
  {
    id: 'q-foundation',
    label: '03 Foundation',
    title: 'Define the foundational experience',
    lead: 'One workspace had to suit both groups without becoming two products. People describe a goal, see the plan, and stay in control of each step.',
    blocks: [
      { title: 'Design process', icon: 'route', text: 'I compared three directions: a chat added to the current dashboard, a separate assistant app, and a new workspace built around tasks. The first left the menu problem in place, and the second split people from their projects. The workspace solved both, so I took it forward.', ratios: AUTO, figure: (
        <ComparedV10 p={P}
          options={[{ name: 'Chat in the dashboard', icon: 'chat' }, { name: 'Separate assistant app', icon: 'window' }, { name: 'Task workspace', icon: 'layout', chosen: true }]}
          rows={[
            { icon: 'list', text: 'Solves the menu problem', marks: ['risk', '', 'yes'] },
            { icon: 'users', text: 'Keeps people with their projects', marks: ['', 'risk', 'yes'] },
          ]}
          aside={{ text: 'A new workspace built around tasks.', pct: 1, value: '2', small: ' of 2', label: 'Problems solved' }} />
      ) },
      // screens-02 carries the three steps, their words and recordings, so it is a figure-only block (no repeated text).
      { title: '', text: '', ratios: AUTO, figure: (
        <ScreensV02 p={P} icon="layout" title="From parts to a workspace" small="Three steps, each a screen recording." win="Quik assistant" steps={STEPS} />
      ) },
    ],
  },
  {
    id: 'q-visual',
    label: '04 Visual',
    title: 'Detailed design and visual exploration',
    lead: 'A quiet interface suits a tool people work in all day. The visual direction gives the content the most weight, and keeps colour for status and decisions.',
    // decisions-04 carries both notes and their words, so it is the chapter's only block.
    blocks: [{ title: '', text: '', ratios: AUTO, figure: (
      <DecisionsV04 p={P} notes={[
        { icon: 'palette', title: 'Visual exploration', text: 'I tested a dense, technical look against a softer, more open one. The final direction sits between them: compact text for experts, with enough space that a beginner can find the next step.',
          from: 'Component options in light and dark themes', win: 'Quik · Visual exploration', image: img('visual-exploration', 'Component options compared side by side in light and dark themes: button shapes, status tags, suggestion chips, chat inputs, tables and form labels') },
        { icon: 'layers', title: 'Component decisions', text: 'I removed borders that only separated things space could separate, along with decorative icons and repeated labels. Plans became simple numbered steps. Colour now appears only where someone needs to act or something needs attention.',
          from: 'Before and after for four components', win: 'Quik · Component decisions', image: img('before-after', 'Before and after for four components: message card, chat input, suggestions and buttons') },
      ]} />
    ) }],
  },
  {
    id: 'q-outcome',
    label: '05 Outcome',
    title: 'Outcome',
    lead: 'Beginners reach their first launch without learning the menus, and experts keep their terminal and gain a faster way to plan.',
    blocks: [
      { title: 'Results', icon: 'target', text: 'This is a concept, so these are the targets a pilot would test, not measured results.', ratios: AUTO, figure: (
        <ResultsV07 p={P} image={img('agents-panel', 'Agents panel listing Cost Optimizer, Security Auditor, Resource Explorer and Resource Migration')} items={[
          { icon: 'timer', label: 'Target: time to a new user’s first launch', value: '10', unit: 'min' },
          { icon: 'flow', label: 'Target: fewer steps in common tasks', value: '30', unit: '%' },
          { icon: 'chat', label: 'Target: new users who start a task in chat', value: '50', unit: '%' },
          { icon: 'star', label: 'Target: satisfaction with the assistant', value: '4.5', unit: '/5' },
        ]} />
      ) },
      { title: 'Flexible layout', icon: 'layout', text: 'The panels follow the work from left to right: command, conversation, then review. Each one can resize or close, so people arrange the workspace to suit the task.', ratios: AUTO, figure: (
        <TimelineV04 p={P} win="Quik assistant" when={(t) => `Layout ${t} of 3`} moments={[
          { t: '1', icon: 'chat', title: 'Only the assistant chat', image: img('layout-chat', 'The workspace with only the assistant chat open') },
          { t: '2', icon: 'layout', title: 'Rail, console, chat and review', image: img('layout-full', 'The Quik workspace with an icon rail, the console and agents panel, the assistant chat, and the review panel') },
          { t: '3', icon: 'grid', title: 'Console, agents, chat and review', image: img('layout-all', 'The workspace with the console, agents, chat and review panels all open') },
        ]} />
      ) },
      { title: 'Light and dark', icon: 'moon', text: 'Both themes share the same structure and status colours. Many developers work in dark mode all day, so it gets the same care as light mode.', ratios: AUTO, figure: (
        <ProfileV09 p={P} people={[
          { icon: 'sun', title: 'Light mode', label: 'The assistant chat', text: '', image: img('light-chat', 'The assistant chat in light mode') },
          { icon: 'moon', title: 'Dark mode', label: 'The same chat, same structure', text: '', image: img('dark-chat', 'The assistant chat in dark mode') },
        ]} />
      ) },
      { title: 'Core principle', icon: 'idea', text: 'Start from the goal, not the feature. Someone says what they want to launch or fix, the assistant proposes the steps, and nothing runs until they approve it.', ratios: AUTO, figure: (
        <SystemLive p={P}>
          <ExportFlow />
        </SystemLive>
      ) },
      { title: 'What changed', icon: 'check', text: 'People work from what they want to achieve, instead of hunting for the right feature. The next step would be a small pilot with both groups, to test these targets and the three-panel layout.', ratios: [] },
    ],
  },
]

export function CaseStudy5() {
  return (
    <ConceptStudy
      title="Quik assistant"
      summary="A concept for an AI assistant inside Quik, a platform for launching and running web apps. Beginners get stuck learning its menus, and experienced developers would rather stay in their terminal. This project explores one workspace that serves both."
      meta={['Product design concept', '2026, AI assistant']}
      theme={{ '--cs-next': '#4F57D6', '--cs-next-hover': '#3F46B5' } as CSSProperties}
      hero={<QuikDemo />}
      v10={{ p: P, heroLabel: 'Quik assistant · Workspace', tools: [], icons: { glance: 'chart' } }}
      glance={{ summary: 'The concept in four numbers.', bento: (
        <ProblemV13 p={P} cards={[
          { icon: 'users', label: 'Customer types', value: '2', on: 2, foot: 'New and casual users, and power users' },
          { icon: 'route', label: 'Directions compared', value: '3', on: 3, foot: 'The task workspace went forward' },
          { icon: 'grid', label: 'Building blocks', value: '4', on: 4, foot: 'Ask, command, plan and result' },
          { icon: 'layout', label: 'Panels', value: '3', on: 3, foot: 'Terminal, conversation, plan and results' },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
    />
  )
}
