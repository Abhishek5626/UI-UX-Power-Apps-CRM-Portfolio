import { useId, useState } from 'react'
import { Live, Note, ShowAll, blk } from './caseStudyParts.tsx'
import type { Section } from './ConceptStudy.tsx'
import { ProblemV15 } from '../components/variants/Problem.tsx'
import { LimitsV16 } from '../components/variants/Limits.tsx'
import { FirstTest } from './FirstTest.tsx'
import { Lozenge } from '../components/Lozenge.tsx'

type Confidence = 'High' | 'Medium' | 'Low'

const assumptions: { text: string; confidence: Confidence; test: string; key?: boolean }[] = [
  { key: true, text: 'Most urgent orders still arrive by phone or WhatsApp rather than the webshop', confidence: 'High', test: 'Workshop visits, 2-week call count' },
  { key: true, text: 'The fit score’s weights and its threshold of 85 for ordering alone are right', confidence: 'Medium', test: 'Threshold replay' },
  { key: true, text: 'Merchants will let an agent sell once they’ve seen a replay of their own past orders', confidence: 'Medium', test: 'Merchant interviews, threshold replay' },
  { text: 'Buyers will speak to a voice agent in a noisy workshop', confidence: 'Low', test: 'Voice test' },
  { text: 'Buyers will let their own agent order within company rules', confidence: 'Medium', test: 'Workshop visits, pilot' },
  { text: 'Workshops have an owner who approves orders over a set limit', confidence: 'Medium', test: 'Workshop visits with owners' },
  { text: 'Approvers trust a one-tap approval on WhatsApp', confidence: 'Medium', test: 'Workshop visits with owners, pilot' },
  { text: 'Buyers accept an agent once it identifies itself', confidence: 'Medium', test: 'Voice test, pilot' },
  { text: 'A buyer with an urgent need orders from whoever answers first', confidence: 'Medium', test: 'Workshop visits' },
  { text: 'A photo of the plate or VIN is enough to identify the car', confidence: 'Medium', test: 'Workshop visits' },
  { text: 'Buyers will trust an equivalent part chosen by the agent', confidence: 'Medium', test: 'Workshop visits, pilot' },
  { text: '10 minutes is long enough to undo', confidence: 'Medium', test: 'Pilot, undo rate' },
  { text: 'Merchant data is clean enough to replay and match', confidence: 'Medium', test: 'Threshold replay with 3 merchants' },
  { text: 'Sales reps can reply within 5 minutes', confidence: 'Medium', test: 'Rep queue pilot' },
]

const studies = [
  { key: true, title: 'Visits to 8 to 10 workshops', when: 'Weeks 1 to 4', decides: 'Shows how urgent parts get ordered today, and shapes the journey.', gate: 'For 2 weeks at 1 branch, reps tag every same-day order. If under half come by phone or WhatsApp, the journey starts in the webshop, and the visits explain why.' },
  { key: true, title: 'Threshold replay on past orders', when: 'Weeks 1 to 8', decides: 'Finds the fit score where the rep would agree, which sets the threshold per category.', gate: 'A category goes live only at 90% rep agreement. Disagreements are read with the rep’s reason, since reps can be wrong too. Below 90%, the agent only asks. Without clean order history, shadow mode becomes the gate.' },
  { key: true, title: 'Merchant interviews', when: 'Weeks 2 to 4 and 9', decides: 'What a merchant needs to see before letting an agent sell.', gate: 'In week 9, each of the 3 replay merchants sees its own replay. If one still refuses, its agent only asks, in every category.' },
  { title: '5 calls to workshop leads', when: 'Week 1', decides: 'The buyer’s own words for an urgent order, which shape the visit guide.', gate: '20-minute phone calls, recruited through the pilot merchant’s workshop accounts. Not a study: if the calls contradict the journey, the visits test that first.' },
  { title: 'Voice test in a real workshop', when: 'Weeks 6 to 8', decides: 'Where calls break in real noise, and what to fix first.', gate: '6 buyers, the real speech service, and a person playing the agent’s decisions. It finds failures, not rates. If any buyer gets a wrong part, or 2 fail the same way, we fix it or try another service, with voice notes as the backup.' },
  { title: 'Rep queue pilot', when: 'Weeks 9 to 12', decides: 'The handover case card, the 5-minute answer target, and the lock that stops 2 reps taking one case.', gate: 'At 1 branch, in the reps’ real queue. If reps miss 5 minutes on more than 1 case in 5, the target or the staffing changes before launch.' },
]

const measures = [
  { title: 'Minutes from first message to order placed', pass: '5 minutes or less', note: 'the median, beside the sales rep’s time on orders with no approval' },
  { title: 'Wrong-part returns and undo, by fit score band', pass: 'Returns don’t double', note: 'the goal: within 1 percentage point of a sales rep’s' },
  { title: 'Share of urgent orders through the agent', note: 'should grow' },
  { title: 'Handover rate and rep answer time', note: 'answer within 5 minutes' },
  { title: 'Override rate per category, when a rep changes the agent’s pick', note: 'should fall over time' },
  { title: 'Days from signup to live, and categories live per merchant', note: 'should fall' },
  { title: 'Threshold reviewed per category', note: 'every month' },
  { title: '20 agent conversations read in full', note: 'every week' },
  { title: 'The reason behind each override, coded', note: 'every week' },
  { title: 'Interviews with 5 buyers who undid or returned an order, and 5 who didn’t', note: 'every month' },
  { title: 'Workshops ordering again within 30 days', note: 'should hold or grow' },
  { title: 'Saga’s margin per conversation, after shadow mode', note: 'should stay above 0' },
  { title: 'Approver answer time', note: 'instant approvals every time are a warning' },
  { title: 'Buyers who check the part before fitting it', note: 'asked in the monthly buyer interviews' },
]

function Star() {
  return (
    <svg className="cs-star" role="img" aria-label="Most important" viewBox="0 0 14 13" fill="none">
      <path
        d="M6.65625 0L8.87808 3.94192L13.3136 4.83688L10.2512 8.16808L10.7707 12.6631L6.65625 10.78L2.54175 12.6631L3.06126 8.16808L-0.00114584 4.83688L4.43442 3.94192L6.65625 0Z"
        fill="#FFBF76"
      />
    </svg>
  )
}

/** The studies before launch and the measures after it, each list with the old page's show-all switch. */
function Studies() {
  const [all, setAll] = useState(false)
  const listId = `${useId()}-studies`
  return (
    <Live>
      <ol id={listId} className="cs-plan-list">
        {(all ? studies : studies.filter((row) => row.key)).map((study) => (
          <li key={study.title} className="cs-plan-row">
            <div className="cs-plan-top">
              <h4 className="cs-card-label">
                {study.key ? <Star /> : null} {study.title}
              </h4>
              <p className="cs-b3 cs-source cs-plan-when">{study.when}</p>
            </div>
            <p className="cs-b3">{study.decides}</p>
            <p className="cs-b3 cs-source">
              <strong>Go or stop:</strong> {study.gate}
            </p>
          </li>
        ))}
      </ol>
      <ShowAll open={all} label="Show all 6 studies" controls={listId} onToggle={() => setAll((open) => !open)} />
    </Live>
  )
}

function Measures() {
  const [all, setAll] = useState(false)
  const listId = `${useId()}-measures`
  return (
    <Live>
      <ul id={listId} className="cs-plan-list">
        <li className="cs-plan-row is-star">
          <Lozenge appearance="success" className="cs-tag">North star</Lozenge>
          <p className="cs-h4">Faster urgent orders, with no rise in wrong parts.</p>
        </li>
        {(all ? measures : measures.slice(0, 3)).map((measure) => (
          <li key={measure.title} className="cs-plan-row">
            <h4 className="cs-card-label">{measure.title}</h4>
            {measure.pass ? (
              <p className="cs-pass">
                <span className="cs-source">Pass mark</span> {measure.pass}
              </p>
            ) : null}
            <p className="cs-b3 cs-source">{measure.note}</p>
          </li>
        ))}
      </ul>
      <ShowAll open={all} label="Show all 14 measures" controls={listId} onToggle={() => setAll((open) => !open)} />
    </Live>
  )
}

const ID = 'cs-research'

/** limits-16: the 3 most important bets beside the ring; the old page's switch shows all 14. */
function Bets() {
  const [all, setAll] = useState(false)
  const listId = `${useId()}-bets`
  return (
    <div id={listId} className="cs4-stack">
      <LimitsV16 p={P}
        ring={{ icon: 'star', title: 'Most important', label: 'If wrong, the design changes, so these get checked first.', value: assumptions.filter((a) => a.key).length, of: assumptions.length, rest: 'Others' }}
        rows={(all ? assumptions : assumptions.filter((a) => a.key)).map((a) => ({ icon: a.key ? 'star' : 'doc', title: a.text, text: `Tested by: ${a.test}`, pill: { icon: CONF[a.confidence].icon, text: a.confidence, ac: CONF[a.confidence].ac } }))} />
      <ShowAll open={all} label="Show all 14 assumptions" controls={listId} onToggle={() => setAll((open) => !open)} />
    </div>
  )
}
const P = 'saga'
const CONF: Record<Confidence, { icon: string; ac?: boolean }> = { High: { icon: 'up', ac: true }, Medium: { icon: 'minus' }, Low: { icon: 'down' } }

export const research: Section = {
  id: ID,
  label: '02 Research',
  title: 'The evidence so far, and what’s left to test.',
  lead: 'What the evidence shows, which bets remain, and how the 3 biggest get tested before any agent orders alone.',
  blocks: [
    blk('What I know', 'search', 'From published research, on the buyer side only so far. Everything else is still a bet, listed below.',
      <ProblemV15 p={P} doesLabel="What the design does" cards={[{
        icon: 'users', value: '61', unit: '%', chart: { bar: 61 },
        text: 'prefer a rep-free experience overall, yet still want a rep’s input when checking that a product suits their company.',
        does: 'A sales rep is one tap away on every order, and decides any part the rules can’t confirm.',
        src: 'Source: Gartner sales survey, June 2025, 632 buyers',
      }]} />,
      <Note label="Finding" icon="info">
        <p className="a-small">As reported by the source. I haven’t re-run the study, and it may not apply to every merchant. Checked 22 Oct 2026.</p>
        <p className="a-small">
          No formal interviews yet. 3 informal calls to workshop managers in Mohali, India, found some still order parts from a mobile, mostly by calling. That’s a different
          market, so 5 calls in week 1 and the visits check it in the pilot market, the Netherlands. Everything else here is published research or a labelled assumption.
        </p>
      </Note>),
    blk('What I still assume', 'list', 'Not yet tested in the pilot market. Confidence is my reading of the evidence so far.', <Bets />),
    blk('What we test first', 'test', 'The threshold replay. It uses past orders rather than participants, so recruiting can’t delay it. Saga already reads those orders from each merchant’s ERP, which turns the design’s key assumption into each merchant’s own evidence.',
      <Live><FirstTest /></Live>),
    blk('Before launch', 'calendar', 'The first 12 weeks: what each study decides and what stops it. A star marks the 3 testing the most important bets.', <Studies />),
    blk('After launch', 'chart', 'What the pilot measures. It passes only if the pass marks hold after 300 agent orders and their return window.', <Measures />),
    blk('', '', '',
      <Note label="Why I decided this" tag="Assumption" title="Voice ships from day one, refined in a real workshop.">
        <p className="a-small">
          Urgent orders often come with busy hands and no screen. Bays are loud, so calls get tested and tuned there. If one speech service fails, we try another, with voice
          notes as the backup. The test shapes how calls work, not whether they exist.
        </p>
      </Note>,
      <Note>
        <p className="a-small">AI drafts the synthesis. A researcher checks every quote against the recording before it counts as a finding.</p>
      </Note>),
  ],
}
