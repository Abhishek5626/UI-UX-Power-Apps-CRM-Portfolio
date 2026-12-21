/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/.
 * Picked to differ from Agent Control Room (CS18), Clinic Copilot (CS19) and Keel (CS20) wherever a kept variant fits the content.
 *   Session summary   · At a glance                       -> results-07     ResultsV07 (no wash)
 *   Warm-up           · One session                       -> problem-14     ProblemV14
 *                     · How it should feel                -> text only
 *   Listening         · Twelve references, by screen      -> inspiration-15 InspirationV15 (picked screen lists what each reference gave)
 *   Run-through       · The first session (one block)     -> screens-03     ScreensV03 (reused from ACR)
 *   Coach's notes     · The notes                         -> decisions-07   DecisionsV07 (reused from ACR, whole screens with a ring)
 *                     · Both, live                        -> MotionPair (Blender orb loop + live SVG flame), in the variants' white card (SystemLive)
 *                     · How each model is built           -> compared-11    ComparedV11 (orb and flame, nothing chosen)
 *   Voice kit         · Colour, type, icons and motion    -> system-10      SystemV10 (no backdrop)
 *   Next session      · Targets                           -> results-10     ResultsV10
 *                     · Demo                              -> timeline-11    TimelineV11 (reused from Keel)
 *                     · Challenges and compromises        -> limits-16      LimitsV16
 *                     · What I would test next            -> limits-06      LimitsV06 (reused from Keel)
 *   Shell (v10 prop): opening-10, headings-05, prev/next cards, as CS18.
 */
import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { FlatFlame, MotionPair, type Moment, type Note, type Ref } from '../components/lilt-kit/LiltKit.tsx'
import { ResultsV07, ResultsV10 } from '../components/variants/Results.tsx'
import { ProblemV14 } from '../components/variants/Problem.tsx'
import { InspirationV15 } from '../components/variants/Inspiration.tsx'
import { ScreensV03 } from '../components/variants/Screens.tsx'
import { DecisionsV07 } from '../components/variants/Decisions.tsx'
import { ComparedV11 } from '../components/variants/Compared.tsx'
import { SystemLive, SystemV10 } from '../components/variants/System.tsx'
import { TimelineV11 } from '../components/variants/Timeline.tsx'
import { LimitsV06, LimitsV16 } from '../components/variants/Limits.tsx'
import { Marked } from '../components/variants/parts.tsx'
import boxes from './case-data/lilt-boxes.json'

/** Lilt (MindSpring): freelance client project under NDA, written up like one speaking session (warm-up, listening,
 *  run-through, coach's notes, motion, voice kit, next session). Source: portfolio-outreach/p4-prototype. No review-round quotes. */
// shortcut: not deployed yet; this is the planned address, deploy before the page is published.
const PROTOTYPE = 'https://lilt-coach.vercel.app'
const BASE = '/case-study-21'
const P = 'lilt'
const AUTO = ['auto']

const REFS: Ref[] = [
  { img: 'headspace-sky', app: 'Headspace', took: 'Soft sky art above the question, so the first screen feels calm, not like a form.', screen: 'onboarding', n: 1 },
  { img: 'brilliant', app: 'Brilliant', took: 'A segmented bar at the very top that fills as you answer.', screen: 'onboarding', n: 2 },
  { img: 'clue', app: 'Clue', took: 'Goals as soft tiles with round icons, tinted when chosen.', screen: 'onboarding', n: 3 },
  { img: 'speak-home', app: 'Speak', took: 'The streak as a small chip in the top corner, always in sight, never shouting.', screen: 'today', n: 6 },
  { img: 'bloom', app: 'Bloom', took: 'A serif “Today” and one big daily card with a single Start button.', screen: 'today', n: 5 },
  { img: 'insight-timer', app: 'Insight Timer', took: 'Serif headings and small, quiet icons in soft tiles.', screen: 'today', n: 8 },
  { img: 'headspace-tabs', app: 'Headspace', took: 'A floating tab bar: a soft pill slides to where you are.', screen: 'today', n: 7 },
  { img: 'speak-sections', app: 'Speak', took: 'A section title and a one-line goal above the prompt, with the question count under it.', screen: 'practice', n: 12 },
  { img: 'meta-ai', app: 'Meta AI', took: 'Big text to read out loud, with the clock counting underneath.', screen: 'practice', n: 10 },
  { img: 'hinge', app: 'Hinge', took: 'Your voice as a wave in a rounded box, with one round button.', screen: 'practice', n: 11 },
  { img: 'speak-streak', app: 'Speak', took: 'A flame on a soft warm gradient, big enough to feel like a reward.', screen: 'streak', n: 13 },
  { img: 'finch', app: 'Finch', took: 'The week as dots in one card, with a plain line about why it matters.', screen: 'streak', n: 14 },
]

const MOMENTS: Moment[] = [
  { title: 'Choose what to work on', text: 'The coach asks one question under a small glass orb. Pick up to three goals: each chosen tile takes its own pastel gradient and a tick, and the button counts them.', shots: [
    { img: 'onboarding', alt: 'Goals: the question under the orb, nothing picked yet' }, { img: 'goals-picked', alt: 'Goals: two tiles picked, the button says Continue with 2 goals' }] },
  { title: 'One thing to do today', text: 'The week sits at the top, then one daily warm-up card: a weekend calendar, a sleepy sun and How was it?, set like stickers on a grainy sky. Start speaking is the only pink button on the screen.', shots: [
    { img: 'today', alt: 'Today: the week, the daily warm-up card and Quick practice' }] },
  { title: 'Read it out loud', text: 'A short paragraph about your weekend. Tap the mic and each word lights up as you reach it, while the orb speeds up and the wave grows through the colours.', shots: [
    { img: 'practice', alt: 'Practice: the paragraph to read and the mic button' }, { img: 'practice-live', alt: 'Practice while speaking: words light up and the wave grows' }] },
  { title: 'Light the flame', text: 'The flame lights and flickers, the count rolls from 11 to 12 and Thursday ticks in. Back on Today, the card shows your take as a colour wave and says see you tomorrow.', shots: [
    { img: 'streak', alt: 'Streak: the flame and a twelve-day count' }, { img: 'today-done', alt: 'Today, done: the card says see you tomorrow' }] },
]

const NOTES: Note[] = [
  { screen: 'onboarding', n: 1, title: 'A coach with no face', text: 'The coach is a small glass orb that breathes. People who freeze when they speak do not need someone staring at them.', from: 'Headspace’s sky' },
  { screen: 'onboarding', n: 3, title: 'Picked, and you can tell', text: 'A chosen goal gets its own pastel gradient and a tick. A fourth pick gently shakes its head instead of showing an error.', from: 'Clue’s tinted tiles' },
  { screen: 'today', n: 5, title: 'One card, one button', text: 'Today has one big card and Start speaking is the only pink button on the screen. The stickers say what today is about before you read a word.', from: 'Bloom’s daily card' },
  { screen: 'today', n: 4, title: 'The week, not the year', text: 'Done days fill with a pastel and today is dark. The streak chip sits top right, small.', from: 'Speak’s week dots and streak chip' },
  { screen: 'practice', n: 10, title: 'Never lose your place', text: 'Each word lights up as you reach it, and the rest wait in grey. Big text, no scrolling.', from: 'Meta AI’s read-aloud screen' },
  { screen: 'practice', n: 11, title: 'See your own voice', text: 'The wave grows while you speak and settles into the shape of your take when you stop.', from: 'Hinge’s voice prompt' },
  { screen: 'streak', n: 13, title: 'A flame you earn', text: 'The flame lights only when today’s practice is done. It flickers and changes shape as it burns; the number rolls up once, then rests.', from: 'Speak’s flame' },
  { screen: 'streak', n: 14, title: 'Nothing to lose sleep over', text: 'The week card says four days in a row and what tomorrow brings. No sharing, no warnings about losing the streak.', from: 'Finch’s week card' },
]

// ---- data for the variants, all from this case study (this file, LiltKit's data, lilt-boxes.json, public/case-study-21) ----
const img = (name: string, alt: string) => ({ src: `${BASE}/${name}.webp`, alt })
const SCREEN: Record<string, { label: string; icon: string }> = { onboarding: { label: 'Goals', icon: 'flag' }, today: { label: 'Today', icon: 'sun' }, practice: { label: 'Practice', icon: 'mic' }, streak: { label: 'Streak', icon: 'trophy' } }
const BOXES = boxes as Record<string, { n: number; x: number; y: number; w: number; h: number }[]>
const SHOT_ALT = Object.fromEntries(MOMENTS.flatMap((m) => m.shots.map((s) => [s.img, s.alt])))

const SESSION = [
  { icon: 'target', title: 'Pick your goals', text: 'Once, at the start. Up to three.', built: true },
  { icon: 'book', title: 'Question 1', text: 'Read a short paragraph out loud.', built: true },
  { icon: 'chat', title: 'Question 2', text: 'Answer in your own words.', built: false },
  { icon: 'users', title: 'Question 3', text: 'Your goal, in a real setting.', built: false },
  { icon: 'spark', title: 'Light the flame', text: 'Today counts. See you tomorrow.', built: true },
]

const REF_SCREENS = [...new Set(REFS.map((r) => r.screen))].map((key) => ({
  ...SCREEN[key], refs: REFS.filter((r) => r.screen === key).map((r) => ({ app: r.app, take: r.took, image: img(`refs/${r.img}`, `${r.app} screen`) })),
}))

// one entry per real capture, in the order a first-time user meets them
const SHOT_LABEL: Record<string, [string, string]> = {
  onboarding: ['Goals', 'flag'], 'goals-picked': ['Goals, picked', 'check'], today: ['Today', 'sun'], practice: ['Practice', 'book'],
  'practice-live': ['Speaking', 'mic'], streak: ['Streak', 'trophy'], 'today-done': ['Today, done', 'check'],
}
const SHOTS = MOMENTS.flatMap((m) => m.shots.map((s) => ({ image: img(s.img, s.alt), label: SHOT_LABEL[s.img][0], icon: SHOT_LABEL[s.img][1], title: m.title, text: m.text })))

// each note on its whole screen, the part ringed; the picked and speaking captures show the part in use (same layout, same boxes)
const NOTE_SHOT: Record<string, string> = { 'onboarding-1': 'onboarding', 'onboarding-3': 'goals-picked', 'practice-10': 'practice-live', 'practice-11': 'practice-live' }
const NOTE_ICON = ['ai', 'check', 'mic', 'calendar', 'book', 'wave', 'spark', 'heart']

const RECIPE = [
  { name: 'The orb', icon: 'ai', media: 'orb', alt: 'The Blender orb', icons: ['shapes', 'palette', 'bulb', 'loop'], steps: [
    ['A thin glass shell', 'Clear with a glossy edge that gets stronger at the rim; the back faces stay clear so no grey ring forms.'],
    ['A colour cloud inside', 'Two slowly turning noises through peach, coral, rose and lilac, glowing like light, not fog.'],
    ['Studio light', 'One window light top-left, a lilac rim, and a soft horizon for the edge to catch.'],
    ['A seamless loop', '120 frames, exported as video with a see-through background.'],
  ] },
  { name: 'The flame', icon: 'spark', media: 'flame', alt: 'The flat flame, live', icons: ['edit', 'palette', 'loop', 'smile'], steps: [
    ['Drawn flat', 'Three SVG outlines: the outer flame with its tongues, the yellow heart and one loose flick on the right.'],
    ['Cel shading and grain', 'One darker tone clipped to the right side, a highlight on the left, and a soft grain inside, like the stickers on Today.'],
    ['It burns', 'Each outline morphs between three shapes on its own timing, so the flame never repeats in step.'],
    ['A face', 'Two eyes that blink now and then and a small smile. It lights with a spring, and a tap makes it hop.'],
  ] },
]

const chapters = [
  { name: 'Session summary', detail: 'Lilt at a glance', id: 'lt-summary' },
  { name: 'Warm-up', detail: 'Who it is for, and why two minutes', id: 'lt-warmup' },
  { name: 'Listening', detail: 'Twelve references, by screen', id: 'lt-listening' },
  { name: 'Run-through', detail: 'The first session, step by step', id: 'lt-run' },
  { name: 'Coach’s notes', detail: 'Eight decisions, explained', id: 'lt-notes' },
  { name: 'Finding the motion', detail: 'A glass orb and a flat flame', id: 'lt-motion' },
  { name: 'Voice kit', detail: 'Colour, type, icons and motion rules', id: 'lt-kit' },
  { name: 'Next session', detail: 'Targets and next tests', id: 'lt-next' },
]

const sections: Section[] = [
  {
    id: 'lt-warmup',
    label: 'Warm-up',
    title: 'For people who freeze when it is their turn',
    lead: 'In meetings, interviews and small talk, plenty of people know what they want to say and still go quiet. Courses ask for an hour. Lilt asks for two minutes, out loud, every day.',
    blocks: [
      { title: 'One session', icon: 'calendar', text: 'Pick your goals once. Then every day: read a short paragraph out loud, answer two more questions, and light the flame. The prototype builds the first question and the streak; the other two are planned.', ratios: AUTO, figure: (
        <ProblemV14 p={P} builtLabel="In the prototype" plannedLabel="Planned" steps={SESSION} />
      ) },
      { title: 'How it should feel', icon: 'smile', text: 'Like a calm coach, not a game. Quiet colours under a soft sky, a coach with no face, one thing to do per screen, and motion only when something you did deserves it.', ratios: [] },
    ],
  },
  {
    id: 'lt-listening',
    label: 'Listening',
    title: 'What I listened to first',
    lead: 'Before designing each screen I put Mobbin references on a board in Figma and picked what to keep from each. Every pick gave Lilt one idea, redrawn in Lilt’s own type, colour and corners.',
    blocks: [
      { title: 'Twelve references, by screen', icon: 'images', text: 'Pick a screen to see its references, and the idea each one gave Lilt.', ratios: AUTO, figure: (
        <InspirationV15 p={P} label="References across four screens" total={REFS.length} unit="from Mobbin" screens={REF_SCREENS} />
      ) },
    ],
  },
  {
    id: 'lt-run',
    label: 'Run-through',
    title: 'From a question to a flame',
    lead: 'Goals, today, read aloud, streak. These are real captures of the coded prototype, in the order a first-time user meets them.',
    // screens-03 carries the block's title and words in its own head, so it is the chapter's only block.
    blocks: [{ title: '', text: '', ratios: AUTO, figure: (
      <ScreensV03 p={P} icon="route" title="The first session" small="Four moments, from the first question to the flame." shots={SHOTS} />
    ) }],
  },
  {
    id: 'lt-notes',
    label: 'Coach’s notes',
    title: 'Eight decisions, explained',
    lead: 'Each note shows one part of the product, why it works that way, and where the idea came from.',
    blocks: [
      { title: 'The notes', icon: 'note', text: 'Eight parts of the prototype, each ringed on its real screen, with where the idea came from.', ratios: AUTO, figure: (
        <DecisionsV07 p={P} title="Four screens" notes={NOTES.map((x, k) => {
          const shot = NOTE_SHOT[`${x.screen}-${x.n}`] ?? x.screen
          return { icon: NOTE_ICON[k], title: x.title, screen: SCREEN[x.screen].label, text: x.text, sourceLabel: 'Came from', source: x.from,
            figure: <div className="a-frame glass lt-note"><Marked image={img(shot, SHOT_ALT[shot])} box={BOXES[x.screen].find((b) => b.n === x.n)} /></div> }
        })} />
      ) },
    ],
  },
  {
    id: 'lt-motion',
    label: 'Finding the motion',
    title: 'A glass orb and a flat flame',
    lead: 'The orb and the flame are the only two things in Lilt that move on their own. CSS and live WebGL orbs looked fake, so the orb was modelled and rendered in Blender. The 3D flame lacked character next to the cartoon stickers on Today, so it was redrawn flat, as live SVG.',
    blocks: [
      { title: 'Both, live', icon: 'play', text: 'The orb is a 120-frame Blender loop. The flame is drawn in the page, its three outlines changing shape on their own timings. Press the button to light it again.', ratios: AUTO, figure: <SystemLive p={P}><MotionPair /></SystemLive> },
      { title: 'How each model is built', icon: 'cube', text: 'Simple on purpose: the orb is a few soft shapes and good light, the flame a few flat shapes and one face.', ratios: AUTO, figure: (
        <ComparedV11 p={P} cards={RECIPE.map((m) => ({ icon: m.icon, title: m.name, media: m.media === 'flame' ? <div className="lt lt-ff-stage" role="img" aria-label={m.alt}><FlatFlame /></div> : <img src={`${BASE}/media/${m.media}.png`} alt={m.alt} loading="lazy" />,
          rows: m.steps.map(([t, x], k) => ({ icon: m.icons[k], title: t, text: x })) }))} />
      ) },
    ],
  },
  {
    id: 'lt-kit',
    label: 'Voice kit',
    title: 'Lilt’s own voice',
    lead: 'Lilt’s look borrows from ConJoin, an AI health assistant shot on Behance: a serif with one italic word, plum ink, a pink main button and grainy pastel skies. These are the values from the prototype’s stylesheet.',
    blocks: [
      { title: 'Colour, type, icons and motion', icon: 'palette', text: 'Pink for the one action on each screen, plum for words, a pastel gradient for each goal, day and progress bar, flame orange only for the streak, and a grainy lilac-to-butter sky. Libre Baskerville for headings, Manrope for everything else.', ratios: AUTO, figure: (
        <SystemV10 p={P} title="Type and colour" small="One pink, grainy pastels."
          colours={[
            { name: 'Pink', value: '#E86AB0', use: 'The one main button, ticks and links', swatch: '#E86AB0', copy: true },
            { name: 'Plum', value: '#4A1E5C', use: 'Words and today’s marker', swatch: '#4A1E5C', copy: true },
            { name: 'Pastels', value: 'Rose, peach, butter, olive, lilac', use: 'Goals, days and the voice wave', swatch: 'linear-gradient(90deg, #F9A8D4, #FBC59A 30%, #F8DD8E 52%, #C7DA8A 72%, #CDA8F0)' },
            { name: 'Flame', value: '#FFD45C to #F26A2A', use: 'The streak, nothing else', swatch: 'linear-gradient(160deg, #FFD45C, #FF9445 55%, #F26A2A)' },
            { name: 'Sky', value: '#E9C6F5 to #FFF5DE', use: 'Behind the coach and the streak, with grain', swatch: 'linear-gradient(180deg, #E9C6F5, #F9CFE0 34%, #FDDDC2 62%, #FFF5DE)' },
          ]}
          type={[{ icon: 'type', label: 'Headings', text: 'Libre Baskerville, for headings, with one word in italic' }, { icon: 'doc', label: 'Everything else', text: 'Manrope, for every number, label and line of text' }]}
          icons={['home-5-fill', 'mic-fill', 'bar-chart-box-line', 'user-line', 'fire-fill'].map((n) => ({ src: `${BASE}/icons/${n}.svg`, alt: n }))}
          iconsText="Remix Icon, filled for the current tab and line for the rest. Content icons stay small and one colour."
          rules={[
            { icon: 'cube', title: 'Still objects, inner flow', text: 'The orb never bounces. Only the colour inside it moves.' },
            { icon: 'voice', title: 'Motion answers something', text: 'The orb speeds up while you speak; the flame lights when today counts.' },
            { icon: 'clock', title: 'One moment at a time', text: 'The flame, then the number, then Thursday. Never all at once.' },
          ]} />
      ) },
    ],
  },
]

export function CaseStudy21() {
  return (
    <ConceptStudy
      title="Lilt"
      summary="A daily speaking coach for people who freeze when it is their turn to talk: two minutes a day, out loud, with a calm AI coach and a streak that never nags."
      meta={['Freelance client project, NDA', '2025–2026, consumer mobile']}
      prototype={PROTOTYPE}
      theme={{ '--q-metric': '#FBE3F1', '--cs-next': '#E86AB0', '--cs-next-hover': '#D2559C' } as CSSProperties}
      hero={
        <div className="lt-hero">
          <img src={`${BASE}/goals-picked.webp`} width={780} height={1688} alt="Goals: pick up to three things to get better at" />
          <img src={`${BASE}/today.webp`} width={780} height={1688} alt="Today: this week’s practice and one daily warm-up card" />
          <img src={`${BASE}/streak.webp`} width={780} height={1688} alt="Streak: the flame and a twelve-day count" />
        </div>
      }
      role="Solo product designer on a freelance client project under NDA, with the visuals rebuilt for this portfolio: references, flows, UI, the 3D orb in Blender, the flat SVG flame, and the coded prototype with a guided tour. Tools: Mobbin, Dribbble, Figma, Blender and Claude Code, plus a capture script that measures the prototype for this case study."
      v10={{ p: P, heroLabel: 'Lilt · Goals, Today and Streak',
        tools: [{ logo: 'figma', label: 'Figma' }, { label: 'Mobbin' }, { logo: 'dribbble', label: 'Dribbble' }, { logo: 'blender', label: 'Blender' }, { logo: 'claude', label: 'Claude Code' }],
        icons: { glance: 'chart', targets: 'target', demo: 'play', compromises: 'alert', next: 'test' } }}
      glance={{ summary: 'The session in four numbers.', bento: (
        <ResultsV07 p={P} image={img('today', 'Today: this week’s practice and one daily warm-up card')} items={[
          { icon: 'mobile', label: 'Screens in the prototype', value: '4' },
          { icon: 'route', label: 'Steps in the guided tour', value: '12' },
          { icon: 'images', label: 'References, picked on a Figma board', value: '12' },
          { icon: 'loop', label: 'Builds to get the motion right', value: '4' },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'Lilt is live with the client’s users. The next session is the Weekly progress screen.',
        targets: (
          <ResultsV10 p={P} cta={{ href: PROTOTYPE, text: 'Try the live prototype' }}
            main={{ icon: 'users', label: 'Target: finish their first warm-up with no help', value: '8', unit: 'of 10', hit: 8, of: 10, how: 'How we check it: watch ten first-time users go from goals to the flame.' }}
            days={{ icon: 'calendar', label: 'Target: days practised in a test week', value: '4', unit: 'of 7', hit: 4, of: 7, how: 'Ten people use Lilt for a week; count the days with a finished warm-up.' }}
            path={{ icon: 'timer', label: 'Target: a daily session', value: '2', unit: 'min or less', how: 'Time each warm-up from Start speaking to the flame.', from: 'mic', to: 'spark' }} />
        ),
        demo: 'The prototype runs the whole first session: pick goals, start the warm-up, read out loud while the words light up, and light the flame. A 12-step guided tour walks through it.',
        compromises: 'Three things to keep in mind when reading this case study.',
        figures: {
          demo: (
            <TimelineV11 p={P} cta={{ href: PROTOTYPE, text: 'Try the live prototype' }} cols={[
              { icon: 'flag', label: 'Step 1', title: 'Pick up to three goals', image: img('goals-picked', 'Pick up to three goals') },
              { icon: 'sun', label: 'Step 2', title: 'Start the daily warm-up', image: img('today', 'Start the daily warm-up') },
              { icon: 'mic', label: 'Step 3', title: 'Read out loud', image: img('practice-live', 'Read out loud') },
              { icon: 'spark', label: 'Step 4', title: 'Light the flame', image: img('streak', 'Light the flame') },
            ]} />
          ),
          compromises: (
            <LimitsV16 p={P} ring={{ icon: 'calendar', title: 'One session', label: 'In the prototype', value: SESSION.filter((x) => x.built).length, of: SESSION.length, rest: 'Planned' }} rows={[
              { icon: 'mic', title: 'No real listening', text: 'The prototype does not hear or score your voice. The words, wave and orb follow a timer.', pill: { icon: 'loop', text: 'Simulated' } },
              { icon: 'chart', title: 'Progress and You', text: 'Two of the four tabs are not designed yet. Tapping them says so.', pill: { icon: 'arrow', text: 'Next', ac: true } },
              { icon: 'calendar', title: 'A made-up streak', text: 'Day 12 and the week’s ticks are demo data.', pill: { icon: 'edit', text: 'Invented' } },
            ]} />
          ),
          next: (
            <LimitsV06 p={P} last="A real speaker" tests={[
              { icon: 'chart', title: 'Design Weekly progress', text: 'How your speaking changed this week, in words before charts, with the same calm as the streak.' },
              { icon: 'voice', title: 'Real voice feedback', text: 'Connect speech recognition, then test whether the feedback feels kind or judging.' },
              { icon: 'users', title: 'A week with ten people', text: 'A diary study: do people come back on day three, and why or why not.' },
            ]} />
          ),
        },
        next: 'Three things, in order, before Lilt meets a real speaker.',
      }}
    />
  )
}
