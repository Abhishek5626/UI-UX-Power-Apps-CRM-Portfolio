import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { Changes, Cover, DemoPath, KeyFigures, Limits, Notes, PaymentRisk, Pile, References, RiskFactors, Screens, Targets, Tests, Tokens, Verification, type Change, type Note, type Ref, type RiskFactor, type Screen } from '../components/keel-kit/KeelKit.tsx'

/** Keel: a labelled concept, written up like the company's annual report (letter, market review, operating review,
 *  notes, risk management, statement of changes, appendix, outlook). Source: portfolio-outreach/p3-prototype. */
// shortcut: not deployed yet; this is the planned address, deploy before the page is published.
const PROTOTYPE = 'https://keel-hub.vercel.app'

const STEPS = ['Business type', 'Company details', 'Business address', 'Owners and directors', 'Your personal details', 'Photo of your ID', 'Connect your banks', 'How you use Keel', 'Review and submit', 'Sent to your banks']

const REFS: Ref[] = [
  { img: 'expensify', app: 'Expensify', idea: 'A white page with warm coloured cards, and to-dos that each have one clear button.', screen: 'home', n: 2 },
  { img: 'mercury', app: 'Mercury', idea: 'Calm type and one big balance with a soft chart, range switcher inside the card.', screen: 'home', n: 1 },
  { img: 'wise', app: 'Wise', idea: 'Round, friendly corners, and accounts held together like cards in a wallet.', screen: 'home', n: 4 },
  { img: 'origin', app: 'Origin', idea: 'One soft, bright card per screen for good news.', screen: 'home', n: 3 },
  { img: 'stripe', app: 'Stripe', idea: 'A detailed trail with sub-steps beside one calm form.', screen: 'verify-5', n: 11 },
  { img: 'whop', app: 'Whop', idea: 'Risk scores on a red-to-green scale, with what moves each score.', screen: 'risk', n: 7 },
  { img: 'google-ads', app: 'Google Ads', idea: 'A half ring of progress beside task cards with one action each.', screen: 'risk', n: 6 },
  { img: 'vanta', app: 'Vanta', idea: 'Numbered how-to-fix steps that end in a decision.', screen: 'risk', n: 10 },
  { img: 'uniswap', app: 'Uniswap', idea: 'A huge centred amount, with from and to stacked as soft cards.', screen: 'send', n: 13 },
  { img: 'stripe-radar', app: 'Stripe Radar', idea: 'Every protection on a payment listed, with whether it is on.', screen: 'send', n: 15 },
  { img: 'copilot', app: 'Copilot Money', idea: 'What you own against what you owe, as two lines over time.', screen: 'debt', n: 17 },
  { img: 'mercury-list', app: 'Mercury', idea: 'Transactions as quiet rows, with filters above and totals on top.', screen: 'accounts', n: 22 },
]

const SCREENS: Screen[] = [
  { key: 'home', tab: 'Home', q: 'How much do we have, and what needs me?', a: 'Total cash across four accounts, the three decisions waiting today, the tax reserve and the accounts wallet. Cash flow and bills sit underneath.', alt: 'Keel Home: total cash, Needs you, the tax reserve card and the accounts wallet' },
  { key: 'risk', tab: 'Risk review', q: 'Is this payment safe?', a: 'A half ring of safety tasks, two risk scores on a scale, the moves that changed them, and for the paused wire, what happened and exactly how to check it.', alt: 'Risk review: safety tasks, risk scores, recent moves, activity and how to check the paused wire' },
  { key: 'send', tab: 'Send', q: 'Is this the right amount, to the right people?', a: 'The amount fills the card, from and to stack under it, and the risk check reads in words before Send. Underneath, the protections that run on every payment.', alt: 'Send: $12,480 to Delmar Co, the risk check, Send again, and the payment protections' },
  { key: 'debt', tab: 'Debt and loans', q: 'Are we getting better?', a: 'What the business owns against what it owes, the debt-free date, each loan with how much is paid, and ideas that need Priya’s OK to run.', alt: 'Debt and loans: own vs owe, debt-free by August 2029, loans and cards, and three ideas' },
  { key: 'accounts', tab: 'Transactions', q: 'Where did the money go?', a: 'Every transaction as a soft row, money in in green and the paused wire in peach, with one bar for where the month’s money went.', alt: 'Transactions: filters, totals, ten rows including the paused wire, and a spending bar' },
]

const NOTES: Note[] = [
  { screen: 'home', n: 1, title: 'One balance for four accounts', text: 'The first question every morning is “how much do we have?”. One number answers it, and small raised cents let the dollars read first.', from: 'Mercury', instead: 'A row of balance cards, one per bank', alt: 'Total cash: $482,310.55 across four accounts' },
  { screen: 'home', n: 2, title: 'Only what needs a person', text: 'A feed of alerts trains people to ignore it. Needs you holds decisions only, sorted by deadline, and only the urgent one is coloured.', from: 'Expensify', instead: 'A notification feed', alt: 'Needs you: the paused wire, the unfinished verification and an overdue invoice' },
  { screen: 'home', n: 3, title: 'One bright card per screen', text: 'Good news gets a voice too. Each screen has a single soft, bright card, and the serif is used there for words only, never for numbers.', from: 'Origin', instead: '3D coins on a green gradient', alt: 'The bright card: Q4 tax is already covered' },
  { screen: 'home', n: 4, title: 'Accounts in a wallet', text: 'A familiar object: coloured cards peek out of a pocket, and a 2 × 2 grid fits four accounts without scrolling.', from: 'Wise', instead: 'A plain accounts table', alt: 'The accounts wallet with four accounts in a 2 by 2 grid' },
  { screen: 'home', n: 5, title: 'Actions are tabs, on the left', text: 'Send, Transfer, Deposit and Request are places you go, so they sit above the cards on the left as outlined tabs, away from where primary buttons live.', from: 'Mercury', instead: 'Action buttons on the right', alt: 'Outlined tabs: Overview, Send, Transfer, Deposit, Request' },
  { screen: 'risk', n: 10, title: 'Steps that say exactly what to do', text: 'Calling a number you already have is the standard defence against a fake change of bank details. The steps spell it out, then offer Approve or Reject.', from: 'Vanta', instead: 'A “Learn more” link', alt: 'How to check it: four numbered steps, then Reject or Approve the wire' },
  { screen: 'send', n: 13, title: 'The amount is the screen', text: 'The one number you must get right is the biggest thing on the page, with where it comes from and where it goes stacked under it.', from: 'Uniswap', instead: 'A form with an amount field', alt: 'You are sending $12,480.00, arriving tomorrow' },
  { screen: 'debt', n: 17, title: 'What you own vs what you owe', text: 'Two lines, solid up to today and dotted for the forecast, answer “are we getting better?” without promising anything.', from: 'Copilot Money', instead: 'A donut chart of debt by type', alt: 'Own $482,310 and owe $214,600, as two lines with dotted forecasts' },
]

const RISKS: RiskFactor[] = [
  { id: 'R1', high: true, risk: 'Approving on autopilot', why: 'If every item looks urgent, nothing is.', guard: 'Needs you holds decisions only, and only the most urgent one is coloured.', screen: 'home', n: 2 },
  { id: 'R2', high: true, risk: 'A fake change of bank details', why: 'A common way business payments are stolen.', guard: 'The payment is held, and the steps say to call a number already on file.', screen: 'risk', n: 10 },
  { id: 'R3', risk: 'Verification abandoned halfway', why: 'Long forms lose people.', guard: 'Nine short steps, a trail with time left, and answers saved as you go.', screen: 'verify-5', n: 11 },
  { id: 'R4', risk: 'A forecast read as a promise', why: '“Debt-free by 2029” can sound certain.', guard: 'Forecast lines are dotted, and ideas need the owner’s OK to run.', screen: 'debt', n: 17 },
]

const CHANGES: Change[] = [
  { tag: 'Colour', icon: 'palette', phase: 'The look', before: 'r1', full: true, said: 'I don’t like the colour combination. It’s about money, the person should feel good using it. The current colours are muted and look sad.', did: 'A new look from fresh Mobbin references: a calmer, brighter green on warm cards.', screen: 'home', n: 0 },
  { tag: 'White page', icon: 'layout', phase: 'The look', before: 'r2', full: true, said: 'The bg is white and the cards are coloured, I want it like that. The artefact looks AI generated and the gradient looks trashy.', did: 'White page with coloured cards, from Expensify. The 3D coins and the hero gradient were dropped.', screen: 'home', n: 2 },
  { tag: 'Tabs', icon: 'tabs', phase: 'Structure', before: 'r3', said: 'Send, Transfer, Deposit are not being seen as sub-tabs, they are seen as buttons.', did: 'They moved above the cards on the left, where tabs belong, away from the primary-button spot.', screen: 'home', n: 5 },
  { tag: 'Filters', icon: 'filter', phase: 'Structure', before: 'r4', said: 'Place the year switcher inside the card, and add some filters in the top right corner.', did: 'The range switcher moved into the chart card, and each card got a filter top right.', screen: 'home', n: 1 },
  { tag: 'Wallet', icon: 'wallet', phase: 'Detail', before: 'r5', said: 'See Wise’s design, I want it to be exactly the same.', did: 'The accounts card was rebuilt as a wallet, with coloured cards peeking out of a pocket.', screen: 'home', n: 4 },
  { tag: 'Gradient', icon: 'sparkles', phase: 'Detail', before: 'r6', said: 'I need badges like tabs with strokes, and a very nice looking gradient.', did: 'Tabs became outlined pills, and the tax card a soft mesh gradient.', screen: 'home', n: 3 },
  { tag: 'Full flows', icon: 'route', phase: 'Full flows', before: 'r7', said: 'I need the full flow of the verification. The part below feels empty.', did: 'All nine verification steps were built, and Risk, Send, Debt and Transactions each got a lower section.', screen: 'risk', n: 9 },
]

const chapters = [
  { name: 'Overview', detail: 'The year at a glance', id: 'kl-overview' },
  { name: 'Letter from the designer', detail: 'Who Keel is for, and why', id: 'kl-letter' },
  { name: 'Market review', detail: 'Twelve references, and what each gave', id: 'kl-market' },
  { name: 'Operating review', detail: 'The screens, and the nine steps', id: 'kl-operating' },
  { name: 'Notes to the design', detail: 'Eight decisions, explained', id: 'kl-notes' },
  { name: 'Risk management', detail: 'A payment that reacts to its risk', id: 'kl-risk' },
  { name: 'Statement of changes', detail: 'Seven rounds of review', id: 'kl-changes' },
  { name: 'Appendix', detail: 'Design tokens', id: 'kl-appendix' },
  { name: 'Outlook', detail: 'Targets for a pilot', id: 'kl-outlook' },
]

const sections: Section[] = [
  {
    id: 'kl-letter',
    label: 'Letter',
    title: 'To the people who run the money',
    lead: 'Harbor Components makes parts and employs 24 people. Its finance team is one person, Priya Nair, who also does everything else.',
    blocks: [
      { title: 'Priya’s week, folded into one screen', text: 'Four accounts at three banks, a verification form from each bank, a debt spreadsheet, and the riskiest email of the week: a supplier saying their bank details have changed. Keel answers all of it in one place, and holds money to a changed account until a person checks it.', ratios: ['auto'], figure: <Pile /> },
      { title: 'How it is meant to feel', text: 'Quiet. A white page, warm cards, one bright card per screen for good news, and colour only where a decision is waiting. Every screen leads with one number, and every number has a sentence next to it.', ratios: [] },
    ],
  },
  {
    id: 'kl-market',
    label: 'Market review',
    title: 'What I benchmarked, and what I kept',
    lead: 'Before designing each screen I laid Mobbin references out on a board in Figma and picked from it. Each pick gave Keel one idea, redrawn in Keel’s own type, colour and corners.',
    blocks: [
      { title: 'Reference, then the result', text: 'Pick a reference to see the screen it came from beside the part of Keel it became.', ratios: ['auto'], figure: <References items={REFS} /> },
    ],
  },
  {
    id: 'kl-operating',
    label: 'Operating review',
    title: 'Five screens, one question each',
    lead: 'Each screen answers one question Priya has. These are the real screens of the coded prototype: hover a screen to scroll it.',
    blocks: [
      { title: 'The screens', text: 'Home, Risk review, Send, Debt and loans, and Transactions.', ratios: ['auto'], figure: <Screens items={SCREENS} /> },
      { title: 'Verification, once for every bank', text: 'Nine short steps with a trail that shows what is done and what is left. Answers save as you go, and nothing reaches the banks until the last step. Step through it.', ratios: ['auto'], figure: <Verification steps={STEPS} /> },
    ],
  },
  {
    id: 'kl-notes',
    label: 'Notes',
    title: 'Notes to the design',
    lead: 'Like the notes to a set of accounts: each one explains a single line in the product, where it came from, and what it replaced.',
    blocks: [
      { title: 'Eight notes', text: 'Pick a note and the screen flies to the part it explains.', ratios: ['auto'], figure: <Notes items={NOTES} /> },
    ],
  },
  {
    id: 'kl-risk',
    label: 'Risk management',
    title: 'Holding a payment when bank details change',
    lead: 'Every payment gets a risk score from 0 to 5. The score decides what Keel does, and Priya always sees why.',
    blocks: [
      { title: 'Try it on a real payment', text: 'Drag the score or pick a case. Low scores send as normal, middle scores send but ask Priya to look, and high scores hold the payment until someone checks.', ratios: ['auto'], figure: <PaymentRisk /> },
      { title: 'Risk factors', text: 'Where the design itself could fail, and the part of Keel that guards against it.', ratios: ['auto'], figure: <RiskFactors items={RISKS} /> },
    ],
  },
  {
    id: 'kl-changes',
    label: 'Changes',
    title: 'Statement of changes',
    lead: 'Every review round that changed the design: the feedback in the reviewer’s words, and the part of Keel it produced.',
    blocks: [
      { title: 'Seven rounds', text: 'From a muted first look to a white page with coloured cards, real tabs, a wallet and full flows.', ratios: ['auto'], figure: <Changes items={CHANGES} /> },
    ],
  },
  {
    id: 'kl-appendix',
    label: 'Appendix',
    title: 'Design tokens',
    lead: 'The prototype reads every colour from one set of tokens. These are the same values, copied from its stylesheet.',
    blocks: [
      { title: 'Colour and type', text: 'Warm surfaces, deep green ink, one green for action and one amber for warnings. Geist for everything with a number in it; a serif only for words on the bright card.', ratios: ['auto'], figure: (
        <Tokens />
      ) },
    ],
  },
]

export function CaseStudy20() {
  return (
    <ConceptStudy
      title="Keel"
      summary="A money and compliance hub for a 24-person manufacturer: four bank accounts in one place, one verification for every bank, and a second look before money moves."
      meta={['Product design concept', '2026, fintech']}
      prototype={PROTOTYPE}
      theme={{ '--q-metric': '#DDF4E8' } as CSSProperties}
      hero={<Cover rows={[['Company', 'Harbor Components'], ['People', '24'], ['Bank accounts', '4 at 3 banks'], ['Status', 'Concept · live prototype']]} />}
      role="Solo product designer on a self-initiated concept: references, flows, UI, the design tokens and the coded prototype with a guided tour. Tools: Mobbin, Figma, Claude Code and a capture script that measures the prototype for this case study."
      glance={{ summary: 'The year in four figures.', bento: (
        <KeyFigures items={[
          { v: '6', k: 'screens in the prototype' },
          { v: '9', k: 'steps to verify once, for every bank' },
          { v: '8', k: 'design decisions, as notes' },
          { v: '7', k: 'rounds of review' },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'Priya sees all her money in one number, verifies the business once, and no payment goes to changed bank details without a person checking.',
        targets: (
          <Targets items={[
            { v: 80, unit: '%', k: 'finish verification in one sitting', how: 'Time five owners from step 1 to submit, with no help.', icon: 'shield-check' },
            { v: 100, unit: '%', k: 'of held payments decided before the 4 PM cut-off', how: 'Count held payments approved or rejected before cut-off.', icon: 'calendar-event' },
            { v: 0, unit: '', k: 'payments sent to new bank details nobody checked', how: 'Plant changed details and see if any payment gets through.', icon: 'lock' },
          ]} />
        ),
        demo: 'The prototype runs all six screens: open the paused wire from Home, check it on Risk review, step through all nine verification steps, and send a payment. A guided tour walks through it.',
        compromises: 'Three limits to keep in mind when reading this report.',
        figures: {
          demo: <DemoPath steps={[
            { screen: 'home', t: 'Open the paused wire' },
            { screen: 'risk', t: 'Check it on Risk review' },
            { screen: 'verify-5', t: 'Verify the company once' },
            { screen: 'send', t: 'Send a payment' },
          ]} />,
          compromises: <Limits lead="A concept, built to be tested. Three things in it are not real yet." items={[
            { icon: 'user', tag: 'Invented', t: 'No real company', p: 'Harbor Components, its people and every figure are invented for the demo.' },
            { icon: 'alert-triangle', tag: 'Designed', t: 'Designed scores', p: 'The risk scores are designed values, not produced by a real model.' },
            { icon: 'building-bank', tag: 'Simulated', t: 'No bank connections', p: 'Connecting banks and sending money are simulated.' },
          ]} />,
          next: <Tests items={[
            ['Owners, not designers', 'Watch five small-business owners verify their company, and time each step.'],
            ['A planted fake', 'Plant a changed-bank-details email and see whether owners follow the check steps.'],
            ['Month-end from Home', 'Ask owners where last month’s money went, and see if Home answers it.'],
          ]} />,
        },
        next: 'Three tests, in order, before Keel goes near a real business.',
      }}
    />
  )
}
