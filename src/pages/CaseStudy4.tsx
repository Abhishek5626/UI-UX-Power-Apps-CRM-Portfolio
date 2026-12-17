/*
 * Variant map: round-10 kept variants (taste/rounds/round-10), as components in src/components/variants/.
 * The seven sub-pages (CaseStudy4Research … Vision) were tabs of this page; each now exports one ConceptStudy section.
 *   Situation  · At a glance (north star)        -> problem-04     ProblemV04 (statement, three fact panels, no picture)
 *              · The test case                   -> limits-08      LimitsV08 (workshop side -> merchant side, role for role) + notes
 *              · One urgent order                -> problem-05     ProblemV05 (today -> with the agents)
 *              · ERP decision                    -> note card (work studies' wk-why), figure-only
 *   Research   · What I know                     -> problem-15     ProblemV15 (61%, what the design does, the source)
 *              · What I still assume             -> limits-16      LimitsV16 (3 of 14 most important, every row with its confidence)
 *   Proposal   · Where people decide             -> note card + wk-facts (the four roles)
 *   Vision     · What comes first                -> limits-05      LimitsV05 (four groups, 2 by 2, each sketch marks its corner)
 *   Everything else is the study's own live part (AgentFlow, ResearchFlow, FirstTest, ThresholdFlow, ThresholdDial, OrderPath,
 *   JourneyBoard, the prototype, SystemFlow, TokenStory, Playground, SkillRun, VisionBoard, TeamMap and the Figma frames) in a white card.
 *   Shell (v10 prop): opening-10 (AgentFlow, live, as the hero), headings-05, chapter nav, prev/next cards. No prototype link, no role,
 *   no outcome: the prototype is a chapter, and the old page had neither of the others.
 */
import type { CSSProperties } from 'react'
import { ShippedBadge } from '../components/ShippedBadge.tsx'
import { ConceptStudy } from './ConceptStudy.tsx'
import { AgentFlow } from './AgentFlow.tsx'
import { Note, blk } from './caseStudyParts.tsx'
import { ProblemV04, ProblemV05 } from '../components/variants/Problem.tsx'
import { LimitsV08 } from '../components/variants/Limits.tsx'
import { research } from './CaseStudy4Research.tsx'
import { proposal } from './CaseStudy4Proposal.tsx'
import { trust } from './CaseStudy4Trust.tsx'
import { journeys } from './CaseStudy4Journeys.tsx'
import { prototype } from './CaseStudy4Prototype.tsx'
import { system } from './CaseStudy4System.tsx'
import { vision } from './CaseStudy4Vision.tsx'

const P = 'saga'

/** The page's opening content. */
const intro = {
  status: 'Case study in progress',
  title: 'Agentic AI for B2B ordering',
  summary:
    'A business case exploring AI agents for urgent B2B ordering. Buyers and merchants each get agents that work across WhatsApp, email and phone, within their own company’s rules.',
  metaTitle: 'Example case: AI agents for B2B ordering',
  metaDetail: 'Business case for Saga Commerce',
}

const northStar = {
  label: 'North star',
  statement: 'Faster urgent orders, with no rise in wrong parts.',
  lead: 'Agents move quickly, and always stay inside the rules of both merchant and buyer.',
  facts: [
    { icon: 'chart', title: 'Business value', text: 'Urgent orders stop waiting on a sales rep, which gives reps their time back.' },
    { icon: 'shield', title: 'Trust', text: 'Each side’s rules hold on every single order.' },
    { icon: 'timer', title: 'Measured by', text: 'Time to order, with wrong-part returns staying within 1 percentage point of a sales rep’s.' },
  ],
}

const testCase = {
  title: 'The test case',
  summary:
    'The case follows an auto parts wholesaler on Saga and the independent garages it supplies. Urgency, exact vehicle fit and safety-critical parts make it a demanding test for agents.',
  sides: [
    {
      tone: 'a',
      title: 'Workshop side: buys from the merchant',
      roles: [
        {
          label: 'Buyer',
          title: 'Lead at an independent garage',
          points: [
            'Needs parts fast while a car waits on the lift',
            'Often has busy hands and no screen nearby',
          ],
        },
        {
          label: 'Approver',
          title: 'Garage owner',
          points: [
            'Approves orders above a limit the workshop sets, such as €300',
            'Is often away from the workshop',
          ],
        },
      ],
    },
    {
      tone: 'b',
      title: 'Merchant side: Saga’s customer',
      roles: [
        {
          label: 'Merchant admin',
          title: 'Runs the wholesaler’s Saga setup',
          points: [
            'Sets the fit score, out of 100, an agent needs to order alone',
            'Is the only role who can change the merchant’s rules',
          ],
        },
        {
          label: 'Sales rep',
          title: 'Inside sales at the merchant',
          points: [
            'Handles safety parts and matches scoring under 70',
            'Receives every handover with full context',
          ],
        },
      ],
    },
  ],
  assumption:
    'These four roles are assumptions, as no formal interviews have happened yet. Workshop visits will test the buyer and approver, and merchant interviews the other two.',
  decisionLabel: 'Why I decided this',
  decisions: [
    'Urgency, exact fit and safety rules make auto parts a hard test. What works here should suit calmer trades.',
    'The pilot stays with one auto parts merchant. A second trade follows only if it passes, though the prototype also shows a food wholesaler on the same design.',
    'Rules, agents and design stay the same for every merchant. Only trade data changes, such as car fit for parts or shelf life for food.',
    'So the case starts from an auto parts wholesaler.',
  ],
}

const urgentOrder = {
  title: 'One urgent order',
  summary:
    'A Golf in bay 2 needs a new water pump today, and the car is stuck on the lift. A timing belt kit goes in as well while the engine is open. This one order runs through the whole case and the prototype.',
  sides: [
    {
      title: 'The urgent order today',
      summary:
        'I expect most urgent orders to arrive by phone or WhatsApp rather than the webshop. Workshop visits and a 2-week call count will test that.',
      tone: 'before',
      timing: 'About an hour',
      timingDetail:
        'First call to order placed, and most of it is waiting. To be timed on 30 to 50 of the pilot merchant’s phone orders before day 1.',
      steps: [
        {
          title: 'Call',
          text: 'With greasy hands and no part number, the buyer rings the merchant. If nobody answers, I expect them to try the next wholesaler, which the workshop visits will test.',
        },
        {
          title: 'Read out',
          text: 'A sales rep reads out candidate part numbers until one matches.',
        },
        {
          title: 'Check by hand',
          text: 'The rep checks stock, branches and equivalents in the ERP while the buyer waits.',
        },
        {
          title: 'Quote by email',
          text: 'The price goes by email, so the order never passes through the webshop.',
        },
        {
          title: 'Wait for sign off',
          text: 'The approver is elsewhere. Meanwhile the car stays on the lift and the bay earns nothing.',
        },
      ],
    },
    {
      title: 'With the agents',
      summary: 'The same order takes minutes, not an hour.',
      tone: 'after',
      timing: 'Minutes',
      timingDetail:
        'First message to order placed. To pass, the median must be 5 minutes or less on orders needing no approval, so agents are judged on what they control. Orders waiting on an approver are timed separately, wait included.',
      steps: [
        {
          title: 'Speak, type or send a photo',
          text: 'The buyer can call, send a WhatsApp voice note or a photo of the plate, or write an email. The merchant’s agent replies straight away and identifies the car. Bays are loud, so calls get tested in a real workshop, with voice notes as the backup.',
        },
        {
          title: 'Clarity first',
          text: 'When two versions of a part fit, or a detail is missing, the agent asks one short question rather than sending a form.',
        },
        {
          title: 'Live from the ERP',
          text: 'Stock and contract price come live from the ERP, along with the van time. Every number shows its source and age. One order record keeps the webshop, WhatsApp and email in step.',
        },
        {
          title: 'Act, ask or hand over',
          text: 'The agent scores each part’s fit out of 100. At or above the merchant’s threshold, 85 to start, it orders. From 70 up to the threshold, it asks the buyer to confirm. Below 70, a sales rep decides. Safety parts always go to a person.',
        },
        {
          title: 'People keep control',
          text: 'Above the workshop’s limit, the buyer’s agent sends the exact amount to the approver, who approves or declines with one tap on their phone. The part is held meanwhile. Undo lasts 10 minutes, or until the van leaves, whichever comes first.',
        },
      ],
    },
  ],
}


const ROLE_ICON: Record<string, string> = { Buyer: 'user', Approver: 'check', 'Merchant admin': 'settings', 'Sales rep': 'phone' }
const STEP_ICON = [['phone', 'list', 'search', 'mail', 'hourglass'], ['mic', 'chat', 'bolt', 'sliders', 'hand']]

const chapters = [
  { name: 'Situation', detail: 'Where B2B buying stands', id: 'cs-situation' },
  { name: 'Research', detail: 'What I know, what to test', id: 'cs-research' },
  { name: 'Proposal', detail: 'One agent for the buyer, 4 for the merchant', id: 'cs-proposal' },
  { name: 'Trust', detail: 'When an agent can act on its own', id: 'cs-trust' },
  { name: 'Journeys', detail: 'The buyer’s side and the merchant’s side', id: 'cs-journeys' },
  { name: 'Prototype', detail: 'One urgent order, step by step', id: 'cs-prototype' },
  { name: 'System', detail: 'The design system foundation', id: 'cs-design-system' },
  { name: 'Vision', detail: 'Vision, team and impact', id: 'cs-vision' },
]

const situation = [
  blk(testCase.title, 'users', testCase.summary,
    <LimitsV08 p={P} {...(Object.fromEntries(testCase.sides.map((side, k) => [k ? 'right' : 'left', {
      icon: k ? 'building' : 'car', title: side.title, small: '',
      rows: side.roles.map((role) => ({ icon: ROLE_ICON[role.label], label: role.label, title: role.title, text: role.points.join('. ') + '.' })),
    }])) as Pick<Parameters<typeof LimitsV08>[0], 'left' | 'right'>)} />,
    <Note label="Assumption" icon="info">
      <p className="a-small">{testCase.assumption}</p>
    </Note>,
    <Note label={testCase.decisionLabel} points={testCase.decisions} />),
  blk(urgentOrder.title, 'clock', urgentOrder.summary,
    <ProblemV05 p={P} sides={urgentOrder.sides.map((side, k) => ({
      title: side.title, small: side.summary, stack: STEP_ICON[k].slice(0, 3),
      rows: [{ icon: 'timer', text: side.timing, small: `Assumption. ${side.timingDetail}` }, ...side.steps.map((step, j) => ({ icon: STEP_ICON[k][j], text: step.title, small: step.text }))],
    })) as Parameters<typeof ProblemV05>[0]['sides']} />),
  blk('', '', '',
    <Note label="Why I decided this" title="The agents build on the ERP data Saga already reads.">
      <p className="a-small">
        An agent is only as good as its data and rules. Saga webshops already read live stock and contract prices from SAP or Dynamics; the missing piece is per-car fit
        data, licensed from a catalogue provider. An outside WhatsApp agent has neither the live ERP data nor the merchant’s rules. Today calls and quotes happen outside
        Saga, while with agents every decision happens on Saga and gets logged.
      </p>
      <p className="a-small">The SAP and Dynamics link exists in Saga today. What outside agents lack is my reading, not a study.</p>
    </Note>),
]

export function CaseStudy4() {
  return (
    <ConceptStudy
      title={intro.title}
      summary={intro.summary}
      meta={[intro.metaTitle, intro.metaDetail]}
      theme={{ '--cs-next': '#1F5FAE', '--cs-next-hover': '#184C8C' } as CSSProperties}
      hero={<div className="cs4-hero"><AgentFlow /></div>}
      v10={{ p: P, heroLabel: 'Saga · Who acts, and for whom', tools: [], icons: { glance: 'target' }, badge: <ShippedBadge>{intro.status}</ShippedBadge>, metaIcons: ['ai', 'building'] }}
      glance={{ summary: northStar.lead, more: situation, bento: (
        <ProblemV04 p={P} icon="target" label={northStar.label} title={northStar.statement} body=""
          panels={northStar.facts.map((f) => ({ icon: f.icon, label: f.title, value: f.text }))} />
      ) }}
      chapters={chapters}
      sections={[research, proposal, trust, journeys, prototype, system, vision]}
    />
  )
}
