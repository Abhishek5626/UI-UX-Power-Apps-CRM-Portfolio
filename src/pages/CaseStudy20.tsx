/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/.
 * Picked to differ from Agent Control Room (CS18) and Clinic Copilot (CS19) wherever a kept variant fits the content.
 *   Overview            · At a glance                       -> results-06     ResultsV06
 *   Letter              · Priya's week, folded into one     -> problem-06     ProblemV06
 *                       · How it is meant to feel           -> text only
 *   Market review       · Reference, then the result        -> inspiration-09 InspirationV09 (one pair at a time, switch above)
 *   Operating review    · The screens (one block)           -> screens-02     ScreensV02 (reused from ACR, screenshots instead of clips)
 *                       · Verification                      -> timeline-04    TimelineV04 (reused from CC, a step per bar)
 *   Notes               · Eight notes                       -> decisions-02   DecisionsV02 (reused from CC, pins from keel-boxes.json)
 *   Risk management     · Try it on a real payment          -> PaymentRisk, live, in the variants' white card (SystemLive)
 *                       · Risk factors (one block)          -> limits-08      LimitsV08
 *   Appendix            · Colour and type (one block)       -> system-06      SystemV06
 *   Outlook             · Targets                           -> results-01     ResultsV01
 *                       · Demo                              -> timeline-11    TimelineV11
 *                       · Challenges and compromises        -> limits-01      LimitsV01
 *                       · What I would test next            -> limits-06      LimitsV06
 *   Shell (v10 prop): opening-10, headings-05, prev/next cards, as CS18.
 */
import type { CSSProperties } from 'react'
import { ConceptStudy, type Section } from './ConceptStudy.tsx'
import { BOXES, KEEL_ROWS, PaymentRisk, PILE, SHAPES, SPACE, TILES, TYPE, type Note, type Ref, type RiskFactor, type Screen } from '../components/keel-kit/KeelKit.tsx'
import { ResultsV01, ResultsV06 } from '../components/variants/Results.tsx'
import { ProblemV06 } from '../components/variants/Problem.tsx'
import { InspirationV09 } from '../components/variants/Inspiration.tsx'
import { ScreensV02 } from '../components/variants/Screens.tsx'
import { TimelineV04, TimelineV11 } from '../components/variants/Timeline.tsx'
import { DecisionsV02, type Pin } from '../components/variants/Decisions.tsx'
import { SystemLive, SystemV06 } from '../components/variants/System.tsx'
import { LimitsV01, LimitsV06, LimitsV08 } from '../components/variants/Limits.tsx'

/** Keel (LedgerPath): freelance client project under NDA, written up like the company's annual report (letter, market review,
 *  operating review, notes, risk management, appendix, outlook). No review-round quotes. Source: portfolio-outreach/p3-prototype. */
// shortcut: not deployed yet; this is the planned address, deploy before the page is published.
const PROTOTYPE = 'https://keel-hub.vercel.app'
const BASE = '/case-study-20'
const P = 'keel'
const AUTO = ['auto']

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

const img = (name: string, alt: string) => ({ src: `${BASE}/${name}.webp`, alt })
const boxOf = (screen: string, n: number) => BOXES[screen]?.find((b) => b.n === n)
const TAB: Record<string, string> = { ...Object.fromEntries(SCREENS.map((x) => [x.key, x.tab])), 'verify-5': 'Verification' }
const noteOf = (screen: string, n: number) => NOTES.find((x) => x.screen === screen && x.n === n)
const lower = (t: string) => t.charAt(0).toLowerCase() + t.slice(1)
const KIT_ICON: Record<string, string> = { 'building-bank': 'bank', 'file-text': 'doc', mail: 'mail', coins: 'coins', wallet: 'wallet', 'shield-check': 'shield', lock: 'lock' }

const REF_ICONS = ['inbox', 'chart', 'wallet', 'sun', 'route', 'bars', 'pie', 'list', 'send', 'shield', 'line', 'receipt']
const PAIRS = REFS.map((r, k) => ({
  app: r.app, icon: REF_ICONS[k], idea: r.idea, box: boxOf(r.screen, r.n),
  ref: img(`refs/${r.img}`, `${r.app} reference screen, from Mobbin`),
  result: img(r.screen, `What it became in Keel: ${r.idea}`),
  became: noteOf(r.screen, r.n) ? `${TAB[r.screen]} · ${noteOf(r.screen, r.n)!.title}` : TAB[r.screen],
}))

const SCREEN_ICON: Record<string, string> = { home: 'wallet', risk: 'shield', send: 'send', debt: 'coins', accounts: 'receipt' }
const STEP_ICONS = ['building', 'doc', 'pin', 'users', 'user', 'image', 'bank', 'sliders', 'checklist', 'send']

// Pins for the notes: one per note, on the left edge of its part at mid-height, numbered per screen.
const NOTE_ICON: Record<string, string> = { 'home-1': 'chart', 'home-2': 'inbox', 'home-3': 'sun', 'home-4': 'wallet', 'home-5': 'layout', 'risk-10': 'list', 'send-13': 'send', 'debt-17': 'line' }
const NOTE_SCREENS = [...new Set(NOTES.map((x) => x.screen))].map((key) => ({
  label: TAB[key], win: `Keel · ${TAB[key]}`, image: img(key, SCREENS.find((x) => x.key === key)!.alt),
  pins: NOTES.filter((x) => x.screen === key).map((x, k): Pin => {
    const b = boxOf(key, x.n)!, ref = REFS.find((r) => r.screen === key && r.n === x.n)
    return { n: k + 1, x: b.x + 1.2, y: b.y + b.h / 2, icon: NOTE_ICON[`${key}-${x.n}`] ?? 'pin', title: x.title, text: x.text, from: `${x.from}, instead of ${lower(x.instead)}`,
      ref: ref ? { src: `${BASE}/refs/${ref.img}.webp`, alt: `${ref.app} reference screen, from Mobbin` } : undefined }
  }),
}))

const RISK_ICON: Record<string, string> = { R1: 'inbox', R2: 'lock', R3: 'checklist', R4: 'line' }
const chapters = [
  { name: 'Overview', detail: 'Money in four places, one risky email', id: 'kl-overview' },
  { name: 'Letter from the designer', detail: 'Who Keel is for, and why', id: 'kl-letter' },
  { name: 'Market review', detail: 'Twelve references, and what each gave', id: 'kl-market' },
  { name: 'Operating review', detail: 'The screens, and the nine steps', id: 'kl-operating' },
  { name: 'Notes to the design', detail: 'Eight decisions, explained', id: 'kl-notes' },
  { name: 'Risk management', detail: 'A payment that reacts to its risk', id: 'kl-risk' },
  { name: 'Appendix', detail: 'Design tokens', id: 'kl-appendix' },
  { name: 'Outlook', detail: 'Targets and next tests', id: 'kl-outlook' },
]

const sections: Section[] = [
  {
    id: 'kl-letter',
    label: 'Letter',
    title: 'To the people who run the money',
    lead: 'Harbor Components makes parts and employs 24 people. Its finance team is one person, Priya Nair, who also does everything else. Her money sits in four accounts at three banks, each bank wants its own verification, and one email a week can send a payment to the wrong account.',
    blocks: [
      { title: 'Priya’s week, folded into one screen', icon: 'layers', text: 'Four accounts at three banks, a verification form from each bank, a debt spreadsheet, and the riskiest email of the week: a supplier saying their bank details have changed. Keel answers all of it in one place, and holds money to a changed account until a person checks it.', ratios: AUTO, figure: (
        <ProblemV06 p={P} win="Keel · Harbor Components"
          pile={PILE.map((x) => ({ icon: KIT_ICON[x.i], title: x.t, small: x.s, warn: x.warn }))}
          rows={KEEL_ROWS.map(([i, t, sm, w]) => ({ icon: KIT_ICON[i], title: t, small: sm, warn: w }))} />
      ) },
      { title: 'How it is meant to feel', icon: 'smile', text: 'Quiet. A white page, warm cards, one bright card per screen for good news, and colour only where a decision is waiting. Every screen leads with one number, and every number has a sentence next to it.', ratios: [] },
    ],
  },
  {
    id: 'kl-market',
    label: 'Market review',
    title: 'What I benchmarked, and what I kept',
    lead: 'Before designing each screen I laid Mobbin references out on a board in Figma and picked from it. Each pick gave Keel one idea, redrawn in Keel’s own type, colour and corners.',
    blocks: [
      { title: 'Reference, then the result', icon: 'images', text: 'Pick a reference to see the screen it came from beside the part of Keel it became.', ratios: AUTO, figure: <InspirationV09 p={P} product="Keel" label="Twelve references" pairs={PAIRS} /> },
    ],
  },
  {
    id: 'kl-operating',
    label: 'Operating review',
    title: 'Five screens, one question each',
    lead: 'Each screen answers one question Priya has. These are the real screens of the coded prototype.',
    blocks: [
      // screens-02 carries the five screens, their questions and answers, so it is this block's only part.
      { title: '', text: '', ratios: AUTO, figure: (
        <ScreensV02 p={P} icon="window" title="The screens" small="Home, Risk review, Send, Debt and loans, and Transactions." win="Keel"
          steps={SCREENS.map((x) => ({ icon: SCREEN_ICON[x.key], title: x.tab, text: x.q, caption: x.a, image: img(x.key, x.alt) }))} />
      ) },
      { title: 'Verification, once for every bank', icon: 'shield', text: 'Nine short steps with a trail that shows what is done and what is left. Answers save as you go, and nothing reaches the banks until the last step. Step through it.', ratios: AUTO, figure: (
        <TimelineV04 p={P} win="Keel · Verification" when={(t) => `Step ${t}`}
          moments={STEPS.map((t, j) => ({ t: String(j + 1), icon: STEP_ICONS[j], title: t, image: img(`verify-${j + 1}`, `Keel verification: ${t}`) }))} />
      ) },
    ],
  },
  {
    id: 'kl-notes',
    label: 'Notes',
    title: 'Notes to the design',
    lead: 'Like the notes to a set of accounts: each one explains a single line in the product, where it came from, and what it replaced.',
    blocks: [
      { title: 'Eight notes', icon: 'note', text: 'Pick a screen, then a numbered part, to read the note that explains it.', ratios: AUTO, figure: <DecisionsV02 p={P} screens={NOTE_SCREENS} /> },
    ],
  },
  {
    id: 'kl-risk',
    label: 'Risk management',
    title: 'Holding a payment when bank details change',
    lead: 'Every payment gets a risk score from 0 to 5. The score decides what Keel does, and Priya always sees why.',
    blocks: [
      { title: 'Try it on a real payment', icon: 'sliders', text: 'Drag the score or pick a case. Low scores send as normal, middle scores send but ask Priya to look, and high scores hold the payment until someone checks.', ratios: AUTO, figure: <SystemLive p={P}><PaymentRisk /></SystemLive> },
      // limits-08 carries the risk factors and their guards in its two headings, so it is this block's only part.
      { title: '', text: '', ratios: AUTO, figure: (
        <LimitsV08 p={P}
          left={{ icon: 'alert', title: 'Risk factors', small: 'Where the design itself could fail', rows: RISKS.map((r) => ({ icon: RISK_ICON[r.id], label: `${r.id} · ${r.high ? 'High' : 'Medium'}`, title: r.risk, text: r.why })) }}
          right={{ icon: 'shield', title: 'The guard in Keel', small: 'The part of Keel that guards against it', rows: RISKS.map((r) => ({ icon: 'shield', label: r.id, title: TAB[r.screen], text: r.guard })) }} />
      ) },
    ],
  },
  {
    id: 'kl-appendix',
    label: 'Appendix',
    title: 'Design tokens',
    lead: 'The prototype reads every colour from one set of tokens. These are the same values, copied from its stylesheet.',
    // system-06 carries the block's title and words in its own head, so it is the chapter's only block.
    blocks: [{ title: '', text: '', ratios: AUTO, figure: (
      <SystemV06 p={P} title="Colour and type"
        small="Warm surfaces, deep green ink, one green for action and one amber for warnings. Geist for everything with a number in it; a serif only for words on the bright card."
        colours={TILES.map(([name, hex, use]) => ({ name, hex, use }))}
        type={TYPE.map(([name, size, line, weight, serif]) => ({ name, size, line, weight, family: serif ? 'Instrument Serif' : 'Geist', ac: serif }))}
        shapes={SHAPES.map(([name, px, use]) => ({ name, px, use }))} space={SPACE} spaceNote="Spacing · gaps inside and between cards" />
    ) }],
  },
]

export function CaseStudy20() {
  return (
    <ConceptStudy
      title="Keel"
      summary="A one-person finance team juggles four bank accounts, a verification form per bank, and emails saying a supplier’s bank details changed. Keel puts the money in one place, verifies the business once for every bank, and holds any payment to changed details until a person checks it."
      meta={['Freelance client project, NDA', '2025–2026, fintech']}
      prototype={PROTOTYPE}
      theme={{ '--q-metric': '#DDF4E8', '--cs-next': '#0B8752', '--cs-next-hover': '#09683F' } as CSSProperties}
      hero={<img className="cs-media ac-shot" src={`${BASE}/home.webp`} width={2000} height={1539} alt="Keel Home: total cash, what needs Priya today, the tax reserve and the accounts wallet" />}
      role="Solo product designer on a freelance client project under NDA, with the visuals rebuilt for this portfolio: references, flows, UI, the design tokens and the coded prototype with a guided tour. Tools: Mobbin, Figma, Claude Code and a capture script that measures the prototype for this case study."
      v10={{ p: P, heroLabel: 'Keel · Home', tools: [{ logo: 'figma', label: 'Figma' }, { label: 'Mobbin' }, { logo: 'claude', label: 'Claude Code' }],
        icons: { glance: 'chart', targets: 'target', demo: 'play', compromises: 'alert', next: 'test' } }}
      glance={{ summary: 'The year in four figures.', bento: (
        <ResultsV06 p={P} items={[
          { icon: 'mobile', label: 'Screens in the prototype', value: '6' },
          { icon: 'checklist', label: 'Steps to verify once, for every bank', value: '9' },
          { icon: 'note', label: 'Design decisions, as notes', value: '8' },
          { icon: 'shield', label: 'Design risks, each with a guard', value: String(RISKS.length) },
        ]} />
      ) }}
      chapters={chapters}
      sections={sections}
      outcome={{
        lead: 'Priya sees all her money in one number, verifies the business once, and no payment goes to changed bank details without a person checking.',
        targets: (
          <ResultsV01 p={P} cta={{ href: PROTOTYPE, text: 'Try the live prototype' }}
            main={{ icon: 'shield', title: 'Finish verification in one sitting', value: 80, unit: '%', howLabel: 'How we would check it', how: 'Time five owners from step 1 to submit, with no help.' }}
            side={[
              { icon: 'clock', label: 'Held payments decided before the 4 PM cut-off', value: '100', unit: '% · target', how: 'Count held payments approved or rejected before cut-off.', viz: 'bar' },
              { icon: 'lock', label: 'Payments sent to new bank details nobody checked', value: '0', unit: 'target', how: 'Plant changed details and see if any payment gets through.', viz: 'ticks' },
            ]} />
        ),
        demo: 'The prototype runs all six screens: open the paused wire from Home, check it on Risk review, step through all nine verification steps, and send a payment. A guided tour walks through it.',
        compromises: 'Three limits to keep in mind when reading this report.',
        figures: {
          demo: (
            <TimelineV11 p={P} cta={{ href: PROTOTYPE, text: 'Try the live prototype' }} cols={[
              { icon: 'lock', label: 'Step 1', title: 'Open the paused wire', image: img('home', SCREENS[0].alt) },
              { icon: 'shield', label: 'Step 2', title: 'Check it on Risk review', image: img('risk', SCREENS[1].alt) },
              { icon: 'checklist', label: 'Step 3', title: 'Verify the company once', image: img('verify-5', `Keel verification: ${STEPS[4]}`) },
              { icon: 'send', label: 'Step 4', title: 'Send a payment', image: img('send', SCREENS[2].alt) },
            ]} />
          ),
          compromises: (
            <LimitsV01 p={P} icon="alert" title="Read with care" small="The client stays private under NDA, so three things in this version are stand-ins." meterLabel="Stand-ins" rows={[
              { icon: 'building', title: 'Client renamed', text: 'Harbor Components, its people and every figure stand in for the client under NDA.', pill: { icon: 'edit', text: 'NDA', tone: 'muted' } },
              { icon: 'target', title: 'Designed scores', text: 'The risk scores are designed values, not produced by a real model.', pill: { icon: 'palette', text: 'Designed', tone: 'ac' } },
              { icon: 'bank', title: 'No bank connections', text: 'Connecting banks and sending money are simulated.', pill: { icon: 'loop', text: 'Simulated', tone: 'warn' } },
            ]} />
          ),
          next: (
            <LimitsV06 p={P} last="A real business" tests={[
              { icon: 'users', title: 'Owners, not designers', text: 'Watch five small-business owners verify their company, and time each step.' },
              { icon: 'mail', title: 'A planted fake', text: 'Plant a changed-bank-details email and see whether owners follow the check steps.' },
              { icon: 'home', title: 'Month-end from Home', text: 'Ask owners where last month’s money went, and see if Home answers it.' },
            ]} />
          ),
        },
        next: 'Three tests, in order, for the next round with the client.',
      }}
    />
  )
}
