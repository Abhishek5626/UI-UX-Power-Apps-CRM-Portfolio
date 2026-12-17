import { Ico, Vx } from '../components/variants/parts.tsx'
import { Live, Note, blk } from './caseStudyParts.tsx'
import type { Section } from './ConceptStudy.tsx'
import { AgentFlow } from './AgentFlow.tsx'
import { BuyerAgentFrame, DataDecisionsFrame, MerchantAgentsFrame, WhyDecidedFrame } from './ProposalFrames.tsx'

const alwaysPerson = [
  'Safety parts: brakes, steering, airbags',
  'Weak matches under 70',
  'Spend over the buyer’s limit',
  'Credit hold',
  'Missing contract price',
  'No fit data for the part',
  'Data older than the merchant allows',
  'ERP not reachable',
  'Any change to the rules',
]

const roles = [
  { name: 'Buyer', tone: 'buyer', text: 'The workshop lead. Can undo for 10 minutes or until the van leaves, and can ask for a person at any step.' },
  { name: 'Approver', tone: 'buyer', text: 'The workshop owner. Signs off the exact amount over the limit.' },
  { name: 'Merchant admin', tone: 'merchant', text: 'Sets and changes the merchant’s rules. Nobody else can.' },
  { name: 'Sales rep', tone: 'merchant', text: 'Takes each case the agents shouldn’t decide, with overrides logged.' },
]

const P = 'saga'
const side = (text: string) => <p className="cs4-side a-label">{text}</p>

export const proposal: Section = {
  id: 'cs-proposal',
  label: '03 Proposal',
  title: 'One agent for the buyer, 4 for the merchant.',
  lead: 'Each buyer gets an agent that follows their company’s rules, and each merchant gets 4 single-purpose agents. They meet on Saga, and an order only goes through when both sides’ rules agree.',
  blocks: [
    blk('Who acts, and for whom', 'users', 'Follow the water pump for the Golf in bay 2: one agent for the buyer, 4 for the merchant, a single job each, and the people they hand over to.',
      <Live><AgentFlow /></Live>, <WhyDecidedFrame />),
    blk('The agents in detail', 'bot', 'What each is worth and how that gets tested, what it does, and what it never does.',
      side('For the buyer'),
      <BuyerAgentFrame />,
      <Note label="Why I decided this" tag="Assumption" title="The merchant hosts the buyer’s agent. The buyer owns its rules.">
        <p className="a-small">
          The merchant offers the agent because Saga is the merchant’s store, and Saga pays to run it from the merchant’s fee. The rules on who may order, the limit and the
          approver belong to the buyer’s company, which can take them back at any time. The merchant’s agents only see whether an order is inside the limit, never the figure.
        </p>
        <p className="a-small">
          At first, a workshop buying from 4 merchants keeps its rules in 4 accounts. With the buyer’s consent, that can become one set of rules read by every Saga merchant it
          buys from. Prices and stock never pass between merchants.
        </p>
        <p className="a-small">Whether workshops trust an agent their merchant hosts is still an assumption, tested by the workshop visits and the pilot.</p>
      </Note>,
      side('For the merchant'),
      <MerchantAgentsFrame />),
    blk('Data and decisions', 'layers', 'Where things live, and where the language model stops.', <DataDecisionsFrame />),
    blk('Where people decide', 'hand', 'A merchant can add to this list, but never remove from it.',
      <Note label="Always a person" icon="shield" points={alwaysPerson}>
        <p className="a-small">A wrong decision here costs more than the time an agent would save.</p>
      </Note>,
      <Vx fam="work" p={P}>
        <dl className="a-card nest wk-d wk-facts cs4-roles">
          {roles.map((role) => (
            <div className="a-panel" key={role.name}>
              <dt className="a-label a-row">
                <Ico n={role.tone === 'buyer' ? 'building' : 'team'} s />
                {role.name}
              </dt>
              <dd className="a-small">{role.text}</dd>
            </div>
          ))}
        </dl>
      </Vx>),
    blk('Open to any buyer’s agent', 'link', 'The same rules, plus a check on who it is. That check gets built after the pilot.',
      <Note>
        <p className="a-small">
          An agent from another provider first proves who it is and that the buyer’s company allows it. It then reads the same rules, contract prices and live stock as the
          buyer’s agent on Saga, and each order lands in the same log and review.
        </p>
      </Note>),
  ],
}
