/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/.
 * Every kept variant is already used somewhere; these were picked to sit apart from Veer (CS22) and Lilt (CS21), its neighbours.
 *   At a glance  · At a glance                        -> results-08     ResultsV08 (reused from CC)
 *   The problem  · A catalogue, or a next step         -> problem-05     ProblemV05 (reused from CC)
 *                · Priya and Rahul (one block)         -> profile-09     ProfileV09 (reused from CC)
 *                · What the design had to work with    -> text only
 *   Coming back  · Rahul's evening (one block)         -> screens-02     ScreensV02 (reused from ACR and Keel)
 *   Decisions    · The decisions                       -> decisions-07   DecisionsV07 (reused from ACR and Lilt; whole screens, rings from upskill-boxes.json)
 *   Every screen · Fourteen screens (one block)        -> timeline-14    TimelineV14 (reused from ACR, desktop windows)
 *   The look     · Foundations                         -> system-15      SystemV15 (reused from ACR)
 *   Outcome      · Targets                             -> results-05     ResultsV05 (reused from CC)
 *                · Demo                                -> timeline-11    TimelineV11 (reused from Keel and Lilt)
 *                · Challenges and compromises          -> limits-01      LimitsV01 (reused from Keel)
 *                · What I would test next              -> limits-06      LimitsV06 (reused from Keel and Lilt)
 *   Shell (v10 prop): opening-10, headings-05, prev/next cards, as CS18.
 */
import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { ResultsV05, ResultsV08, R05 } from '../components/variants/Results.tsx'
import { ProblemV05 } from '../components/variants/Problem.tsx'
import { ProfileV09 } from '../components/variants/Profile.tsx'
import { ScreensV02 } from '../components/variants/Screens.tsx'
import { DecisionsV07 } from '../components/variants/Decisions.tsx'
import { Marked } from '../components/variants/parts.tsx'
import { TimelineV11, TimelineV14 } from '../components/variants/Timeline.tsx'
import { SystemV15, Viz } from '../components/variants/System.tsx'
import { LimitsV01, LimitsV06 } from '../components/variants/Limits.tsx'
import boxes from './case-data/upskill-boxes.json'

/** Upskill (Learnora): freelance client project under NDA, told problem -> learners -> a return visit -> decisions -> screens.
 *  Every screen is a real capture of portfolio-outreach/p5-prototype (case_capture.mjs, which also measures the rings into
 *  upskill-boxes.json). Mentors, classes and numbers on screen are the prototype's demo data. No review-round quotes. */
const BASE = '/case-study-23'
const P = 'upskill'
const AUTO = ['auto']
const BOXES = boxes as Record<string, Record<string, { x: number; y: number; w: number; h: number }>>
// shortcut: not deployed yet; this is the planned address, deploy before the page is published.
const PROTOTYPE = 'https://upskill-learning-delta.vercel.app'
const img = (name: string, alt: string) => ({ src: `${BASE}/${name}.webp`, alt })
const CAT = '“Just a Hungry Cat” by Coco Jinjo on Sketchfab, CC BY 4.0'

const ALT: Record<string, string> = {
  'home-rahul': 'Rahul’s home: lesson 7 stopped at 17:04, the December challenge at 7 of 8, and the next two lessons',
  'home-rahul-picks': 'Rahul’s top picks: class posters with the mentor and company, “Because you are learning usability testing”',
  'home-priya': 'Priya’s home: “Find your first class”, with AI for designers trending with beginners and a free first lesson',
  'home-priya-challenge': 'Priya’s home further down: the December challenge with Join the challenge',
  rail: 'The skills rail slid out on the right edge: Research 73%, AI 21%, Systems 52%, with the cat tutor on top',
  'ai-answer': 'The AI bar answering on Rahul’s home: one lesson from December’s medal, with a Resume lesson button',
  lesson: 'Lesson 7 with the notes agent: four timestamped notes, and the cat tutor’s first hint under the video',
  'lesson-wide': 'Lesson 7 with the notes hidden: the video takes the full width and the AI bar returns',
  'quiz-right': 'The lesson check, question 1 answered right, with the reason and the cat holding its fish',
  'quiz-wrong': 'The lesson check, question 1 answered wrong: the right answer and why, and the cat reacting',
  'quiz-results': 'Lesson check results: 5 of 5 right, lesson 7 done, and the December challenge at 8 of 8',
  medal: 'The December medal reveal: a gold seal with ribbons, “Eight lessons in December, done with 15 days to spare”',
  progress: 'Progress: the medal case with September missed at 5 of 8, October and November earned, December at 7 of 8',
  class: 'The Product Design Foundations class page: Meera Iyer, 20 lessons, and lesson 7 marked as stopped at 17:04',
  library: 'The library: every class as a photo poster, filtered by skill',
  mentors: 'Mentors: a directory of people, each with their role, company, what they teach and a Follow button',
  mentor: 'Meera Iyer’s mentor profile: photo card with Follow, and her classes',
  live: 'Live rooms: Kavya live now with 46 watching, and upcoming sessions with Remind me',
  'live-room': 'Inside the live room: Kavya teaching and the room chat beside her',
  teach: 'Kavya’s mentor home: her live room, questions waiting from inside her lessons, and where her learners are in each class',
  inbox: 'Questions: one open with an answer drafted from the lesson, ready to send',
  'new-class': 'Start a new class: a title, an outline drafted from it, and a preview of how learners will see it',
}
const shot = (name: string) => img(name, ALT[name])

const DECISIONS = [
  { shot: 'home-rahul', ring: 'continue', icon: 'play', title: 'Open on the minute you stopped', need: 'Pick up where I left off',
    text: 'Rahul’s last lesson was yesterday at 9:40 pm. His home opens on lesson 7 at 17:04 of 28:22, with Resume lesson, 35% of the class done and the next two lessons beside it. Coming back takes one click, not a search.' },
  { shot: 'home-priya', ring: 'trending', icon: 'compass', title: 'A first step for someone new', need: 'Know where to begin',
    text: 'Priya has no history, so her home starts from her goal, moving into product design. It leads with what beginners are starting this week and a free 15-minute first lesson. Coursera’s trending banner was the reference.' },
  { shot: 'home-rahul', ring: 'challenge', icon: 'medal', title: 'A reason to return that counts lessons', need: 'A reason to come back',
    text: 'The December challenge asks for 8 lessons by 31 December, and any lesson from any class counts. One segment fills per lesson, so Rahul sees 7 of 8 with 16 days left. The idea is Duolingo’s monthly challenge.' },
  { shot: 'home-rahul-picks', ring: 'picks', icon: 'users', title: 'Picks that say why, and who teaches', need: 'Trust what to take next',
    text: 'Each class card shows the mentor, their company and the length, and the row says why it was picked: “Because you are learning usability testing”. LinkedIn’s Top picks, made for a platform where the mentor is the reason to join.' },
  { shot: 'lesson', ring: 'notes', icon: 'note', title: 'Notes written at the minute they matter', need: 'Keep what I learned',
    text: 'While Meera teaches, the notes agent writes a timestamped note for each key point and answers questions about the lesson. Hide it and the video takes the full width.' },
  { shot: 'lesson', ring: 'hint', icon: 'idea', title: 'Help without leaving the lesson', need: 'Get unstuck on my own',
    text: `Under the video, the tutor offers two hints, then Got it leads to the lesson check. The tutor is ${CAT}, drawn live in 3D: it leans toward the pointer and reacts to hints and answers.` },
  { shot: 'quiz-wrong', ring: 'quiz', icon: 'checklist', title: 'Done means understood, not watched', need: 'Know it stuck',
    text: 'Five questions end lesson 7. Pick, check, and the reason shows straight away, right or wrong. Three right finishes the lesson, and a finished lesson counts toward the challenge.' },
  { shot: 'progress', ring: 'case', icon: 'trophy', title: 'Progress you keep', need: 'See my progress add up',
    text: 'Each month with 8 lessons earns a medal in the medal case. Missed months stay in view too: Rahul’s September shows 5 of 8.' },
  { shot: 'ai-answer', ring: 'ai', icon: 'ai', title: 'The AI waits at the bottom', need: 'Help without a chat page up front',
    text: 'A small bar on every page, also on Ctrl K. It suggests questions for the page you are on, shows its steps while it works, and answers with a next action, like Resume lesson.' },
]

const SCREEN_OF: Record<string, string> = { 'home-rahul': 'Home, Rahul', 'home-rahul-picks': 'Home, Rahul', 'home-priya': 'Home, Priya', lesson: 'Lesson', 'quiz-wrong': 'Lesson check', progress: 'Progress', 'ai-answer': 'AI bar' }

const STOPS: { name: string; icon: string; shot: string; text: string }[] = [
  { name: 'Home, Rahul', icon: 'home', shot: 'home-rahul', text: 'A learner mid-class: the lesson he stopped, the monthly challenge and what is next.' },
  { name: 'Home, Priya', icon: 'compass', shot: 'home-priya', text: 'A first visit: what beginners are starting this week and a free first lesson.' },
  { name: 'Skills rail', icon: 'chart', shot: 'rail', text: 'A slim tab on the right edge slides out with a ring per skill.' },
  { name: 'Lesson', icon: 'play', shot: 'lesson', text: 'The video, the notes agent and the tutor’s hints.' },
  { name: 'Lesson check', icon: 'checklist', shot: 'quiz-right', text: 'Five questions, the reason after each answer.' },
  { name: 'Medal', icon: 'medal', shot: 'medal', text: 'The reveal when the eighth lesson of the month is done.' },
  { name: 'Progress', icon: 'trophy', shot: 'progress', text: 'The medal case, skills and every lesson check.' },
  { name: 'Class', icon: 'book', shot: 'class', text: 'What the class is, who teaches it, and its lessons with where you are.' },
  { name: 'Library', icon: 'grid', shot: 'library', text: 'Every class as a poster, filtered by skill or by mentor.' },
  { name: 'Mentors', icon: 'users', shot: 'mentors', text: 'People, not a second catalogue: role, company, what they teach.' },
  { name: 'Live rooms', icon: 'voice', shot: 'live-room', text: 'Who is live now, what is coming up, and the room with its chat.' },
  { name: 'Mentor home', icon: 'school', shot: 'teach', text: 'Kavya’s side: her room, questions waiting and how each class is going.' },
  { name: 'Questions', icon: 'chat', shot: 'inbox', text: 'Questions asked from inside her lessons, answered there.' },
  { name: 'New class', icon: 'plus', shot: 'new-class', text: 'Title, outline and how it is taught, saved as a draft.' },
]

const chapters = [
  { name: 'At a glance', detail: 'Upskill in four numbers', id: 'up-summary' },
  { name: 'The problem', detail: 'Two learners, two different homes', id: 'up-problem' },
  { name: 'Coming back', detail: 'One evening, from home to medal', id: 'up-return' },
  { name: 'Decisions', detail: 'Nine decisions, each tied to a need', id: 'up-decisions' },
  { name: 'Every screen', detail: 'Learner and mentor sides', id: 'up-screens' },
  { name: 'The look', detail: 'Colour, type and shape', id: 'up-look' },
  { name: 'Outcome', detail: 'Targets, limits and next tests', id: 'up-next' },
]

const sections: Section[] = [
  {
    id: 'up-problem',
    label: 'The problem',
    title: 'Starting is easy. Coming back is hard.',
    lead: 'Lessons get watched in pieces: Rahul stopped lesson 7 at 17:04 of 28:22. On a catalogue home, a learner who comes back has to find the class, the lesson and the minute again. Someone new has the opposite problem: a full catalogue and no first step.',
    blocks: [
      { title: 'A catalogue, or a next step', icon: 'search', text: 'A catalogue home shows everything to everyone. Upskill’s home orders itself by the learner, so each visit opens on one clear next step and a reason to return.', ratios: AUTO, figure: (
        <ProblemV05 p={P} sides={[
          { title: 'A catalogue home', small: 'The same page for everyone', stack: ['grid', 'grid'], rows: [
            { icon: 'search', text: 'Find the class, the lesson and the minute again' },
            { icon: 'list', text: 'A newcomer faces every class at once' },
            { icon: 'clock', text: 'Nothing says why to come back this week' },
          ] },
          { title: 'A home that orders itself', small: 'By who is learning', stack: ['user'], rows: [
            { icon: 'play', text: 'Mid-class: resume at the minute you stopped' },
            { icon: 'compass', text: 'New: start from your goal, with a free first lesson' },
            { icon: 'medal', text: 'Everyone: a monthly challenge that counts lessons' },
          ] },
        ]} />
      ) },
      // profile-09 carries both learners and their words, so it is their only block.
      { title: '', text: '', ratios: AUTO, figure: (
        <ProfileV09 p={P} people={[
          { icon: 'compass', title: 'Priya, on her first visit', label: 'New to design', image: shot('home-priya'),
            text: 'Priya wants to move into product design and has taken no lessons yet. She needs to know where to begin, and a first lesson small enough to start tonight.' },
          { icon: 'play', title: 'Rahul, mid-class', label: 'Product designer', image: shot('home-rahul'),
            text: 'Rahul is on lesson 7 of 20 of Product Design Foundations and stopped at 17:04. He needs to pick up exactly there, and to see that his lessons add up to something.' },
        ]} />
      ) },
      { title: 'What the design had to work with', icon: 'layers', text: 'The platform is mentor-led: the people teaching are the reason to join, so every class shows who teaches it and where they work. Lessons are long, 28 minutes for lesson 7, so a session often ends mid-lesson. And mentors are users too: they answer questions and build classes on the same platform.', ratios: [] },
    ],
  },
  {
    id: 'up-return',
    label: 'Coming back',
    title: 'One evening, from home to medal',
    lead: 'Rahul is one lesson from December’s medal. Follow his return visit in the prototype, step by step.',
    // screens-02 carries the block's title and words in its own head, so it is the chapter's only block.
    blocks: [{ title: '', text: '', ratios: AUTO, figure: (
      <ScreensV02 p={P} icon="loop" title="Rahul’s return visit" small="Six real screens from the prototype." win="Upskill"
        cta={{ href: PROTOTYPE, text: 'Try the live prototype' }} steps={[
          { icon: 'home', title: 'Home opens on lesson 7', text: 'No search: the lesson, the minute and the challenge are the first thing he sees.', caption: 'Stopped at 17:04 · 7 of 8 lessons this month', image: shot('home-rahul') },
          { icon: 'play', title: 'Resume at 17:04', text: 'The notes agent has kept up: four notes, the last one at 17:04. The tutor offers a hint under the video.', caption: '“Let silence work”, 17:04', image: shot('lesson') },
          { icon: 'checklist', title: 'Take the lesson check', text: 'Five questions. Each answer shows why it is right or wrong straight away.', caption: 'Question 1 of 5', image: shot('quiz-right') },
          { icon: 'check', title: 'Lesson 7 done', text: 'The score, the time, the hints used, each question with its answer, and the challenge now at 8 of 8.', caption: '5 of 5 right', image: shot('quiz-results') },
          { icon: 'medal', title: 'The December medal', text: 'The eighth lesson of the month earns the medal, with the cat cheering beside it.', caption: 'Collect your medal', image: shot('medal') },
          { icon: 'trophy', title: 'It stays in the medal case', text: 'Progress keeps every month: earned, missed and the one in progress.', caption: 'Sep 5 of 8 · Oct and Nov earned', image: shot('progress') },
        ]} />
    ) }],
  },
  {
    id: 'up-decisions',
    label: 'Decisions',
    title: 'Nine decisions, each tied to a need',
    lead: 'Each decision is ringed on the real screen, with the learner need it answers.',
    blocks: [
      { title: 'The decisions', icon: 'note', text: 'The ring positions are measured from the prototype, not drawn by hand.', ratios: AUTO, figure: (
        <DecisionsV07 p={P} title="Nine decisions" notes={DECISIONS.map((d) => ({ icon: d.icon, title: d.title, text: d.text, screen: SCREEN_OF[d.shot], sourceLabel: 'The learner need', source: d.need,
          figure: <div className="a-frame glass"><Marked image={img(d.shot, `${d.title}, ringed on the screen. ${ALT[d.shot]}`)} box={BOXES[d.shot]?.[d.ring]} /></div> }))} />
      ) },
    ],
  },
  {
    id: 'up-screens',
    label: 'Every screen',
    title: 'The learner side and the mentor side',
    lead: 'Real captures of the coded prototype at 1440 wide. Mentor photos are from Unsplash; the cat tutor is “Just a Hungry Cat” by Coco Jinjo (Sketchfab, CC BY 4.0).',
    // timeline-14 carries the block's title and words in its own head, so it is the chapter's only block.
    blocks: [{ title: '', text: '', ratios: AUTO, figure: (
      <TimelineV14 p={P} title="Fourteen stops" small="Eleven for learners, three for mentors, in the order they are met."
        action={<span className="a-pill line">Pick a screen</span>}
        stops={STOPS.map((s) => ({ title: s.name, icon: s.icon, text: s.text, image: shot(s.shot), screen: s.name, win: `Upskill · ${s.name}` }))} />
    ) }],
  },
  {
    id: 'up-look',
    label: 'The look',
    title: 'A dark room where the lesson is the light',
    lead: 'Plain dark greys so photos and video carry the colour, raspberry only on the main action and progress, and one typeface for every word and number.',
    blocks: [
      // system-15 carries the block's title and words in its own head.
      { title: '', text: '', ratios: AUTO, figure: (
        <SystemV15 p={P} title="Foundations" text="Every value is a token in the prototype’s stylesheet. Instrument Sans with tracking that tightens as the size grows, and tabular figures for numbers."
          kpis={[
            { icon: 'palette', label: 'Surfaces and accent', value: '5', unit: 'greys, 1 accent', viz: Viz.swatches(['#131313', '#212121', '#262626', '#303030', '#383838', '#C8245A']), foot: 'Window, panel, card, two raised' },
            { icon: 'type', label: 'Typeface', value: 'Aa', unit: 'Instrument Sans', viz: Viz.sizes([15, 16, 20, 32, 40]), foot: '15 to 40 px' },
            { icon: 'shapes', label: 'Corner radii', value: '3', unit: 'radii', viz: Viz.radii([8, 12, 18]), foot: '8, 12 and 18 px' },
            { icon: 'chart', label: 'Skill colours', value: '3', unit: 'skills', viz: Viz.swatches(['#FF8AA8', '#5ED3C4', '#F2B441']), foot: 'Research, AI, Systems' },
          ]}
          tokens={[['Window', 'win', '#131313'], ['Panel', 'panel', '#212121'], ['Card', 'card', '#262626'], ['Text', 'ink', '#F5F5F5'], ['Main action', 'acc', '#C8245A'], ['Accent text', 'acc-ink', '#FF8AA8']]
            .map(([name, v, hex]) => ({ name, css: `--${v}`, value: hex }))} />
      ) },
    ],
  },
]

export function CaseStudy23() {
  return (
    <ConceptStudy
      title="Upskill"
      summary="A learner who stops mid-lesson has to find their place again, and someone new has no first step. Upskill is a mentor-led learning platform whose home orders itself by the learner: back to the exact minute you stopped, a clear first step if you are new, and a monthly challenge that gives a reason to return."
      meta={['Freelance client project, NDA', '2025–2026, education, desktop web']}
      prototype={PROTOTYPE}
      theme={{ '--q-metric': '#FBE6EE', '--cs-next': '#C8245A', '--cs-next-hover': '#A81D4B' } as CSSProperties}
      hero={<img className="cs-media ac-shot" src={`${BASE}/home-rahul.webp`} width={1440} height={900} alt={ALT['home-rahul']} />}
      role="Solo product designer on a freelance client project under NDA, with the visuals rebuilt for this portfolio: references, flows, UI, the 3D medals and the coded prototype with a guided tour. Mentor photos are from Unsplash; the cat tutor is “Just a Hungry Cat” by Coco Jinjo on Sketchfab, CC BY 4.0."
      v10={{ p: P, heroLabel: 'Upskill · Rahul’s home',
        tools: [{ logo: 'figma', label: 'Figma' }, { label: 'Mobbin' }, { logo: 'blender', label: 'Blender' }, { logo: 'sketchfab', label: 'Sketchfab' }, { logo: 'unsplash', label: 'Unsplash' }, { logo: 'claude', label: 'Claude Code' }],
        icons: { glance: 'chart', targets: 'target', demo: 'play', compromises: 'alert', next: 'test' } }}
      glance={{ summary: 'The scope of the prototype.', bento: (
        <ResultsV08 p={P} rows={[
          { icon: 'users', label: 'Homes that order themselves', note: 'Priya, new, and Rahul, mid-class', value: '2' },
          { icon: 'window', label: 'Screens', note: 'Nine for learners, three for mentors', value: '12' },
          { icon: 'checklist', label: 'Lesson check', note: 'Five questions; three right finishes the lesson', value: '3', small: 'of 5', ticks: [3, 5] },
          { icon: 'compass', label: 'Guided tour', note: 'Every part in order, from the home to the medal case', value: '13', small: 'steps' },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'The aim is a learner who comes back because the next step is obvious and the progress is real. These are the targets to measure with real learners.',
        targets: (
          <ResultsV05 p={P} pill="Target" cards={[
            { icon: 'play', label: 'Resume from the home', value: '1', unit: 'click to the minute', viz: R05.path('home', 'play', '1 click') },
            { icon: 'loop', label: 'Mid-class learners back within a week', value: '60', unit: '%', viz: R05.gauge(60) },
          ]} />
        ),
        demo: 'The prototype runs both learners and the mentor side: resume lesson 7, read the notes, take the check, collect the medal, browse classes and mentors, join a live room, and as Kavya answer a question or start a class. A 13-step guided tour walks through it.',
        compromises: 'What is real in the prototype, and what is not yet.',
        figures: {
          demo: (
            <TimelineV11 p={P} cta={{ href: PROTOTYPE, text: 'Try the live prototype' }} cols={[
              { icon: 'home', label: 'Step 1', title: 'Open Rahul’s home', image: shot('home-rahul') },
              { icon: 'play', label: 'Step 2', title: 'Resume lesson 7', image: shot('lesson') },
              { icon: 'checklist', label: 'Step 3', title: 'Pass the lesson check', image: shot('quiz-right') },
              { icon: 'medal', label: 'Step 4', title: 'Collect the medal', image: shot('medal') },
            ]} />
          ),
          compromises: (
            <LimitsV01 p={P} icon="alert" title="Read with care" small="The client stays private under NDA, so the content is demo content." meterLabel="Stand-ins" rows={[
              { icon: 'users', title: 'Demo mentors and classes', text: 'Mentor names, classes and numbers are demo data. The companies are real names used as examples.', pill: { icon: 'edit', text: 'NDA', tone: 'muted' } },
              { icon: 'play', title: 'One complete lesson', text: 'Only lesson 7 has notes, hints and a check. Other lessons play with an empty notes agent, and the video is a still with a working clock.', pill: { icon: 'loop', text: 'Simulated', tone: 'warn' } },
              { icon: 'ai', title: 'Scripted AI', text: 'The notes agent matches keywords in the lesson’s notes, and the AI bar gives written answers per page. A real agent would read the transcript.', pill: { icon: 'loop', text: 'Simulated', tone: 'warn' } },
              { icon: 'sliders', title: 'Left out', text: 'Skill settings, recording a lesson, pricing and publishing a class are not part of this prototype.', pill: { icon: 'minus', text: 'Not built', tone: 'ac' } },
            ]} />
          ),
          next: (
            <LimitsV06 p={P} last="Real learners" tests={[
              { icon: 'play', title: 'Coming back', text: 'Ask five mid-class learners to continue their class from the home, and time how long it takes to reach the lesson.' },
              { icon: 'compass', title: 'A first visit', text: 'Give five people new to design the home and see whether they start the free lesson or go looking in the library.' },
              { icon: 'medal', title: 'The challenge', text: 'Over a month, see whether the challenge brings back learners who had stopped, or only counts those already coming.' },
            ]} />
          ),
        },
        next: 'Three tests, in order, for the next round with the client.',
      }}
    />
  )
}
