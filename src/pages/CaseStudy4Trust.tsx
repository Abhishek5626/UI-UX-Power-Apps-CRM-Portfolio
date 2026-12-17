import { Live, Note, blk } from './caseStudyParts.tsx'
import type { Section } from './ConceptStudy.tsx'
import { useId, useState, type CSSProperties } from 'react'
import { ThresholdFlow } from './ThresholdFlow.tsx'
import { AgentLimitsFrame, DecidesFrame, SafeguardsFrame } from './CaseStudyFigmaFrames.tsx'
import { Lozenge } from '../components/Lozenge.tsx'
import type { LozengeAppearance } from '../components/Lozenge.tsx'

type Outcome = 'Acts' | 'Asks' | 'Hands over' | 'Stops'
const outcomeLozenge: Record<Outcome, LozengeAppearance> = { Acts: 'success', Asks: 'moved', 'Hands over': 'inprogress', Stops: 'removed' }

const parts = {
  pump: {
    label: 'Water pump',
    safety: false,
    options: [
      { name: 'Original part', fit: 100, note: 'not in stock', inStock: false },
      { name: 'Hollen', fit: 90, note: 'arrives 10:45', inStock: true },
      { name: 'Vantor', fit: 70, note: 'arrives 13:30, not listed for this VIN', inStock: true },
    ],
  },
  brakes: {
    label: 'Brake pads',
    safety: true,
    options: [
      { name: 'Original part', fit: 100, note: 'in stock', inStock: true },
    ],
  },
}

type PartKey = keyof typeof parts

const REP_FIT = 70

/** The dial's rule: a safety part stops; otherwise the best part in stock meets the threshold. */
function decide(part: PartKey, threshold: number): { outcome: Outcome; text: string; pick?: string } {
  if (parts[part].safety) {
    return { outcome: 'Stops', text: 'Brake pads are a safety part, so a sales rep decides whatever the threshold.' }
  }
  const best = parts[part].options
    .filter((option) => option.inStock)
    .reduce((top, option) => (option.fit > top.fit ? option : top))
  if (best.fit >= threshold) {
    return { outcome: 'Acts', pick: best.name, text: `${best.name} scores ${best.fit}, ${best.fit === threshold ? 'at' : 'above'} the threshold of ${threshold}. The agent orders it. The buyer can undo.` }
  }
  if (best.fit >= REP_FIT) {
    return { outcome: 'Asks', pick: best.name, text: `Nothing in stock reaches ${threshold}. ${best.name} scores ${best.fit}, so the agent asks the buyer first.` }
  }
  return { outcome: 'Hands over', text: `Nothing in stock scores ${REP_FIT} or more, so a sales rep decides.` }
}

function ThresholdDial() {
  const [part, setPart] = useState<PartKey>('pump')
  const [threshold, setThreshold] = useState(85)
  const sliderId = useId()
  const result = decide(part, threshold)

  const tone = { Acts: 'ok', Asks: 'ask', 'Hands over': 'ask', Stops: 'stop' }[result.outcome]
  const safety = parts[part].safety
  const fitTone = (option: { fit: number; inStock: boolean }) =>
    safety || !option.inStock ? 'off' : option.fit >= threshold ? 'ok' : 'ask'

  return (
    <div className={`td is-${tone}`} style={{ '--at': (threshold - 70) / 30 } as CSSProperties}>
      <div className="td-switch" role="group" aria-label="Part to test">
        {(Object.keys(parts) as PartKey[]).map((key) => (
          <button key={key} type="button" className="td-part" aria-pressed={part === key} onClick={() => setPart(key)}>
            {parts[key].label}
          </button>
        ))}
      </div>
      <div className="td-head">
        <label className="td-label" htmlFor={sliderId}>
          Threshold
        </label>
        <span className="td-hint">Drag to move it</span>
        <output className="td-value" htmlFor={sliderId}>
          {threshold}
        </output>
      </div>
      <div className="td-slider">
        <input
          id={sliderId}
          className="td-range"
          type="range"
          min={70}
          max={100}
          step={1}
          value={threshold}
          onChange={(event) => setThreshold(Number(event.target.value))}
        />
        <span className="td-zone is-ask" aria-hidden="true" />
        <span className="td-zone is-ok" aria-hidden="true" />
        {parts[part].options.map((option) => (
          <span
            key={option.name}
            className={`td-dot is-${fitTone(option)}`}
            style={{ '--fit': (option.fit - 70) / 30 } as CSSProperties}
            aria-hidden="true"
          />
        ))}
        <span className="td-handle" aria-hidden="true" />
      </div>
      <div className="td-axis" aria-hidden="true">
        <span>70</span>
        <span>80</span>
        <span>90</span>
        <span>100</span>
      </div>
      <ul className="td-options">
        {parts[part].options.map((option) => (
          <li key={option.name} className={option.name === result.pick ? 'td-option is-picked' : 'td-option'}>
            <span className={option.inStock ? 'td-name' : 'td-name is-off'}>{option.name}</span>
            <span className={`td-fit is-${fitTone(option)}`}>fit {option.fit}</span>
            <span className={option.name === result.pick ? 'td-note is-picked' : 'td-note'}>{option.note}</span>
          </li>
        ))}
      </ul>
      <p className="td-result" role="status">
        <Lozenge appearance={outcomeLozenge[result.outcome]} className="td-pill">{result.outcome}</Lozenge>
        <span className="td-result-text">{result.text}</span>
      </p>
      <p className="td-caption">
        Each part keeps its fit score. Only the merchant’s threshold moves. At or above it, the agent
        orders. From 70 up to it, the agent asks the buyer first. Under 70, a part is declined. The
        real setting is per category, in the prototype.
      </p>
    </div>
  )
}

export const trust: Section = {
  id: 'cs-trust',
  label: '04 Trust',
  title: 'When an agent can act on its own.',
  lead: 'Each part gets a fit score out of 100. At or above the merchant’s threshold, the agent orders alone. From 70 up to it, the agent asks the buyer to confirm. Below 70, or on a hard rule, a sales rep decides.',
  blocks: [
    blk('Threshold at work', 'filter', '5 orders meet 3 checks, and the fulfilment agent writes the one that passes. Each of the others stops where a rule says so.',
      <Live><ThresholdFlow /></Live>,
      <Note title="Only an order passing every check gets ordered alone. Every other order stops, asks or hands over, and says why.">
        <p className="a-small">Example orders from the prototype’s mock ERP. The checks follow the engine’s own rules and order.</p>
      </Note>),
    blk('Each agent’s limits', 'shield', 'The same 6 words for every agent, so their limits compare at a glance.',
      <Live scroll="Each agent’s limits"><AgentLimitsFrame /></Live>,
      <Note title="A person can undo or overrule every agent. No agent approves a spend, changes a rule or decides on a safety part." />),
    blk('Try the threshold', 'sliders', 'Fit scores stay fixed, and only the threshold moves. Take it past 90 and the water pump goes from ordered to asked.',
      <Live><div className="cs-try"><ThresholdDial /><DecidesFrame /></div></Live>),
    blk('What always holds', 'lock', 'Whatever fails, a person takes over, and both sides keep control.', <SafeguardsFrame />),
  ],
}
