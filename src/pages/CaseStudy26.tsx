/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/.
 * Built on Upskill's (CS23) shell; the phone parts borrow Veer's (CS22) phone variants, because this case has both sides.
 *   At a glance  · At a glance                        -> problem-13     ProblemV13 (one card per number, as Veer)
 *   The problem  · Managed, or managed and shown      -> problem-05     ProblemV05
 *                · Anil and Kavya (one block)          -> profile-09     ProfileV09
 *                · What the design had to work with    -> text only
 *   One proposal · From Kavya's desk to Anil's yes     -> screens-02     ScreensV02
 *   Decisions    · Anil's side                         -> decisions-04   DecisionsV04 (phone, part ringed)
 *                · Kavya's side                        -> decisions-04   DecisionsV04 wide (one card per decision, part ringed)
 *   Every screen · Customer app / Agent desk           -> timeline-14    TimelineV14 (phone version, then desktop version)
 *   The look     · Foundations                         -> system-15      SystemV15
 *   Outcome      · Targets                             -> results-05     ResultsV05
 *                · Demo                                -> timeline-11    TimelineV11
 *                · Challenges and compromises          -> limits-01      LimitsV01
 *                · What I would test next              -> limits-06      LimitsV06
 */
import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { ResultsV05, R05 } from '../components/variants/Results.tsx'
import { ProblemV05, ProblemV13 } from '../components/variants/Problem.tsx'
import { ProfileV09 } from '../components/variants/Profile.tsx'
import { ScreensV02 } from '../components/variants/Screens.tsx'
import { DecisionsV04 } from '../components/variants/Decisions.tsx'
import { Marked } from '../components/variants/parts.tsx'
import { TimelineV11, TimelineV14 } from '../components/variants/Timeline.tsx'
import { SystemV15, Viz } from '../components/variants/System.tsx'
import { LimitsV01, LimitsV06 } from '../components/variants/Limits.tsx'
import boxes from './case-data/wealth-boxes.json'

/** Wealth platform: KPMG client project for an Indian car maker, under NDA (never name it). Told problem -> customer and agent
 *  -> one proposal end to end -> decisions per side -> screens. Every screen is a real capture of
 *  portfolio-outreach/wealth-prototype/site (case-shots.js, which also measures the rings into wealth-boxes.json).
 *  Names and amounts on screen are the prototype's demo data. No invented research, quotes or results. */
const BASE = '/case-study-26'
const P = 'wealth'
const AUTO = ['auto']
const BOXES = boxes as Record<string, Record<string, { x: number; y: number; w: number; h: number }>>
// The prototype is served by the portfolio itself (public/wealth-prototype), so it updates with the case study.
const PROTOTYPE = '/wealth-prototype/app.html'
const img = (name: string, alt: string) => ({ src: `${BASE}/${name}.webp`, alt })

const ALT: Record<string, string> = {
  home: 'Anil’s home: ₹62,40,500 in large type, and a list of what Kavya is doing, each with its status',
  'home-proposal': 'Anil’s home further down: Kavya Rao proposes moving ₹3,00,000 from equity to bonds, waiting for him, with Review and Ask Kavya',
  drawer: 'The menu: Anil with his agent Kavya Rao at the top, then Home, Portfolio, Proposals, Goals, Documents and My agent',
  'portfolio-top': 'Portfolio: ₹62,40,500, up 7.2% this year, with a one-year chart',
  portfolio: 'Portfolio further down: the allocation bar and each part, from equity funds at 38% to cash at 3%',
  review: 'Kavya’s proposal: from Flexi Cap Fund to Corporate Bond Fund, the mix now and after, and the amount and charges',
  'review-approve': 'The end of the proposal: total moved ₹3,00,000, an Approve button and Ask Kavya a question',
  goals: 'Goals: retiring at 60 is almost on track, ₹94.9 L against ₹95.0 L needed, with a monthly top-up slider at ₹40,000',
  'desk-home': 'Kavya’s desk home: year-end reviews at 60%, today’s to-dos, and a Book a review panel on the right',
  'desk-clients': 'Clients: 48 clients with their status and drift, and Anil Mehta’s panel open beside the list',
  'desk-proposal': 'New proposal for Anil Mehta: the switch, the mix after it, the costs and the total moved',
}
const shot = (name: string) => img(name, ALT[name])
// a phone screen centred on the page wash, for figures that frame a desktop window or a wide card
const wide = (name: string) => img(`${name}-wide`, ALT[name])

// Anil's side: phone screens, the part ringed (DecisionsV04). `from` is the app the liked reference came from.
const ANIL = [
  { shot: 'home-proposal', ring: 'proposal', icon: 'check', title: 'Nothing moves without his yes', from: 'N26',
    text: 'Every change Kavya wants to make waits on Anil’s home as one card: what moves, why in one line, and two buttons, Review or Ask Kavya.' },
  { shot: 'home', ring: 'activity', icon: 'eye', title: 'He sees everything Kavya does', from: 'Finura',
    text: 'What Kavya is doing lists her work with a status: waiting for his OK, done, booked. Nothing happens to his money off screen.' },
  { shot: 'home', ring: 'balance', icon: 'wallet', title: 'One number, large', from: 'N26',
    text: 'The first thing on the home is his money, ₹62,40,500, and today’s change, in 46 px type. Lists read at 14 px, and every button is at least 44 px tall.' },
  { shot: 'review', ring: 'mix', icon: 'pie', title: 'Before and after, in one picture', from: 'N26',
    text: 'The proposal shows his mix now and after the switch as two bars, with each part’s move written out: equity funds 38% to 33%.' },
  { shot: 'review', ring: 'costs', icon: 'receipt', title: 'The costs before the button', from: 'N26',
    text: 'Amount, date, charges, exit load and tax on gain come before Approve, and Why Kavya suggests this opens her reason.' },
  { shot: 'review-approve', ring: 'approve', icon: 'chat', title: 'Approve, or ask first', from: 'N26',
    text: 'The total moved sits above Approve. If anything is unclear, Ask Kavya a question sits beside it at the same size, so asking is as easy as saying yes.' },
  { shot: 'goals', ring: 'slider', icon: 'target', title: 'What a top-up changes', from: 'Wealthfront',
    text: 'Retiring at 60 is almost on track. Moving the monthly top-up redraws the projection, so he sees the gap close.' },
]
const PHONE_SCREEN: Record<string, string> = { home: 'Home', 'home-proposal': 'Home', review: 'Proposal', 'review-approve': 'Proposal', goals: 'Goals' }

// Kavya's side: whole desk screens, the part ringed, one card per decision (DecisionsV04 wide).
const KAVYA = [
  { shot: 'desk-home', ring: 'progress', icon: 'flag', title: 'The season’s work as one bar', from: 'Mailchimp',
    text: 'Year-end reviews are 60% done, with 19 clients to go before 31 March, at the top of her home where she starts the day.' },
  { shot: 'desk-home', ring: 'todos', icon: 'checklist', title: 'Today first', from: 'Expensify',
    text: 'The to-dos name the work, not the screen: follow up 2 proposals, review 5 drifted clients, write 3 meeting notes. Each has Begin.' },
  { shot: 'desk-home', ring: 'book', icon: 'calendar', title: 'Book a review without leaving home', from: 'Mailchimp',
    text: 'The panel on the right offers the next free slot, the client and topic, and an SMS reminder the day before.' },
  { shot: 'desk-clients', ring: 'table', icon: 'users', title: 'Who needs her, at a glance', from: 'Contra, Hashnode',
    text: 'Every client has a status, waiting approval, needs review, on plan, and their drift from plan, so the list sorts itself by what needs action. Text tabs cut it to one group in a tap; search, Filter and Sort sit above it as plain text, so the list stays the loudest thing on the page.' },
  { shot: 'desk-clients', ring: 'panel', icon: 'layout', title: 'No separate client page', from: 'Quo',
    text: 'Clicking a client opens a panel beside the list: family, managed account, notes and New proposal. Kavya never loses her place in the list.' },
  { shot: 'desk-proposal', ring: 'summary', icon: 'receipt', title: 'The costs are part of the proposal', from: 'Binance, Uniswap, Square',
    text: 'Each switch reads as one line: from Flexi Cap Fund to Corporate Bond Fund, how much, with 25%, 50% or All of what Anil holds, and his new equity and debt mix right under it. The exit load and tax inside the ₹1.25 L limit add up beside it. What Anil will read is what she sees.' },
]

const CUSTOMER_STOPS = [
  { name: 'Home', icon: 'home', shots: ['home', 'home-proposal'], text: 'His money, what Kavya is doing, and the proposal waiting for him.' },
  { name: 'Menu', icon: 'list', shots: ['drawer'], text: 'Every page in one side menu, with his agent named at the top.' },
  { name: 'Portfolio', icon: 'chart', shots: ['portfolio-top', 'portfolio'], text: 'The value over time, his accounts, the allocation and every holding.' },
  { name: 'Proposal', icon: 'doc', shots: ['review', 'review-approve'], text: 'What moves, the mix before and after, the costs, then Approve or ask.' },
  { name: 'Goals', icon: 'target', shots: ['goals'], text: 'Retirement at 60, the gap, and a top-up slider that redraws the plan.' },
]
const DESK_STOPS = [
  { name: 'Home', icon: 'home', shot: 'desk-home', text: 'Year-end review progress, today’s to-dos and booking a review.' },
  { name: 'Clients', icon: 'users', shot: 'desk-clients', text: '48 clients by status and drift, with a client panel beside the list.' },
  { name: 'New proposal', icon: 'edit', shot: 'desk-proposal', text: 'Switches, the mix after them and the costs, ready to send.' },
]

const chapters = [
  { name: 'At a glance', detail: 'The platform in four numbers', id: 'wl-summary' },
  { name: 'The problem', detail: 'Someone else manages your money', id: 'wl-problem' },
  { name: 'One proposal', detail: 'From Kavya’s desk to Anil’s yes', id: 'wl-flow' },
  { name: 'Decisions', detail: 'Seven for Anil, six for Kavya', id: 'wl-decisions' },
  { name: 'Every screen', detail: 'Customer app and agent desk', id: 'wl-screens' },
  { name: 'The look', detail: 'One kit, two modes', id: 'wl-look' },
  { name: 'Outcome', detail: 'Targets, limits and next tests', id: 'wl-next' },
]

const sections: Section[] = [
  {
    id: 'wl-problem',
    label: 'The problem',
    title: 'Handing over your money should not mean losing sight of it',
    lead: 'The client, an Indian car maker, sells a wealth add-on with its cars to buyers aged 50 to 60. An assigned agent manages and invests their money. The customer has to trust what they cannot see, and the agent has to get many clients to say yes.',
    blocks: [
      { title: 'Managed, or managed and shown', icon: 'eye', text: 'The brief set one rule: the agent proposes, the customer approves each change. Everything else follows from making that approval easy to give and safe to give.', ratios: AUTO, figure: (
        <ProblemV05 p={P} sides={[
          { title: 'Money someone else manages', small: 'What the customer fears', stack: ['wallet', 'lock'], rows: [
            { icon: 'clock', text: 'Hearing about a change after it happened' },
            { icon: 'doc', text: 'Fund names and charges in jargon' },
            { icon: 'alert', text: 'No clear way to say no, or to ask' },
          ] },
          { title: 'Managed, and shown', small: 'What the add-on does', stack: ['user', 'users'], rows: [
            { icon: 'check', text: 'Every change waits for the customer’s OK' },
            { icon: 'receipt', text: 'What moves and what it costs, in plain words' },
            { icon: 'chat', text: 'Approve or ask the agent, side by side' },
          ] },
        ]} />
      ) },
      { title: '', text: '', ratios: AUTO, figure: (
        <ProfileV09 p={P} people={[
          { icon: 'user', title: 'Anil, the customer', label: 'Car buyer, 57', image: shot('home'),
            text: 'Anil plans to retire in 2029 and reads his account on his phone. He wants to know his money is safe and growing, and to approve each change without reading jargon.' },
          { icon: 'users', title: 'Kavya, his agent', label: 'Manages 48 clients', image: shot('desk-home'),
            text: 'Kavya looks after a book of clients from her desk. She needs to see who has drifted from their plan, prepare a proposal fast and know who still has to answer.' },
        ]} />
      ) },
      { title: 'What the design had to work with', icon: 'layers', text: 'Two people with opposite needs on one product: Anil reads on a phone and wants few, large things; Kavya works on a desktop and wants many, dense rows. So the platform is one kit in two modes. The proposal card, allocation bar and holdings list are the same parts in both, at 18 px for Anil and 14 px for Kavya.', ratios: AUTO },
    ],
  },
  {
    id: 'wl-flow',
    label: 'One proposal',
    title: 'From Kavya’s desk to Anil’s yes',
    lead: 'Follow one proposal through both sides of the prototype, from the agent who writes it to the customer who answers it.',
    blocks: [{ title: '', text: '', ratios: AUTO, figure: (
      <ScreensV02 p={P} icon="loop" title="One proposal, two sides" small="Six real screens from the prototype." win="Wealth platform"
        cta={{ href: PROTOTYPE, text: 'Try the live prototype' }} steps={[
          { icon: 'users', title: 'Kavya opens Anil', text: 'Anil has drifted 5% from his plan. His panel opens beside the list, with his managed account and New proposal.', caption: 'Agent desk · Clients', image: shot('desk-clients') },
          { icon: 'edit', title: 'She builds the switch', text: '₹3,00,000 from Flexi Cap Fund to Corporate Bond Fund. The mix after and the costs add up as she types.', caption: 'Agent desk · New proposal', image: shot('desk-proposal') },
          { icon: 'bell', title: 'It waits on Anil’s home', text: 'Kavya Rao proposes, waiting for you, with one line on why: you retire in 2029.', caption: 'Customer app · Home', image: shot('home-proposal'), phone: true },
          { icon: 'pie', title: 'He reads what changes', text: 'The mix now and after, and each part’s move, equity funds 38% to 33%.', caption: 'Customer app · Proposal', image: shot('review'), phone: true },
          { icon: 'check', title: 'He approves, or asks', text: 'Total moved ₹3,00,000, then Approve, with Ask Kavya a question right under it.', caption: 'Customer app · Proposal', image: shot('review-approve'), phone: true },
          { icon: 'target', title: 'His goal stays in view', text: 'Retiring at 60 is almost on track, and a top-up shows how to close the gap.', caption: 'Customer app · Goals', image: shot('goals'), phone: true },
        ]} />
    ) }],
  },
  {
    id: 'wl-decisions',
    label: 'Decisions',
    title: 'Seven decisions for Anil, six for Kavya',
    lead: 'Each decision is ringed on the real screen, with the app its reference came from. The rings are measured from the prototype, not drawn by hand.',
    blocks: [
      { title: 'Anil’s side', icon: 'mobile', text: 'Read first, few choices per screen, and the approval never more than two taps from the home.', ratios: AUTO, figure: (
        <DecisionsV04 p={P} phone notes={ANIL.map((d) => ({ icon: d.icon, title: d.title, text: d.text, from: `From ${d.from}`, win: PHONE_SCREEN[d.shot],
          image: img(d.shot, `${d.title}, ringed on the screen. ${ALT[d.shot]}`), box: BOXES[d.shot]?.[d.ring] }))} />
      ) },
      { title: 'Kavya’s side', icon: 'laptop', text: 'Dense, sorted by what needs action, and every client one click away without leaving the list.', ratios: AUTO, figure: (
        <DecisionsV04 p={P} notes={KAVYA.map((d) => ({ icon: d.icon, title: d.title, text: d.text, from: `From ${d.from}`,
          win: `Wealth desk · ${d.shot === 'desk-home' ? 'Home' : d.shot === 'desk-clients' ? 'Clients' : 'New proposal'}`,
          image: img(d.shot, `${d.title}, ringed on the screen. ${ALT[d.shot]}`), box: BOXES[d.shot]?.[d.ring] }))} />
      ) },
    ],
  },
  {
    id: 'wl-screens',
    label: 'Every screen',
    title: 'The customer app and the agent desk',
    lead: 'Real captures of the coded prototype: the customer app at 390 wide, the agent desk at 1440.',
    blocks: [
      { title: '', text: '', ratios: AUTO, figure: (
        <TimelineV14 p={P} title="Customer app" small="Five stops, in the order Anil meets them." action={<span className="a-pill line">Pick a screen</span>}
          stops={CUSTOMER_STOPS.map((s) => { const phones = s.shots.map((m) => shot(m)); return { title: s.name, icon: s.icon, text: s.text, phones, image: phones[0], screen: `${phones.length} ${phones.length > 1 ? 'screens' : 'screen'}`, win: s.name } })} />
      ) },
      { title: '', text: '', ratios: AUTO, figure: (
        <TimelineV14 p={P} title="Agent desk" small="Three stops, from Kavya’s day to a proposal." action={<span className="a-pill line">Pick a screen</span>}
          stops={DESK_STOPS.map((s) => ({ title: s.name, icon: s.icon, text: s.text, image: shot(s.shot), screen: s.name, win: `Wealth desk · ${s.name}` }))} />
      ) },
    ],
  },
  {
    id: 'wl-look',
    label: 'The look',
    title: 'Calm, cool grey, and one colour for what matters',
    lead: 'A cool grey page, white cards with a soft shadow, and indigo only for the main action and the agent’s proposals. The same tokens drive both modes; only the type scale and row heights change.',
    blocks: [
      { title: '', text: '', ratios: AUTO, figure: (
        <SystemV15 p={P} title="Foundations" text="Every value is a token in the prototype’s stylesheet and a variable in Figma, under the same name. Inter for every word and number, with tabular figures for money."
          kpis={[
            { icon: 'palette', label: 'Surfaces and accent', value: '4', unit: 'colours', viz: Viz.swatches(['#F6F7F9', '#FFFFFF', '#F1F0FD', '#4B40C4']), foot: 'Page, card, soft and main action' },
            { icon: 'type', label: 'Typeface', value: 'Aa', unit: 'Inter', viz: Viz.sizes([12, 14, 16, 26, 46]), foot: '14 px lists and 12 px detail for Anil, 14 px body for Kavya' },
            { icon: 'shapes', label: 'Corner radii', value: '4', unit: 'radii', viz: Viz.radii([8, 12, 20, 28]), foot: '8, 12, 20 and 28 px' },
            { icon: 'chart', label: 'Chart colours', value: '6', unit: 'asset classes', viz: Viz.swatches(['#5F55D6', '#2A9D93', '#D99A2B', '#D2607A', '#4F9FE0', '#8D92A6']), foot: 'Equity, debt, deposits, gold, PPF, cash' },
          ]}
          tokens={[['Page', 'color-bg', '#F6F7F9'], ['Card', 'color-surface', '#FFFFFF'], ['Text', 'color-text', '#17171C'], ['Main action', 'color-primary', '#4B40C4'], ['Soft tint', 'color-primary-soft', '#F1F0FD'], ['Gain', 'color-success', '#1B7743']]
            .map(([name, v, hex]) => ({ name, css: `--${v}`, value: hex }))} />
      ) },
    ],
  },
]

export function CaseStudy26() {
  return (
    <ConceptStudy
      title="Wealth platform"
      summary="Car buyers aged 50 to 60 hand their savings to an assigned agent. The platform lets the agent manage and propose, and the customer see everything and approve each change: a customer app and an agent desk built from one kit."
      meta={['KPMG client project, NDA', 'Wealth management, phone and desktop web']}
      prototype={PROTOTYPE}
      theme={{ '--q-metric': '#F1F0FD', '--cs-next': '#4B40C4', '--cs-next-hover': '#3D33A3' } as CSSProperties}
      hero={
        <div className="lt-hero wl-hero">
          <img src={`${BASE}/desk-home.webp`} width={1440} height={900} alt={ALT['desk-home']} />
          <img src={`${BASE}/home.webp`} width={780} height={1688} alt={ALT['home']} />
        </div>
      }
      role="Product designer at KPMG on a client project for an Indian car maker, under NDA, with the visuals rebuilt for this portfolio: references, flows, both modes of the UI, the component kit in Figma and the coded prototype with a guided tour. Names and amounts are demo data."
      v10={{ p: P, heroLabel: 'Wealth platform',
        tools: [{ logo: 'figma', label: 'Figma' }, { label: 'Mobbin' }, { logo: 'claude', label: 'Claude Code' }],
        icons: { glance: 'chart', targets: 'target', demo: 'play', compromises: 'alert', next: 'test' } }}
      glance={{ summary: 'The scope of the prototype.', bento: (
        <ProblemV13 p={P} cards={[
          { icon: 'layers', label: 'Modes', value: '2', unit: 'from one kit', on: 2, foot: 'A customer app and an agent desk' },
          { icon: 'window', label: 'Screens', value: '7', unit: 'in two modes', on: 7, foot: 'Four on the phone, three on the desk' },
          { icon: 'check', label: 'Taps to approve', value: '2', unit: 'from the home', on: 2, foot: 'Review, then Approve' },
          { icon: 'route', label: 'Guided tour', value: '17', unit: 'steps', on: 17, foot: 'Nine on the phone, eight on the desk' },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'The aim is a customer who says yes because they understood, and an agent who gets that answer without chasing. These are the targets to measure with real customers and agents.',
        targets: (
          <ResultsV05 p={P} pill="Target" cards={[
            { icon: 'check', label: 'Approve from the home', value: '2', unit: 'taps to a decision', viz: R05.path('home', 'check', '2 taps') },
            { icon: 'users', label: 'Who needs action', value: '1', unit: 'screen for the whole book', viz: R05.path('users', 'flag', '1 screen') },
          ]} />
        ),
        demo: 'The prototype runs both sides: Anil’s home, portfolio, proposal and goals on the phone, and Kavya’s home, clients and proposal builder on the desk. A 17-step guided tour walks through both.',
        compromises: 'What is real in the prototype, and what is not yet.',
        figures: {
          demo: (
            <TimelineV11 p={P} cta={{ href: PROTOTYPE, text: 'Try the live prototype' }} cols={[
              { icon: 'bell', label: 'Step 1', title: 'Kavya’s proposal waits', image: shot('home-proposal') },
              { icon: 'pie', label: 'Step 2', title: 'Anil reads what changes', image: shot('review') },
              { icon: 'check', label: 'Step 3', title: 'He approves', image: shot('review-approve') },
              { icon: 'target', label: 'Step 4', title: 'His goal stays in view', image: shot('goals') },
            ]} />
          ),
          compromises: (
            <LimitsV01 p={P} icon="alert" title="Read with care" small="The client stays private under NDA, so the content is demo content." meterLabel="Stand-ins" rows={[
              { icon: 'users', title: 'Demo people and money', text: 'Anil, Kavya, the 48 clients, the funds and every amount are demo data.', pill: { icon: 'edit', text: 'NDA', tone: 'muted' } },
              { icon: 'link', title: 'Two sides, not connected', text: 'Approving on the phone does not update Kavya’s desk; each side is its own page.', pill: { icon: 'loop', text: 'Simulated', tone: 'warn' } },
              { icon: 'chart', title: 'A fixed projection', text: 'The goals slider uses a fixed 8% a year return, not a real model.', pill: { icon: 'loop', text: 'Simplified', tone: 'warn' } },
              { icon: 'sliders', title: 'Left out', text: 'Documents, statements, sign-up and payments are not part of this prototype.', pill: { icon: 'minus', text: 'Not built', tone: 'ac' } },
            ]} />
          ),
          next: (
            <LimitsV06 p={P} last="Real customers and agents" tests={[
              { icon: 'check', title: 'Read before you approve', text: 'Ask five customers aged 50 to 60 to answer a proposal, then ask what moves and what it costs.' },
              { icon: 'type', title: 'Their own phones', text: 'Check the 12 and 14 px text and 44 px buttons on the phones they really use, with their own text size settings.' },
              { icon: 'users', title: 'A morning on the desk', text: 'Give three agents the desk and their to-dos, and time how long it takes to find who needs action.' },
            ]} />
          ),
        },
        next: 'Three tests, in order, for the next round with the client.',
      }}
    />
  )
}
