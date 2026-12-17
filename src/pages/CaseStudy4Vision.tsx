import { Vx } from '../components/variants/parts.tsx'
import { LimitsV05 } from '../components/variants/Limits.tsx'
import { Live, Note, blk } from './caseStudyParts.tsx'
import type { Section } from './ConceptStudy.tsx'
import { TeamMap } from './TeamMap.tsx'
import { VisionBoard } from './VisionBoard.tsx'
import { OutcomesFrame } from './CaseStudyFigmaFrames.tsx'

const plan = [
  {
    code: '01', title: 'Listen', when: 'Weeks 1 to 4',
    text: 'Visits, interviews and the call count, with the replay under way.',
    owner: 'The researcher, with the design team',
    part: 'Write the agent spec with the PM, from the research questions.',
    gate: 'Moves on knowing where orders start',
  },
  {
    code: '02', title: 'Prove', when: 'Weeks 5 to 8',
    text: 'Read the replay, test voice, and build the eval set from past orders.',
    owner: 'The researcher, with an engineer and QA',
    part: 'Read the replay disagreements with the researcher, and call go or stop with the PM.',
    gate: 'Moves on at 90% rep agreement',
  },
  {
    code: '03', title: 'Pilot', when: 'From week 9',
    text: 'Filters and cooling at one merchant: shadow mode, then 6 to 10 weeks live.',
    owner: 'The PM, with the design team and the researcher',
    part: 'Sign off agent behaviour, and any change to a safety handover.',
    gate: 'Moves on when the pass marks hold',
  },
  {
    code: '04', title: 'Grow', when: 'Once the pass marks hold',
    text: 'More categories, then more merchants, with a monthly review feeding back in.',
    owner: 'The PM, with the whole team',
    part: 'Coach the team, and turn each lesson into the design system.',
  },
]

const quadrants = [
  { order: 1, title: 'First', scale: 'High impact, low effort', items: ['Source and age on each number in today’s webshop, from the same tokens and with no agent', 'The threshold replay on past orders, from week 1'] },
  { order: 2, title: 'Next', scale: 'High impact, high effort', items: ['The pilot in filters and cooling, shadow mode first', 'Voice, tested in a real workshop', 'More categories, each through the same gates'] },
  { order: 3, title: 'Then', scale: 'Lower impact, low effort', items: ['A second trade on the same template', 'More channels such as Teams or SMS, from the same design system'] },
  { order: 4, title: 'Not now', scale: 'Lower impact, high effort', items: ['Negotiation and custom quotes, and no second live merchant before the pilot passes'] },
]

const P = 'saga'
/** Where a group sits on impact (rows, high on top) against effort (columns, low on the left). */
const corner = (k: number) => (
  <>
    {[0, 1, 2, 3].map((j) => (
      <rect key={j} x={92 + (j % 2) * 50} y={4 + Math.floor(j / 2) * 42} width="46" height="38" rx="8" fill={j === k ? 'var(--ac)' : 'var(--tile)'} fillOpacity={j === k ? 0.55 : 1} />
    ))}
  </>
)

export const vision: Section = {
  id: 'cs-vision',
  label: '08 Vision',
  title: 'From a phone call to a full record.',
  lead: 'By my reading, the urgent order still starts on the phone. Agents bring the decision online within both sides’ rules, and the webshop keeps the record of each order.',
  blocks: [
    blk('The whole plan', 'calendar', 'Each step moves on evidence rather than a date, and I have a part in all of them. The weeks are targets.',
      <Live>
        <VisionBoard steps={plan}>
          <p>The fitment licence and the stock hold could move the pilot date, so both start in week 1.</p>
        </VisionBoard>
      </Live>),
    blk('Lead and delegate', 'team', 'I lead the design team and the researcher, alongside a PM, 3 engineers and QA. I own the experience and sign off what ships.', <Live><TeamMap /></Live>),
    blk('What comes first', 'flag', 'The order comes from impact against effort, with high impact and low effort first.',
      <LimitsV05 p={P} icon="flag" title="" small="" cards={quadrants.map((q) => ({
        icon: ['rocket', 'bolt', 'plus', 'pause'][q.order - 1], pill: { icon: q.order === 1 ? 'star' : 'grid', text: q.scale }, title: q.title,
        text: `${q.items.join('. ')}.`, sketch: corner(q.order - 1),
      }))} />,
      <Note><p className="a-small">The placement is my call, and the pilot’s measures will confirm or change it.</p></Note>),
    blk('What changes', 'chart', 'Value for the buyer, the merchant and Saga, each with its own measure.', <OutcomesFrame />),
    blk('The Golf in bay 2 gets the right water pump, within minutes.', 'check', '',
      <div className="cs4-two">
        <Note label="What the platform should count" icon="chart">
          <p className="a-small">
            The webshop moved the transaction online, but never the decision. Webshop share only counts where an order was typed, so count the orders decided on Saga, in any channel.
          </p>
        </Note>
        <Note label="The next step" icon="arrow">
          <p className="a-small">First, 3 replay merchants sign before day 1, including the pilot merchant. Then in week 1, we call 5 workshop leads and start the replay.</p>
        </Note>
      </div>,
      <Vx fam="work" p={P}>
        <a className="a-btn" href="#cs-prototype">
          Play the order again
        </a>
      </Vx>),
  ],
}
