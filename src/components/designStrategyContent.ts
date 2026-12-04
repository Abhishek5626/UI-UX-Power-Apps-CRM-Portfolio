import { combined, domainKey } from '../portfolio.ts'

export type StrategyOptionContent = {
  id: string
  label: string
  description: string
}

/**
 * Copy taken from the services wheel on https://murynmukha.com/.
 * Order matches the live list, which starts on “0→1 product design”.
 */
const designOptions: StrategyOptionContent[] = [
  {
    id: 'zero-to-one',
    label: '0→1 product design',
    description:
      'From a raw idea to something we can ship. I work through concept, scope, user flows, and visual design.',
  },
  {
    id: 'design-engineering',
    label: 'Design engineering',
    description:
      'Frontend components, animations, UI polish. I ship the designs I make instead of stopping at mockups.',
  },
  {
    id: 'generative-ai',
    label: 'Generative AI',
    description:
      'Chatbots, co-pilots, dialogue flows. I design AI products and work with AI tools across my entire process.',
  },
  {
    id: 'mvp-scoping',
    label: 'MVP scoping',
    description:
      "Ship the right thing first, skip what can wait. I help founders decide what goes in v1, what's v2, and what's noise.",
  },
  {
    id: 'product-strategy',
    label: 'Product strategy',
    description:
      'What to build, for whom, in what order. I work through priorities, roadmaps, and the trade-offs behind them.',
  },
  {
    id: 'qa-ownership',
    label: 'QA ownership',
    description:
      'I break what we build, then figure out why. Checking edge cases, logic gaps, and following through bugs.',
  },
  {
    id: 'user-research',
    label: 'User research',
    description:
      'Custdev calls, session recordings, usability tests. I run them, synthesize the patterns, and turn into solutions.',
  },
  {
    id: 'direction',
    label: 'Direction',
    description:
      'Brand identity, visual language, tone of voice. I set the rules for how the product feels and talks to customers.',
  },
  {
    id: 'fundraising-support',
    label: 'Fundraising support',
    description:
      "Pitch decks, product demos, prototypes. I help founders show what the product is and where it's going.",
  },
  {
    id: 'eng-partnership',
    label: 'Eng partnership',
    description:
      "I collaborate with engineers from sprint planning to QA. They don't get a spec thrown over a wall.",
  },
  {
    id: 'business-analysis',
    label: 'Business analysis',
    description:
      'I map the flows, find where things break or slow down, and propose fixes with the data to back them up.',
  },
]

const relexOptions: StrategyOptionContent[] = [
  { id: 'forecasting', label: 'Forecasting', description: 'Demand forecasts planners can read. I split them into baseline, seasons, promotions and price, so a change is easy to explain.' },
  { id: 'advanced-replenishment', label: 'Adv. replenishment', description: 'Orders worked out from forecast, stock and lead time, across multiple suppliers, with every step visible to the planner.' },
  { id: 'configuration', label: 'Configuration', description: 'Setting RELEX up around how the business really plans: hierarchies, calendars, rules and the exceptions that matter.' },
  { id: 'order-parameters', label: 'Order parameters', description: 'Safety stock, pack sizes, minimum orders and order days, tuned per product so proposals are right first time.' },
  { id: 'price-elasticity', label: 'Price elasticity', description: 'How demand moves when the price does. Planned price changes raise the forecast before the shelves run empty.' },
  { id: 'multi-supplier', label: 'Multi-supplier', description: 'One product, several suppliers. Volume shares by cost, lead time and reliability, with a backup ready.' },
  { id: 'ai-for-planners', label: 'AI for planners', description: 'AI that explains exceptions, answers questions from RELEX data and reviews orders, while planners decide.' },
  { id: 'exception-management', label: 'Exceptions', description: 'Fewer, better alerts. Planners see the risky products first and the routine ones get handled in bulk.' },
  { id: 'promotions', label: 'Promotions', description: 'Promotion uplift and its after-effects planned into the forecast, so stores have the stock on day one.' },
  { id: 'planner-adoption', label: 'Planner adoption', description: 'Workflows and training that get planners trusting the system instead of overriding it from spreadsheets.' },
]

const powerAppsOptions: StrategyOptionContent[] = [
  { id: 'canvas-apps', label: 'Canvas apps', description: 'Focused apps for one job, designed for the people doing it, on desktop, tablet or in the field.' },
  { id: 'model-driven-apps', label: 'Model-driven apps', description: 'Data-heavy business apps on Dataverse, with forms, views and business rules that fit the process.' },
  { id: 'copilot-studio', label: 'Copilot Studio', description: 'AI agents that answer questions and take routine actions inside the business’s own data and rules.' },
  { id: 'ai-builder', label: 'AI Builder', description: 'Reading documents, sorting requests and spotting duplicates with AI, so people only review what needs them.' },
  { id: 'power-automate', label: 'Power Automate', description: 'Approvals, reminders and hand-offs that run on their own, with a clear status at every step.' },
  { id: 'dataverse', label: 'Dataverse', description: 'One data model the apps share, with security roles that show each person only what they need.' },
  { id: 'dynamics-crm', label: 'Dynamics 365 CRM', description: 'Sales and service processes in CRM, extended with Power Apps where the standard screens fall short.' },
  { id: 'power-bi', label: 'Power BI', description: 'Reports built into the apps, so the numbers sit next to the decision instead of in another tool.' },
  { id: 'governance', label: 'Governance', description: 'Environments, solutions and data rules that let teams build fast without creating risk.' },
  { id: 'process-design', label: 'Process design', description: 'I map how work really happens first, then design the app around it rather than around the form.' },
]

const pick = (options: StrategyOptionContent[], ids: string[]) => ids.map((id) => options.find((option) => option.id === id)!)

/** Portfolio 4: the core Power Platform skills, then RELEX. */
const combinedOptions: StrategyOptionContent[] = [
  ...pick(powerAppsOptions, ['canvas-apps', 'model-driven-apps', 'copilot-studio', 'power-automate', 'dataverse', 'power-bi']),
  ...pick(relexOptions, ['forecasting']),
  { id: 'replenishment', label: 'Replenishment', description: 'Store and DC replenishment on the standard RELEX setup, changed only for a clear business reason.' },
  ...pick(relexOptions, ['advanced-replenishment']),
  { id: 'pool-model', label: 'Pool model', description: 'Forecast pool models with automatic references, so new products start from a lookalike instead of from nothing.' },
  ...pick(relexOptions, ['multi-supplier', 'exception-management']),
]

/** The wheel follows the portfolio's domain (src/portfolio.ts). */
export const strategyOptions = combined ? combinedOptions :
  domainKey === 'relex' ? relexOptions : domainKey === 'power-apps' ? powerAppsOptions : designOptions

export const strategyTitle =
  combined ? 'Power Platform & RELEX' : domainKey === 'relex' ? 'Planning Strategy' : domainKey === 'power-apps' ? 'Power Platform' : 'Design Strategy'
