/**
 * Power Apps and RELEX case studies. Client screens can't be shown, so decisions are explained
 * as diagrams; `screenshot` marks a slot for an app image still to come.
 */
import { combined } from '../portfolio.ts'

export type Diagram =
  /** Left to right; a nested list is a set of options side by side at that step. `loop` draws a return path. */
  | { steps: (string | string[])[]; loop?: string }
  /** Two options side by side. Labels default to Chose / Over. */
  | { versus: [string, string]; labels?: [string, string] }
  /** One bar split into parts, sized relative to each other. */
  | { bar: { label: string; detail?: string; size: number }[]; ends?: [string, string]; total?: string }
  | { chart: 'elasticity' | 'stock' }

export type Block = {
  title: string
  text: string
  diagram?: Diagram
  points?: string[]
  /** [decision, why] in the "Why I decided this" callout. */
  decision?: [string, string]
  screenshot?: boolean
}

export type Chapter = { name: string; detail: string; title: string; lead: string; blocks: Block[] }

export type DomainStudy = {
  key: string
  title: string
  meta: [string, string]
  summary: string
  facts: [string, string][]
  overview: Diagram
  /** Under the opening, before the chapters. */
  intro: Block[]
  chapters: Chapter[]
}

const measuresLead = 'These are the measures the work is set up to track, not results yet.'

export const relexAi: DomainStudy = {
  key: 'ai',
  title: 'AI Module for RELEX',
  meta: ['RELEX add-on', 'AI for planners'],
  summary:
    'An AI module on top of RELEX that helps planners with three jobs: it explains exceptions in plain language, answers questions from RELEX data, and reviews order proposals before they are approved. This case study follows it through a planner’s day, then covers the guardrails that make it safe to rely on.',
  facts: [
    ['Platform', 'RELEX, with an AI layer'],
    ['AI in it', 'Explains, answers, reviews'],
    ['Decides', 'Always the planner'],
    ['Users', 'Replenishment and demand planners'],
  ],
  overview: { steps: ['RELEX data', ['Explain exceptions', 'Answer questions', 'Review order proposals'], 'Planner decides'], loop: 'Planner feedback improves the next suggestion' },
  intro: [
    {
      title: 'At a glance',
      text: 'The module suggests and explains, and planners make every decision. It was designed around three moments in a planner’s day, with confidence levels, sources and feedback built into each one.',
      points: [
        'Exceptions explained in plain language, with a suggested action',
        'Questions answered from RELEX data, with the numbers and their source',
        'Order proposals checked before approval, with risky ones flagged',
        'Nothing changes without a planner’s approval',
      ],
    },
  ],
  chapters: [
    {
      name: 'A planner’s day',
      detail: 'Where the time went',
      title: 'A planner’s day',
      lead: 'Planners spend most of their day working through exceptions and checking orders. Most are routine, and the risky ones get the same few minutes as everything else.',
      blocks: [
        { title: 'Too many exceptions to read closely', text: 'RELEX raises an alert for every product that looks off. Planners checked each one by hand, so the real risks waited in the same queue as the routine ones.', diagram: { steps: ['Hundreds of exceptions', 'Each checked by hand', 'Most are routine', 'Real risks get less time'] } },
        { title: 'Answers were spread across screens', text: 'To explain one number, a planner opened the forecast, the stock, the open orders and the supplier details one after another.', diagram: { steps: ['One question', ['Forecast', 'Stock', 'Open orders', 'Supplier details'], 'Answer pieced together'] } },
        { title: 'New planners learn slowly', text: 'Knowing which alerts matter takes months of experience. Until then, new planners either check everything or miss what matters. The module had to pass on that experience, not just the data.', diagram: { versus: ['Knows which alerts matter', 'Every alert looks equally urgent'], labels: ['Experienced planner', 'New planner'] } },
      ],
    },
    {
      name: 'What the AI does',
      detail: 'Three jobs, one module',
      title: 'What the AI does',
      lead: 'Planners didn’t need more data. They needed answers, with the data behind them one click away. Each job is built around one moment in the planner’s day.',
      blocks: [
        { title: 'Explaining exceptions', text: 'For each exception, the module reads the forecast, stock and orders behind it, says in plain words why it was raised, and suggests what to do.', diagram: { steps: ['Exception raised', 'AI reads forecast, stock, orders', 'Reason in plain language', 'Suggested action'] }, points: ['Names the most likely cause first', 'Suggests one action the planner can take in RELEX', 'Links to the screens it read'] },
        { title: 'Answering questions', text: 'Planners ask in their own words, such as why a store is short on a product, and get an answer built from RELEX data, with the numbers and a link to the screen they came from.', diagram: { steps: ['Planner asks in chat', 'AI looks up RELEX data', 'Answer with its numbers', 'Link to the source'] } },
        { title: 'Reviewing order proposals', text: 'Before approval, the module checks each proposal. Routine orders can be approved together, and unusual ones are flagged with the reason, so planners spend their time where it matters.', diagram: { steps: ['Order proposals', ['Routine: approve together', 'Unusual: flagged with a reason'], 'Planner decides'] } },
      ],
    },
    {
      name: 'Human in the loop',
      detail: 'Who decides what',
      title: 'Human in the loop',
      lead: 'The module can be sure or unsure, and the design has to show which. How much a suggestion is trusted depends on how confident it is and how much is at stake.',
      blocks: [
        { title: 'Confidence decides the path', text: 'Each suggestion carries a confidence level. Routine, high-confidence items can be approved together, unclear ones need a planner’s look, and low-confidence or high-value items always get a full review.', diagram: { bar: [{ label: 'Routine, confident', detail: 'Approve together', size: 3 }, { label: 'Unclear', detail: 'Planner checks', size: 2 }, { label: 'Unsure or high value', detail: 'Full review', size: 1.5 }], ends: ['Less planner time', 'More planner time'] } },
        { title: 'Every answer shows its working', text: 'Answers list the numbers they used and link to the RELEX screens they came from. A planner can check any answer in one click, which is what makes it safe to act on.', diagram: { steps: ['Answer', 'Numbers used', 'Source screens', 'Planner checks or acts'] } },
        { title: 'Feedback is part of the job', text: 'When a planner rejects a suggestion, the module asks why in one tap. Those reasons show where the AI is wrong and feed the next round of improvements.', diagram: { steps: ['Suggestion', 'Planner rejects', 'Reason in one tap', 'Reviewed by the team'], loop: 'The next version improves' } },
      ],
    },
    {
      name: 'Guardrails',
      detail: 'When the AI is wrong',
      title: 'Guardrails and failure modes',
      lead: 'An AI in a planning tool will sometimes be wrong. The design work was deciding what happens when it is, before it happens.',
      blocks: [
        { title: 'Suggest, never act', text: 'The module never changes an order or a forecast itself. It would be faster if it did, but planners are accountable for the stock, so they keep the final say.', diagram: { versus: ['AI suggests, planner acts', 'AI changes orders itself'] } },
        { title: 'Say “I don’t know”', text: 'When the data doesn’t support an answer, the module says so and points to where a planner could look. A confident wrong answer does more damage than no answer.', diagram: { versus: ['“Not enough data”, and where to look', 'A best guess stated confidently'] } },
        { title: 'Fewer, surer flags', text: 'The review flags only proposals it has a clear reason to doubt. It will miss some edge cases, but planners keep reading the flags instead of learning to ignore them.', diagram: { versus: ['Flag only clear risks', 'Flag everything unusual'] } },
        { title: 'Answers stay inside RELEX data', text: 'The module answers only from the client’s RELEX data, within the planner’s own permissions. It never shows data the planner couldn’t open themselves.', diagram: { steps: ['Planner’s question', 'Planner’s permissions', 'RELEX data only', 'Answer'] } },
      ],
    },
    {
      name: 'Evaluation',
      detail: 'How I’d know it worked',
      title: 'How I’d know it worked',
      lead: 'AI features need two kinds of measures: whether the AI is right, and whether planners’ work actually gets better. These are set up to track, not results yet.',
      blocks: [
        { title: 'Is the AI right?', text: 'Experienced planners review a sample of explanations and answers each week, and flagged proposals are compared with what planners actually changed.', points: ['Share of explanations rated correct', 'Share of flagged proposals that planners change', 'Share of answers that needed correcting'] },
        { title: 'Is the work better?', text: 'How long each exception takes, how many are handled in a day, and how fast new planners reach full speed, compared with before the module.', points: ['Time per exception', 'Exceptions handled per planner per day', 'Weeks for a new planner to work unaided'] },
        { title: 'Do planners rely on it?', text: 'The share of suggestions accepted, and whether planners keep opening the module after the first weeks, show whether it earns trust or becomes another alert to ignore.' },
      ],
    },
  ],
}

/* RELEX: the projects on Abhishek's RELEX LinkedIn profile, expanded into case studies. */

export const relexRollout: DomainStudy = {
  key: 'fr',
  title: 'RELEX F&R Rollout for a Fresh Grocery Retailer',
  meta: ['KPMG', 'Feb 2025 – present'],
  summary:
    'An end-to-end RELEX Forecasting and Replenishment rollout for a grocery retailer with 3 distribution centres supplying about 300 stores, with a focus on fresh. I configured the machine-learning forecasting, moved store and DC replenishment from standard to advanced, and owned hypercare after go-live.',
  facts: [
    ['Scale', '3 DCs, about 300 stores'],
    ['Focus', 'Fresh and grocery'],
    ['AI in it', 'Machine-learning forecasts, adaptive parameters'],
    ['My role', 'Configuration, go-live, hypercare'],
  ],
  overview: { steps: ['Sales history', 'ML forecast', 'Adaptive order parameters', 'Store and DC orders', 'Weekly KPI review'], loop: 'Nightly runs checked, tickets traced to root cause' },
  intro: [
    {
      title: 'At a glance',
      text: 'Fresh products sell fast and spoil fast, so both empty shelves and waste cost money every day. The rollout had to forecast well, order well, and stay healthy after go-live.',
      points: [
        'Forecasting: pool models, automatic references for new products, model estimation',
        'Replenishment: store and DC, moved from standard to advanced',
        'Adaptive order parameters so safety stock follows the forecast',
        'Short DC stock shared by need and priority',
        'Hypercare: ticket root causes, nightly run checks, weekly KPI review',
      ],
    },
  ],
  chapters: [
    {
      name: 'Forecasting',
      detail: 'Machine learning, configured',
      title: 'Forecasting',
      lead: 'RELEX forecasts with machine learning. My job was to configure it so the models learn from the right data, including for products that have no history yet.',
      blocks: [
        { title: 'Pool models', text: 'Many fresh products sell too little, too irregularly, for a model of their own to be reliable. Pool models learn from groups of similar products and stores, so each one borrows strength from the rest.', diagram: { steps: [['Product A', 'Product B', 'Product C'], 'Pooled demand pattern', 'Forecast for each product'] } },
        { title: 'Automatic references for new products', text: 'A new product has no sales history to learn from. RELEX picks a similar existing product as its reference, so the new one starts with a sensible forecast instead of zero.', diagram: { steps: ['New product, no history', 'Similar product found', 'Reference history used', 'Forecast from day one'] } },
        { title: 'Model estimation', text: 'The models estimate how much seasonality, weekdays, promotions and price move demand for each group, so a planner can see what is driving the number.', diagram: { bar: [{ label: 'Baseline', detail: 'Normal demand', size: 4 }, { label: 'Weekday', detail: 'Fresh peaks', size: 1.5 }, { label: 'Season', detail: 'Holidays, weather', size: 1.5 }, { label: 'Promotions', detail: 'Planned campaigns', size: 2 }], total: 'Together they make the forecast' } },
      ],
    },
    {
      name: 'Replenishment',
      detail: 'Standard to advanced',
      title: 'Store and DC replenishment',
      lead: 'Replenishment started on the standard setup and moved to advanced once the basics were stable. Doing it in that order meant every problem had one cause, not two.',
      blocks: [
        { title: 'Standard first, then advanced', text: 'Going live on standard replenishment gave a stable baseline. Advanced features were switched on once planners trusted the basics.', diagram: { steps: ['Standard replenishment', 'Stable and trusted', 'Advanced replenishment'] } },
        { title: 'Adaptive order parameters', text: 'Fixed safety stock is too much in quiet weeks and too little in busy ones. Adaptive parameters make safety stock follow the forecast, which matters most for fresh, where extra stock turns into waste.', diagram: { chart: 'stock' }, decision: ['Safety stock that follows the forecast', 'For fresh products, a fixed buffer is wrong most of the time. Letting it move with demand cuts both waste and empty shelves.'] },
        { title: 'Sharing short DC stock', text: 'When a DC can’t cover every store, the stock it has is shared by need and priority, instead of first come, first served.', diagram: { steps: ['DC stock is short', ['Need: lowest cover first', 'Priority: key stores and products'], 'Stock shared fairly'] } },
      ],
    },
    {
      name: 'Hypercare',
      detail: 'After go-live',
      title: 'Hypercare',
      lead: 'Go-live is when the real data arrives. I owned hypercare until the system ran on its own.',
      blocks: [
        { title: 'Nightly run checks', text: 'Every morning starts with checking the nightly runs: did the jobs finish, did the data load, do the results look normal. Problems are fixed before planners start their day.', diagram: { steps: ['Nightly run', 'Jobs finished?', 'Data loaded?', 'Results look normal?', 'Planners start'] } },
        { title: 'Root cause, not workarounds', text: 'Each ticket is traced to its cause in the data or the setup and fixed there, so the same problem doesn’t come back next week.', diagram: { versus: ['Fix the data or setup behind the ticket', 'Patch the symptom each time'] } },
        { title: 'Weekly KPI review', text: 'Every week, the team reviews waste, availability, forecast bias and forecast accuracy together, so a change that helps one at the expense of another is caught early.', diagram: { bar: [{ label: 'Waste', detail: 'Fresh written off', size: 1 }, { label: 'Availability', detail: 'On the shelf', size: 1 }, { label: 'Bias', detail: 'Over or under', size: 1 }, { label: 'Accuracy', detail: 'How close', size: 1 }] } },
      ],
    },
    {
      name: 'Where AI fits',
      detail: 'And where people decide',
      title: 'Where AI fits',
      lead: 'The machine learning is only as good as the data and setup around it. Most of the work was making sure it learns the right lessons.',
      blocks: [
        { title: 'AI learns the patterns', text: 'Forecast models find seasonality, weekday and promotion patterns across thousands of products and 300 stores, which no team could do by hand.', diagram: { versus: ['Patterns across products and stores', 'Promotions, new products, local events'], labels: ['The model handles', 'People feed in'] } },
        { title: 'People feed it what it can’t know', text: 'Category managers know about promotions and new products before the data does. A routine gets their input into RELEX on time, so the model never has to guess.', diagram: { steps: ['Category manager plans a promotion', 'Input reaches RELEX on time', 'Forecast includes it', 'Right stock on day one'] } },
      ],
    },
    {
      name: 'What I traded off',
      detail: 'The choices, and what they cost',
      title: 'What I traded off',
      lead: 'Each decision favoured a system the retailer can run and upgrade over one that fits every wish on day one.',
      blocks: [
        { title: 'Standard setup over customisation', text: 'I kept to the standard setup and challenged customisations without a clear business reason. Some requests waited, and the solution stays supportable and upgradeable.', diagram: { versus: ['Standard setup, customise only with a reason', 'Customise every request'] } },
        { title: 'Standard before advanced', text: 'Going live on standard first took longer to reach advanced replenishment, but every problem could be traced to one cause.', diagram: { versus: ['Standard first, then advanced', 'Advanced from day one'] } },
      ],
    },
    {
      name: 'Measuring it',
      detail: 'The weekly review',
      title: 'How it is measured',
      lead: 'The rollout is measured every week on four numbers, read together.',
      blocks: [
        { title: 'Waste and availability', text: 'Fresh waste and shelf availability, side by side, so better availability never comes from simply holding more stock.' },
        { title: 'Forecast bias and accuracy', text: 'Whether forecasts run high or low, and how close they are, by product group and store.' },
        { title: 'Results from the rollout', text: 'Problems found and fixed along the way have their own case studies: the hypercare tickets, cutting nightly alerts from about 2,000 to about 50, and bringing fresh waste back from 15% to 8%.' },
      ],
    },
  ],
}

export const relexHypercare: DomainStudy = {
  key: 'hc',
  title: 'Hypercare: The Tickets I Solved',
  meta: ['KPMG', 'RELEX rollout, after go-live'],
  summary:
    'After go-live, the client depended on RELEX every morning for their orders. I handled the Jira tickets they raised: for each one I found the root cause (a wrong file, a wrong setting, or RELEX itself), fixed it or passed it to the right team, and closed it only after the next nightly run proved the fix.',
  facts: [
    ['Scale', '1.8 million product-locations'],
    ['Priority', 'Missing orders P1, fixed before the 07:30 cut-off'],
    ['AI angle', 'Most tickets were the ML forecast learning from bad inputs'],
    ['Tools', 'Jira, RELEX Connect logs, Confluence runbook'],
  ],
  overview: { steps: ['Ticket raised in Jira', 'In analysis: find the root cause', 'Fixed in test', 'Retest after the nightly run', 'Closed'] },
  intro: [
    {
      title: 'The tickets',
      text: 'Five tickets from hypercare, each traced from what the client saw to what actually caused it.',
      points: [
        'The nightly run was still running at 07:30',
        'Order proposals were wrong after a normal run',
        'The forecast was too high for salads in 4 stores',
        'A new product’s forecast was too low before its launch',
        '50 to 60 thousand product-locations were stuck on the fallback model',
      ],
    },
  ],
  chapters: [
    {
      name: 'How tickets ran',
      detail: 'Priorities and the morning check',
      title: 'How tickets ran',
      lead: 'Planners ordered every morning, so the ticket process was built around the order cut-off.',
      blocks: [
        { title: 'The morning check', text: 'At 05:30, before planners started, I checked that the nightly run had finished, that every data file had arrived, and that every active product had an order proposal. Problems were fixed before the 07:30 order cut-off.', diagram: { steps: ['05:30 nightly run finished?', 'All data files arrived?', 'Every product has a proposal?', 'Fix before 07:30 cut-off'] } },
        { title: 'Priority by what it stops', text: 'Anything that stopped orders going out was P1 and fixed the same morning. Wrong orders for one store came next. Dashboard and report issues were P3 and could wait a few days.', diagram: { bar: [{ label: 'P1', detail: 'Orders stopped: same morning', size: 3 }, { label: 'P2', detail: 'Wrong orders for a store', size: 2 }, { label: 'P3', detail: 'Dashboards and reports', size: 1.3 }], ends: ['Fix first', 'Can wait'] } },
        { title: 'Fix it myself, or pass it on', text: 'If the cause was a setting or configuration, I fixed it myself. A wrong or late file went back to the client to re-send, and a fault in RELEX itself went to RELEX support, which I followed up until the run was fixed.', diagram: { steps: ['Root cause', ['Setting: I fix it', 'File: client re-sends', 'RELEX itself: RELEX support'], 'Checked after the next run'] }, decision: ['Close a ticket only after the next nightly run', 'A fix that looks right in test can still fail on real data. Waiting one run before closing meant no ticket came back.'] },
      ],
    },
    {
      name: 'Run late at 07:30',
      detail: 'Ticket 1',
      title: 'Ticket 1: the nightly run was still running at 07:30',
      lead: 'Planners arrived to find the nightly run unfinished, with the order cut-off at 07:30.',
      blocks: [
        { title: 'Root cause', text: 'Two things could hold the run. One action was waiting for a file that never came, and that wait has no time limit. Or someone had triggered model estimation for all products at once, or many new products had come in, which makes estimation very long.', diagram: { steps: ['Run still going at 07:30', ['Action waiting for a missing file', 'Model estimation on every product'], 'Orders at risk'] } },
        { title: 'The fix', text: 'I stopped the waiting action by hand so the run could finish. For estimation, I split it: half the products this week, half the next, so no single night carries all of it.', diagram: { versus: ['Estimation split, 50% this week and 50% next', 'Every product estimated in one night'] } },
      ],
    },
    {
      name: 'Wrong orders',
      detail: 'Ticket 2',
      title: 'Ticket 2: order proposals were wrong',
      lead: 'The run finished normally, but the order proposals it produced were wrong.',
      blocks: [
        { title: 'Root cause', text: 'The stock balance file hadn’t been updated properly, so RELEX ordered against stock levels that weren’t true.', diagram: { steps: ['Stock file not updated', 'RELEX sees old stock', 'Order proposals wrong'] } },
        { title: 'The fix', text: 'The technical team re-uploaded the stock file, and we re-triggered the run or waited for the next one. Meanwhile, planners used the reserve order proposals so stores were still supplied.', diagram: { steps: ['Stock file re-uploaded', 'Run re-triggered', 'Reserve proposals used meanwhile', 'Correct orders'] } },
      ],
    },
    {
      name: 'Salads too high',
      detail: 'Ticket 3',
      title: 'Ticket 3: the forecast was too high for salads in 4 stores',
      lead: 'Four stores were getting far more salad than they sold, and salad doesn’t keep.',
      blocks: [
        { title: 'Root cause', text: 'Two causes were in play. A user had entered a corrected forecast, which always beats the system forecast. And the product sat in the wrong forecasting group, so other products in the group pulled its forecast up.', diagram: { steps: ['Salad forecast too high', ['Manual correction overriding the model', 'Wrong forecasting group'], 'Too much fresh stock'] } },
        { title: 'The fix', text: 'I removed the correction and moved the product to the right group. Both changes were tested in a dashboard first and accepted only once the forecast looked right.', diagram: { steps: ['Correction removed', 'Moved to the right group', 'Tested in a dashboard', 'Accepted'] } },
      ],
    },
    {
      name: 'New product too low',
      detail: 'Ticket 4',
      title: 'Ticket 4: a new product’s forecast was too low',
      lead: 'A new product was about to launch, and its launch stock depended on its forecast.',
      blocks: [
        { title: 'Root cause', text: 'The product borrowed its forecast from a reference product with a scaling factor of 0.25, so it copied only a quarter of the reference’s sales. The factor had been set for an earlier, smaller launch and never updated.', diagram: { bar: [{ label: '0.25', detail: 'Before: a quarter of the reference', size: 1 }, { label: '1.0', detail: 'Same as the reference', size: 4 }, { label: '1.25', detail: 'Agreed with the client', size: 5 }] } },
        { title: 'The fix', text: 'Together with the client, we raised the factor to 1, then to 1.25. The forecast matched what the client expected, and the right launch stock went out.', diagram: { steps: ['Factor 0.25 found', 'Raised to 1', 'Raised to 1.25 with the client', 'Right launch stock'] } },
      ],
    },
    {
      name: 'Stuck on fallback',
      detail: 'Ticket 5',
      title: 'Ticket 5: 50 to 60 thousand items were on the fallback model',
      lead: 'About 3% of 1.8 million product-locations were forecast with the fallback model, a simple average, instead of proper machine-learning models.',
      blocks: [
        { title: 'Root cause', text: 'I first checked whether they really had too little data. Most were new products on automatic references, which start on fallback. RELEX couldn’t find a reference for them because the price class was empty in the client’s master data.', diagram: { steps: ['New product', 'Automatic reference needed', 'Price class empty', 'No reference found', 'Stuck on fallback'] } },
        { title: 'The fix', text: 'I asked the client for the price class data. Once they sent it, RELEX found the references, and after the next nightly run those items moved to proper models.', diagram: { steps: ['Price class sent', 'References found', 'Next nightly run', 'Items on proper models'] } },
        { title: 'So it can’t happen silently again', text: 'Instead of looking for blame, we added a check for empty price classes to the data checks, so the problem is caught before it reaches the forecast.', diagram: { versus: ['A data check catches empty price classes', 'Find out from the next ticket'] } },
      ],
    },
    {
      name: 'Fewer tickets',
      detail: 'Fixing reasons, not tickets',
      title: 'Fewer tickets',
      lead: 'The best ticket is the one that never gets raised.',
      blocks: [
        { title: 'Fix the reason once', text: 'Most tickets were questions, not faults: why did it order this amount, or why has a new product no forecast. For each common reason, the fix is a one-page guide, a checklist for new product codes, or an alert before the store notices.', diagram: { steps: ['Sort tickets by reason', 'Pick the top reasons', 'Guide, checklist or alert', 'That ticket stops coming'], loop: 'Every month' } },
        { title: 'A runbook, so it never depends on one person', text: 'Every known issue went into a runbook in Confluence. Before handover, the client’s team handled tickets with us watching, so they could run RELEX without us.', diagram: { steps: ['Known issue', 'Runbook step in Confluence', 'Client team handles it', 'Handover'] } },
        { title: 'Where AI helps next', text: 'The safe, repetitive parts are good candidates for automation: checking data before import, the morning report, and sorting tickets by reason. Anything that changes live orders or settings still goes through a person.', diagram: { versus: ['Data checks, morning report, ticket sorting', 'Changes to live orders and settings'], labels: ['Automate', 'A person approves'] } },
      ],
    },
  ],
}

export const relexExceptions: DomainStudy = {
  key: 'ex',
  title: 'Exception-Based Planning: Alerts and Auto-Ordering',
  meta: ['KPMG', 'RELEX rollout'],
  summary:
    'Planners were getting about 2,000 alerts a night. I tuned the alert rules down to about 50 real ones, and set up auto-ordering so proposals within 30% of normal go out automatically while the rest are routed to a planner.',
  facts: [
    ['Before', 'About 2,000 alerts a night'],
    ['After', 'About 50 real alerts'],
    ['Automation', 'Auto-ordering within 30% of normal'],
    ['People', 'Planners and category managers, trained'],
  ],
  overview: { bar: [{ label: 'About 2,000 alerts', detail: 'Before: mostly noise', size: 6 }, { label: 'About 50', detail: 'After', size: 1.4 }], ends: ['Before', 'After'] },
  intro: [
    {
      title: 'At a glance',
      text: 'When everything is an alert, nothing is. The work turned a flood of alerts into a short list that needs a decision, and let routine orders go out on their own.',
      points: [
        'Alert rules tuned from about 2,000 a night to about 50',
        'Orders within 30% of normal sent automatically',
        'Everything else routed to a planner, before the cut-off',
        'Planners and category managers trained on the new way of working',
      ],
    },
  ],
  chapters: [
    {
      name: 'The problem',
      detail: '2,000 alerts a night',
      title: 'The problem',
      lead: 'Planners started every day with about 2,000 alerts. They couldn’t read them all, so the important ones got lost among the rest.',
      blocks: [
        { title: 'Too many alerts to act on', text: 'Most alerts were small deviations that needed no decision. Planners either skimmed them all or ignored them, and both meant real problems slipped through.', diagram: { steps: ['About 2,000 alerts', 'Planners skim or ignore', 'Real problems missed', 'Empty shelves or waste'] } },
      ],
    },
    {
      name: 'Tuning the alerts',
      detail: 'From 2,000 to 50',
      title: 'Tuning the alerts',
      lead: 'An alert should mean a planner needs to decide something. Each rule was tested against that.',
      blocks: [
        { title: 'Keep only alerts that need a decision', text: 'Rules that fired on small, harmless deviations were tightened or removed. What remained were alerts where a planner’s decision changes the outcome.', diagram: { steps: ['Every alert rule', 'Does it need a decision?', ['Yes: keep and sharpen', 'No: tighten or remove'], 'About 50 real alerts'] } },
        { title: 'The result', text: 'About 50 alerts a night, each one worth a planner’s time.', diagram: { bar: [{ label: 'About 2,000', detail: 'Before', size: 6 }, { label: 'About 50', detail: 'After', size: 1.4 }] } },
      ],
    },
    {
      name: 'Auto-ordering',
      detail: 'Routine goes out on its own',
      title: 'Auto-ordering',
      lead: 'Most order proposals are routine. They don’t need a person, as long as there is a clear line for when they do.',
      blocks: [
        { title: 'The 30% line', text: 'Order proposals within 30% of normal go out automatically. Anything further from normal goes to a planner, because a big change usually has a reason a person should check.', diagram: { bar: [{ label: 'Far below normal', detail: 'Planner reviews', size: 1 }, { label: 'Within 30% of normal', detail: 'Sent automatically', size: 3 }, { label: 'Far above normal', detail: 'Planner reviews', size: 1 }] }, decision: ['A simple percentage rule, not a black box', 'Planners can explain and trust a rule they can read. The line can move later, once the team sees how it performs.'] },
        { title: 'Before the cut-off', text: 'I worked daily with planners on order proposals and exceptions before the order cut-off, so nothing routed to them missed the delivery.', diagram: { steps: ['Night run', 'Routine orders sent', 'Exceptions to planners', 'Decided before the cut-off'] } },
      ],
    },
    {
      name: 'Changing how people work',
      detail: 'Training and trust',
      title: 'Changing how people work',
      lead: 'Fewer alerts only helps if planners trust that what they no longer see is handled.',
      blocks: [
        { title: 'Training planners and category managers', text: 'I trained planners and category managers on the new way of working: what the alerts mean, what auto-ordering does, and when to step in.', diagram: { steps: ['What an alert means', 'What auto-ordering handles', 'When to step in', 'Planners trust the list'] } },
      ],
    },
    {
      name: 'Where AI fits next',
      detail: 'Explaining the 50',
      title: 'Where AI fits next',
      lead: 'With the list down to 50, the next step is helping planners act on each one faster.',
      blocks: [
        { title: 'AI that explains each alert', text: 'An AI layer can read the forecast, stock and orders behind each alert, explain it in plain language, and suggest an action, while the planner decides. This is the job of the AI module case study.', diagram: { steps: ['Alert', 'AI reads the data behind it', 'Reason and suggested action', 'Planner decides'] } },
      ],
    },
  ],
}

export const relexWaste: DomainStudy = {
  key: 'fw',
  title: 'Fresh Waste Root Cause: Promotion Flagging',
  meta: ['KPMG', 'RELEX pilot'],
  summary:
    'In the pilot, fresh waste rose from 8% to 15%. I traced it to last summer’s promotions not being flagged in the sales history, so the forecast treated promotion peaks as normal demand. After the promotions were marked, waste was back to 8% within two weeks.',
  facts: [
    ['Problem', 'Fresh waste rose from 8% to 15%'],
    ['Cause', 'Unflagged promotions in sales history'],
    ['Result', 'Back to 8% within two weeks'],
    ['AI angle', 'A model learning the wrong lesson'],
  ],
  overview: { steps: ['Promotions not flagged', 'Peaks look like normal demand', 'Forecast too high', 'Over-ordering', 'Waste 8% → 15%'] },
  intro: [
    {
      title: 'At a glance',
      text: 'A machine-learning forecast learns from history. If the history is wrong, the model learns the wrong lesson, and in fresh that turns straight into waste.',
      points: [
        'Waste nearly doubled in the pilot, from 8% to 15%',
        'Cause: last summer’s promotions weren’t marked in the sales history',
        'Fix: flag the promotions, so the model separates them from normal demand',
        'Waste back to 8% within two weeks',
        'A routine with category managers so it doesn’t happen again',
      ],
    },
  ],
  chapters: [
    {
      name: 'The symptom',
      detail: 'Waste nearly doubled',
      title: 'The symptom',
      lead: 'During the pilot, fresh waste rose from 8% to 15%. Too much stock was arriving for what actually sold.',
      blocks: [
        { title: 'Over-ordering on fresh', text: 'Orders were consistently higher than sales for fresh products, and fresh can’t wait to be sold later.', diagram: { bar: [{ label: '8%', detail: 'Before the pilot', size: 8 }, { label: '15%', detail: 'During the pilot', size: 15 }] } },
      ],
    },
    {
      name: 'Finding the cause',
      detail: 'Following the numbers back',
      title: 'Finding the cause',
      lead: 'Orders come from forecasts, and forecasts come from history. I followed the problem back step by step until it stopped.',
      blocks: [
        { title: 'Working back through the chain', text: 'The order parameters were fine, so the orders were following a forecast that was too high. The forecast was too high because its history showed summer peaks as normal demand.', diagram: { steps: ['Waste too high', 'Orders too high', 'Forecast too high', 'History shows false peaks', 'Promotions not flagged'] } },
        { title: 'Why the model got it wrong', text: 'The model had no way to know those peaks came from promotions. Without the flag, it learned that summer demand is simply that high, and forecast it again.', diagram: { versus: ['Peak marked as a promotion: model ignores it as normal demand', 'Peak unmarked: model learns it as normal demand'], labels: ['Flagged', 'Unflagged'] } },
      ],
    },
    {
      name: 'The fix',
      detail: 'Flag the promotions',
      title: 'The fix',
      lead: 'The fix was in the data, not the model. Once last summer’s promotions were marked, the forecast corrected itself.',
      blocks: [
        { title: 'Mark the promotions', text: 'Last summer’s promotions were flagged in the sales history, so the model separated promotion uplift from normal demand.', diagram: { steps: ['Promotions flagged in history', 'Model re-learns normal demand', 'Forecast comes down', 'Orders match sales'] } },
        { title: 'Back to 8% in two weeks', text: 'Within two weeks of marking the promotions, fresh waste was back to 8%.', diagram: { bar: [{ label: '15%', detail: 'Before the fix', size: 15 }, { label: '8%', detail: 'Two weeks later', size: 8 }] }, decision: ['Fix the data, not the forecast', 'Overriding the forecast by hand would have hidden the problem and repeated it next summer. Fixing the history fixed every forecast built on it.'] },
      ],
    },
    {
      name: 'Keeping it fixed',
      detail: 'A routine, not a one-off',
      title: 'Keeping it fixed',
      lead: 'The same thing would happen again with the next promotion or new product, unless the input arrived on time.',
      blocks: [
        { title: 'A routine with category managers', text: 'Category managers now send promotion and new-product input to RELEX on a set routine, before it can distort the forecast.', diagram: { steps: ['Category manager plans', 'Input sent on schedule', 'Flagged in RELEX', 'Forecast stays right'], loop: 'Every promotion and new product' } },
        { title: 'The lesson for AI', text: 'A model can only learn what the data tells it. The biggest gains often come from fixing what goes in, not from changing the model.', diagram: { versus: ['Check the data the model learns from', 'Tune the model first'] } },
      ],
    },
  ],
}

export const relexSku: DomainStudy = {
  key: 'sku',
  title: 'SKU Recode: Sales History Migration',
  meta: ['KPMG', 'RELEX rollout'],
  summary:
    'About 1,500 products were given new codes during the rollout. Without action, RELEX would have treated them as brand-new items and their forecasts would have restarted from zero. I moved their sales history across to the new codes, so forecasting carried on from real demand.',
  facts: [
    ['Scale', 'About 1,500 SKUs recoded'],
    ['Risk', 'Forecasts restarting from zero'],
    ['Fix', 'History moved to the new codes'],
    ['AI angle', 'Avoiding a cold start for the models'],
  ],
  overview: { steps: ['Old SKU code', 'Recode mapping', 'Sales history moved', 'New SKU code', 'Forecast continues'] },
  intro: [
    {
      title: 'At a glance',
      text: 'To a forecasting model, a product with a new code is a stranger. Moving the history across meant the models kept everything they had learned.',
      points: [
        'About 1,500 products got new codes mid-rollout',
        'Without history, their forecasts would start from zero',
        'Sales history moved from each old code to its new one',
        'No cold start on established products',
      ],
    },
  ],
  chapters: [
    {
      name: 'The risk',
      detail: 'A cold start on 1,500 products',
      title: 'The risk',
      lead: 'A new code looks like a new product. For established products, that would throw away years of learning.',
      blocks: [
        { title: 'What would have happened', text: 'RELEX would see 1,500 new items with no history. Their forecasts would restart from zero or from rough references, and orders would be wrong until enough new sales built up.', diagram: { steps: ['Product recoded', 'Looks brand new', 'No history', 'Forecast from zero', 'Wrong orders for weeks'] } },
      ],
    },
    {
      name: 'The migration',
      detail: 'Old code to new code',
      title: 'The migration',
      lead: 'Each old code was mapped to its new one, and the sales history moved across.',
      blocks: [
        { title: 'Map, move, check', text: 'A mapping from old codes to new ones drove the move. Every product was checked afterwards to confirm its history arrived complete.', diagram: { steps: ['Old-to-new mapping', 'History moved', 'Totals checked per product', 'Forecasts run on the new codes'] } },
        { title: 'History versus a reference', text: 'RELEX can give new products a reference product to borrow from, but a product’s own history is always better than a lookalike’s.', diagram: { versus: ['The product’s own history, moved across', 'A similar product as a reference'] }, decision: ['Move the real history, don’t rely on references', 'References are made for truly new products. These were established products with years of their own demand, which no reference could match.'] },
      ],
    },
    {
      name: 'Why it matters for AI',
      detail: 'Models need memory',
      title: 'Why it matters for AI',
      lead: 'Machine-learning forecasts are only as good as their history. Master data changes are where that history is most easily lost.',
      blocks: [
        { title: 'Protect what the model has learned', text: 'Any change to product codes, stores or hierarchies can cut a model off from its past. Treating history migration as part of every master data change protects the forecast.', diagram: { steps: ['Master data change', 'Check history is linked', 'Move it if not', 'Model keeps learning'] } },
      ],
    },
  ],
}

export const officeSupply: DomainStudy = {
  key: 'off',
  title: 'New-Office Supply Rollout: 650 Offices, 2 Warehouses',
  meta: ['Real', 'Mar 2023 – Dec 2024'],
  summary:
    'Supply planning for about 650 offices served from 2 warehouses, using Excel and an in-house tool. When about 150 new offices were added, I brought in third-party suppliers, delivered in lots, and planned the new offices from similar ones so they were supplied in their first week.',
  facts: [
    ['Scale', 'About 650 offices, 2 warehouses'],
    ['Tools', 'Excel and an in-house tool'],
    ['Challenge', 'About 150 new offices added'],
    ['Result', 'Every office supplied, new ones in week one'],
  ],
  overview: { steps: ['Demand per office', 'Reorder levels', 'Warehouse stock', ['Own stock', 'Third-party suppliers'], 'Offices supplied'] },
  intro: [
    {
      title: 'At a glance',
      text: 'The same planning ideas as RELEX, done by hand: forecast each location, set reorder levels, and manage suppliers, then scale it when the network suddenly grew.',
      points: [
        'Demand planned per office, with reorder levels and vendor management',
        'About 150 new offices supplied using third-party suppliers',
        'Deliveries in lots: 50%, then 25%, then 25%',
        'New offices planned from similar ones, supplied in their first week',
        'The plan supported the decision to expand warehouse capacity',
      ],
    },
  ],
  chapters: [
    {
      name: 'The network',
      detail: '650 offices, 2 warehouses',
      title: 'The network',
      lead: 'About 650 offices drew supplies from 2 warehouses. Each office needed its own demand plan and reorder level.',
      blocks: [
        { title: 'Planning each office', text: 'Demand was planned per office, reorder levels were set so offices didn’t run out, and vendors were managed to keep the warehouses stocked.', diagram: { steps: ['Office demand', 'Reorder level', 'Warehouse picks', 'Office supplied'] } },
      ],
    },
    {
      name: 'Growth',
      detail: '150 new offices',
      title: 'Adding 150 offices',
      lead: 'About 150 new offices were added at once, more than the warehouses could supply from their own stock.',
      blocks: [
        { title: 'Third-party suppliers for the extra', text: 'I brought in third-party suppliers for the extra quantity, so the existing offices kept their supply while the new ones were stocked.', diagram: { steps: ['Extra demand', ['Warehouse stock: existing offices', 'Third-party suppliers: the extra'], 'Every office supplied'] } },
        { title: 'Delivering in lots', text: 'Deliveries went out in lots, 50% first, then 25%, then 25%, so every office got enough to start and the rest followed as stock arrived.', diagram: { bar: [{ label: '50%', detail: 'First lot', size: 50 }, { label: '25%', detail: 'Second lot', size: 25 }, { label: '25%', detail: 'Third lot', size: 25 }] }, decision: ['Partial lots for everyone over full lots for some', 'Sending everything to the first offices would have left others with nothing. Lots meant every office could start on time.'] },
      ],
    },
    {
      name: 'No history',
      detail: 'Planning from lookalikes',
      title: 'Planning offices with no history',
      lead: 'New offices had no order history, so there was nothing to forecast from.',
      blocks: [
        { title: 'Similar offices as a reference', text: 'Each new office was planned from similar existing offices, by size and type, so it got supplies in its first week instead of waiting for history to build up.', diagram: { steps: ['New office, no history', 'Similar offices found', 'Their demand used as a starting plan', 'Supplied in week one'] } },
        { title: 'The same idea RELEX automates', text: 'This is what RELEX does with automatic references for new products. Doing it by hand first is why the idea made sense in the RELEX rollout later.', diagram: { versus: ['Automatic references in RELEX', 'Lookalike offices, chosen in Excel'], labels: ['Later, at KPMG', 'Here, at Real'] } },
      ],
    },
    {
      name: 'The outcome',
      detail: 'And where AI would help',
      title: 'The outcome',
      lead: 'Every office was supplied, and the plan showed where the network needed more room.',
      blocks: [
        { title: 'Supporting the warehouse decision', text: 'The demand plan showed how much the warehouses would need to hold as the network grew, which supported the later decision to expand warehouse capacity.', diagram: { steps: ['Demand plan', 'Capacity needed', 'Warehouse expansion decided'] } },
        { title: 'Where AI would help', text: 'With Excel and an in-house tool, every reference and reorder level was set by hand. A machine-learning planning system would pick references and adjust reorder levels automatically, leaving people the supplier decisions.', diagram: { versus: ['References and reorder levels', 'Suppliers, lots, capacity'], labels: ['AI could handle', 'People decide'] } },
      ],
    },
  ],
}

// Portfolio 4 presents these as portfolio projects, not KPMG client work.
const powerMeta = combined ? 'Portfolio project' : 'KPMG India'

/* Power Apps: the projects on Abhishek's Power Platform LinkedIn profile, expanded into case studies. */

export const pmApp: DomainStudy = {
  key: 'pm',
  title: 'AI Project Management App',
  meta: [powerMeta, 'Power Apps, Copilot Studio'],
  summary:
    'A Power Apps, Dataverse and SharePoint app for projects, tasks, timesheets and approvals. A Copilot Studio agent answers the questions managers ask most, such as what is overdue and who is blocked, and Power Automate sends the reminders nobody wants to send by hand.',
  facts: [
    ['Platform', 'Power Apps, Dataverse, SharePoint'],
    ['AI in it', 'Copilot Studio agent for status questions'],
    ['Automation', 'Power Automate reminders and approvals'],
    ['Users', 'Project managers, teams, approvers'],
  ],
  overview: { steps: ['Projects and tasks', 'Timesheets', 'Approvals', 'Copilot agent answers', 'Reminders sent'], loop: 'Status stays current without anyone chasing it' },
  intro: [
    {
      title: 'At a glance',
      text: 'Project status used to live in spreadsheets, email threads and people’s heads. Now it lives in one app, and anyone can ask the agent instead of asking a colleague.',
      points: [
        'One place for projects, tasks, timesheets and approvals',
        'Records in Dataverse, files in SharePoint',
        'An agent that answers “what’s overdue?” and “who is blocked?” from live data',
        'Reminders and approvals handled by Power Automate',
      ],
    },
  ],
  chapters: [
    {
      name: 'The problem',
      detail: 'Status lived in people’s heads',
      title: 'Status lived in people’s heads',
      lead: 'Plans sat in Excel, timesheets came by email and approvals waited in inboxes. Managers spent their time asking for status instead of acting on it.',
      blocks: [
        { title: 'Three tools, no single picture', text: 'Each part of a project lived somewhere different, so answering a simple question meant opening all of them and asking around.', diagram: { steps: [['Excel plans', 'Email timesheets', 'Inbox approvals'], 'Manager chases status', 'Answers arrive late'] } },
        { title: 'The questions managers actually ask', text: 'Most status questions were the same handful, asked every week. That repetition is what made them a good job for an agent.', points: ['What is overdue?', 'Who is blocked, and on what?', 'Whose timesheet is missing?', 'What is waiting for my approval?'] },
      ],
    },
    {
      name: 'The data model',
      detail: 'Dataverse and SharePoint',
      title: 'The data model',
      lead: 'The agent can only answer well if the data is structured well, so the work started with the tables, not the screens.',
      blocks: [
        { title: 'One project, everything linked', text: 'Tasks, timesheets and approvals all point back to a project, so one view can show where a project stands and the agent can answer across all of it.', diagram: { steps: ['Project', ['Tasks', 'Timesheets', 'Approvals'], 'One project view'] } },
        { title: 'Records in Dataverse, files in SharePoint', text: 'Structured records go in Dataverse, where they can be filtered, secured and queried. Documents stay in SharePoint, where people already keep and share them.', diagram: { versus: ['Projects, tasks, timesheets, approvals', 'Documents and attachments'], labels: ['Dataverse holds', 'SharePoint holds'] } },
        { title: 'Each role sees its own work', text: 'Team members see their tasks and timesheets, project managers see their projects, and approvers see what is waiting on them.', diagram: { bar: [{ label: 'Team member', detail: 'Own tasks and timesheets', size: 1 }, { label: 'Project manager', detail: 'Their projects', size: 2 }, { label: 'Approver', detail: 'Items waiting on them', size: 1.3 }] } },
      ],
    },
    {
      name: 'The Copilot agent',
      detail: 'Ask instead of searching',
      title: 'The Copilot agent',
      lead: 'Instead of building another report, a Copilot Studio agent answers status questions in plain language, straight from the live data.',
      blocks: [
        { title: 'Ask, don’t search', text: 'A manager asks what is overdue and gets a list with owners and due dates, each linked to its task.', diagram: { steps: ['“What’s overdue?”', 'Agent queries Dataverse', 'List with owners and dates', 'Open the task'] } },
        { title: 'Grounded in live data', text: 'Answers are built from Dataverse records at the moment of asking, within the user’s own permissions, so they are never out of date and never show what the user couldn’t open.', diagram: { steps: ['Question', 'User’s permissions', 'Live Dataverse records', 'Answer with links'] } },
        { title: 'Knowing its limits', text: 'When a question goes beyond the project data, the agent says so instead of guessing, and points to where the answer might be.', diagram: { versus: ['“I can’t see that,” and where to look', 'A guessed answer'] }, decision: ['The agent answers; people change the work', 'Status questions are safe to automate, but reassigning or closing tasks changes someone’s workload. Those actions stay with people, one click from the answer.'] },
      ],
    },
    {
      name: 'Automation',
      detail: 'Reminders and approvals',
      title: 'Automation',
      lead: 'Chasing people is the least valuable part of managing a project. Power Automate does it on a schedule, so managers don’t have to.',
      blocks: [
        { title: 'Reminders that run themselves', text: 'A daily flow checks for tasks due soon and overdue, reminds the owner, and escalates to the project manager if something stays overdue.', diagram: { steps: ['Task due soon', 'Power Automate checks daily', 'Reminder to the owner', 'Escalate if still overdue'] } },
        { title: 'Approvals in one tap', text: 'Submitted timesheets and requests go to the right approver, who approves or returns them with a comment, and the status updates everywhere.', diagram: { steps: ['Timesheet submitted', 'Approver notified', 'Approve or return', 'Status updated'], loop: 'Returned items go back with a comment' } },
      ],
    },
    {
      name: 'What I traded off',
      detail: 'The choices, and what they cost',
      title: 'What I traded off',
      lead: 'Each decision kept the app simple enough for every team to actually use.',
      blocks: [
        { title: 'Agent answers, people act', text: 'The agent could close or reassign tasks, but that would change people’s work without them knowing. It answers and links instead.', diagram: { versus: ['Agent answers and links to the task', 'Agent edits tasks by itself'] } },
        { title: 'Files stay in SharePoint', text: 'Storing files in Dataverse would keep everything in one place, but SharePoint is cheaper for files and already familiar to every team.', diagram: { versus: ['Files in SharePoint', 'Files in Dataverse'] } },
        { title: 'A few reminders, not many', text: 'Only due-soon and overdue reminders are sent. More alerts would be ignored, and then the important ones would be too.', diagram: { versus: ['Due-soon and overdue only', 'An alert for every change'] } },
      ],
    },
    {
      name: 'Measuring it',
      detail: 'How I’d know it worked',
      title: 'How I’d know it worked',
      lead: measuresLead,
      blocks: [
        { title: 'Less time chasing status', text: 'How many status questions go to the agent instead of a colleague, and how often its answers are opened and used.' },
        { title: 'Timesheets and approvals on time', text: 'The share of timesheets submitted on time, and how long approvals wait.' },
        { title: 'Fewer overdue tasks', text: 'Overdue tasks per project over time, after reminders started running.' },
      ],
    },
  ],
}

export const complexApp: DomainStudy = {
  key: 'cx',
  title: 'Complex Power App Solution',
  meta: [powerMeta, 'Canvas app on Dataverse'],
  summary:
    'A multi-screen canvas app on Dataverse with role-based screens and security, delegation-safe Power Fx over large tables, a PCF control for bulk editing, and Power Automate driving multi-level approvals and notifications. The hard part was making it correct and fast at scale.',
  facts: [
    ['Platform', 'Canvas app, Dataverse'],
    ['Built with', 'Power Fx, PCF, Power Automate'],
    ['Scale', 'Large tables, delegation-safe'],
    ['Users', 'Several roles, each with its own screens'],
  ],
  overview: { steps: ['User signs in', 'Role decides the screens', 'Work on large tables', 'Bulk edit with PCF', 'Multi-level approval'] },
  intro: [
    {
      title: 'At a glance',
      text: 'Small Power Apps can get away with shortcuts. This one had several roles, large tables and approval chains, so every shortcut would have shown up as wrong data, slow screens or a security gap.',
      points: [
        'Screens and data both secured by role',
        'Queries written so Dataverse filters every row, not just the first few',
        'A code component for editing many rows at once',
        'Approvals with several levels, and notifications at each one',
      ],
    },
  ],
  chapters: [
    {
      name: 'Roles and security',
      detail: 'One app, several jobs',
      title: 'Roles and security',
      lead: 'Different people use the same app for different jobs. Each role needed its own screens, and the data had to be protected even if someone found a way past a screen.',
      blocks: [
        { title: 'One app, several roles', text: 'The app checks the user’s role when it opens and shows only the screens for that job, so nobody wades through screens they never use.', diagram: { bar: [{ label: 'Requester', detail: 'Raise and track', size: 1.2 }, { label: 'Reviewer', detail: 'Check and edit', size: 1.5 }, { label: 'Manager', detail: 'Approve', size: 1.2 }, { label: 'Admin', detail: 'Set up and fix', size: 1 }] } },
        { title: 'Security in the data, not just the screens', text: 'Hiding a button isn’t security. Dataverse security roles decide which records each person can read or change, so the rules hold wherever the data is opened.', diagram: { versus: ['Dataverse security roles on the records', 'Hidden screens and buttons only'] } },
      ],
    },
    {
      name: 'Performance at scale',
      detail: 'Delegation-safe Power Fx',
      title: 'Performance at scale',
      lead: 'On large tables, a canvas app can return wrong results without any error. Avoiding that was the main technical design work.',
      blocks: [
        { title: 'Why delegation matters', text: 'When a Power Fx query can’t be delegated, Power Apps only checks the first few hundred or few thousand rows on the device. On a large table, the results are silently incomplete. Every query was written so Dataverse does the filtering on every row.', diagram: { versus: ['Dataverse filters every row', 'Only the first rows are checked'], labels: ['Delegable query', 'Non-delegable query'] } },
        { title: 'How a screen loads', text: 'Screens ask only for the rows and columns they show, a page at a time, so they stay fast as the tables grow.', diagram: { steps: ['Screen asks', 'Dataverse filters all rows', 'Only one page returns', 'Fast screen'] } },
        { title: 'Patterns used', text: 'A few habits kept every query correct and quick.', points: ['Filter and search with delegable functions on indexed columns', 'Calculate values in Dataverse instead of in the app', 'Load only the columns a screen shows', 'Page through results instead of loading everything'] },
      ],
    },
    {
      name: 'Bulk editing',
      detail: 'A PCF control',
      title: 'Bulk editing with a PCF control',
      lead: 'Editing hundreds of rows one form at a time was the biggest drain on people’s time.',
      blocks: [
        { title: 'Edit many rows at once', text: 'A PCF code component gives a grid where people select rows, edit them in place, and save in one batch, with validation before anything is written.', diagram: { steps: ['Select rows', 'Edit in the grid', 'Validate', 'Save in one batch'] }, decision: ['A PCF control instead of a gallery of text inputs', 'Galleries full of inputs get slow and hard to validate at this scale. A code component handles many rows smoothly and keeps the validation in one place.'] },
      ],
    },
    {
      name: 'Approvals',
      detail: 'Several levels',
      title: 'Multi-level approvals',
      lead: 'Some requests needed more than one approver. Power Automate moves each request through the levels and tells everyone involved where it stands.',
      blocks: [
        { title: 'The approval chain', text: 'Each level approves or returns the request. A returned request goes back with a reason, so the requester knows exactly what to fix.', diagram: { steps: ['Request submitted', 'First approver', 'Second approver', 'Final approval', 'Requester notified'], loop: 'Returned requests go back with a reason' } },
        { title: 'Notifications at every step', text: 'Approvers are told when something is waiting for them, and requesters are told when it moves, so nobody has to ask.', diagram: { steps: ['Status changes', 'Power Automate', ['Approver notified', 'Requester notified']] } },
      ],
    },
    {
      name: 'Where AI fits next',
      detail: 'Foundations for an agent',
      title: 'Where AI fits next',
      lead: 'This app isn’t AI-driven today. Its foundations are exactly what an AI agent needs to be useful and safe.',
      blocks: [
        { title: 'Ready for an agent', text: 'Clean tables, security on the records, and approvals stored as data mean an agent could answer and act within the same rules as a person.', diagram: { steps: ['Clean Dataverse tables', 'Security roles', 'Approvals as records', 'A safe Copilot agent'] } },
        { title: 'Where AI would help first', text: 'The first AI features would save approvers and requesters time without making decisions for them.', points: ['Summarising a request for each approver', 'Answering “where is my request?” in Teams', 'Flagging unusual bulk edits before they are saved'] },
      ],
    },
    {
      name: 'What I traded off',
      detail: 'The choices, and what they cost',
      title: 'What I traded off',
      lead: 'Each decision chose correctness and upkeep over speed of building.',
      blocks: [
        { title: 'Canvas over model-driven', text: 'Model-driven apps are quicker to set up, but role-based screens and a custom flow needed a canvas app.', diagram: { versus: ['Canvas app with role-based screens', 'Standard model-driven forms'] } },
        { title: 'Code only where it pays', text: 'A PCF control is code someone has to maintain. It is used for bulk editing alone, and everything else stays in low code the team can change.', diagram: { versus: ['PCF for bulk editing only', 'Custom code across the app'] } },
      ],
    },
  ],
}

export const claimApp: DomainStudy = {
  key: 'dc',
  title: 'Damage Claim App with AI Intake',
  meta: [powerMeta, 'Power Apps, AI Builder'],
  summary:
    'A canvas app for field staff to capture photos and claim details on site. AI Builder document processing reads invoices and forms, Power Automate routes approvals, and a Copilot Studio agent gives claimants status updates without a phone call.',
  facts: [
    ['Platform', 'Canvas app, Power Automate, Copilot Studio'],
    ['AI in it', 'AI Builder reads documents; an agent gives status'],
    ['Users', 'Field staff, approvers, claimants'],
    ['Flow', 'Capture, read, approve, update'],
  ],
  overview: { steps: ['Field staff capture photos and details', 'AI Builder reads documents', 'Approvals routed', 'Claimant asks the agent'] },
  intro: [
    {
      title: 'At a glance',
      text: 'AI sits at both ends of the claim: reading documents when a claim comes in, and answering claimants while it is processed. People stay in charge of the money in between.',
      points: [
        'Claims captured on site, with photos, in one guided flow',
        'Invoice and form fields read by AI Builder, then confirmed by staff',
        'Approvals routed by Power Automate according to the amount',
        'Claimants get status from an agent instead of calling',
      ],
    },
  ],
  chapters: [
    {
      name: 'The claim journey',
      detail: 'Where time was lost',
      title: 'The claim journey',
      lead: 'Before the app, a claim passed through phones, paper, retyping and email, and claimants called to find out where it was.',
      blocks: [
        { title: 'Paper and retyping', text: 'Photos sat on personal phones, details were written on paper, and someone retyped everything in the office. Each hand-off added delay and errors.', diagram: { steps: ['Photos on phones', 'Details on paper', 'Retyped in the office', 'Approved by email', 'Claimant calls for status'] } },
      ],
    },
    {
      name: 'Field capture',
      detail: 'Built for the site',
      title: 'Field capture',
      lead: 'Field staff capture a claim where the damage is, one step at a time, so nothing is missed and nothing is retyped.',
      blocks: [
        { title: 'One claim, step by step', text: 'The app walks staff through the claim type, photos, details and documents. Large buttons and short steps work on a phone, on site.', diagram: { steps: ['Claim type', 'Photos', 'Details', 'Documents', 'Submit'] } },
      ],
    },
    {
      name: 'AI intake',
      detail: 'Reading the documents',
      title: 'AI intake',
      lead: 'Typing figures from invoices and forms was slow and error-prone. AI Builder reads them, and people check what it read.',
      blocks: [
        { title: 'Reading invoices and forms', text: 'AI Builder document processing pulls the vendor, date, amount and line items from a photo of an invoice or claim form and fills in the claim.', diagram: { steps: ['Photo of invoice or form', 'AI Builder extracts fields', 'Fields pre-filled', 'Staff confirm'] } },
        { title: 'Confidence on every field', text: 'Each extracted field comes with a confidence score. Low-confidence fields are highlighted, so staff check those first instead of rereading everything.', diagram: { bar: [{ label: 'High confidence', detail: 'Accepted', size: 3 }, { label: 'Medium', detail: 'Check it', size: 1.5 }, { label: 'Low', detail: 'Type it in', size: 1 }] }, decision: ['Staff confirm every extracted amount', 'A misread amount becomes a wrong payout. Confirming takes seconds, and the AI never decides what anyone is paid.'] },
      ],
    },
    {
      name: 'Approvals',
      detail: 'Routed by amount',
      title: 'Approvals',
      lead: 'Power Automate sends each claim to the right approver, with the evidence attached.',
      blocks: [
        { title: 'Routing by amount', text: 'Smaller claims need one approver, and larger ones need two. The rule runs on every claim the same way.', diagram: { steps: ['Claim submitted', ['Under the limit: one approver', 'Over the limit: two approvers'], 'Decision recorded'] } },
        { title: 'The evidence in one place', text: 'Approvers see the photos, the extracted fields and the original document side by side, so they decide without asking for anything.', diagram: { steps: [['Photos', 'Extracted fields', 'Original document'], 'Approver decides'] } },
      ],
    },
    {
      name: 'Claimant updates',
      detail: 'An agent for status',
      title: 'Claimant updates',
      lead: 'Most calls from claimants were the same question: where is my claim? A Copilot Studio agent answers it any time.',
      blocks: [
        { title: 'Status without a phone call', text: 'The claimant asks the agent, which reads the claim’s current status and explains it in plain language, handing over to a person when needed.', diagram: { steps: ['Claimant asks', 'Agent reads the claim status', 'Plain-language update', 'Hands off to a person if needed'] } },
        { title: 'What the agent won’t do', text: 'The agent only informs. Anything that changes a claim stays with people.', points: ['It never approves or changes a claim', 'It only discusses the claimant’s own claim', 'It hands disputes to a person'] },
      ],
    },
    {
      name: 'Measuring it',
      detail: 'How I’d know it worked',
      title: 'How I’d know it worked',
      lead: measuresLead,
      blocks: [
        { title: 'Faster intake', text: 'Time from the damage to a submitted claim, and how many extracted fields staff have to correct.' },
        { title: 'Faster decisions', text: 'Time from submission to approval, by claim size.' },
        { title: 'Fewer status calls', text: 'Status questions answered by the agent, and how many still need a person.' },
      ],
    },
  ],
}

export const mcpAgent: DomainStudy = {
  key: 'mcp',
  title: 'MCP-Powered Copilot Agent',
  meta: [powerMeta, 'Copilot Studio, MCP'],
  summary:
    'A Copilot Studio agent that calls business systems through an MCP server and custom connectors, so staff can look things up and make updates from Teams instead of opening each system. The design work was making an agent that acts safely, not just one that talks.',
  facts: [
    ['Platform', 'Copilot Studio, Microsoft Teams'],
    ['Integration', 'MCP server, custom connectors'],
    ['AI in it', 'An agent that looks up and updates records'],
    ['Users', 'Staff working in Teams'],
  ],
  overview: { steps: ['Staff ask in Teams', 'Copilot Studio agent', 'MCP server and connectors', ['Lookups', 'Updates'], 'Answer in the chat'] },
  intro: [
    {
      title: 'At a glance',
      text: 'Small tasks, such as checking an order or changing a date, meant opening another system every time. The agent brings those tasks into the chat people already have open.',
      points: [
        'Lookups and updates from Teams, in plain language',
        'Tools discovered from an MCP server, plus custom connectors',
        'Every update shown and confirmed before it runs',
        'The agent acts with the user’s own permissions',
      ],
    },
  ],
  chapters: [
    {
      name: 'Why an agent',
      detail: 'Too many systems for small tasks',
      title: 'Why an agent',
      lead: 'People lost minutes, many times a day, switching systems for small tasks.',
      blocks: [
        { title: 'Too many systems for small tasks', text: 'A simple question meant opening the right system, signing in, finding the screen, and searching. Most of the effort went into getting there.', diagram: { steps: ['Simple question', ['ERP', 'CRM', 'Internal tools'], 'Several screens and sign-ins'] } },
        { title: 'Teams is where people already work', text: 'Asking in a chat that is already open removes every step before the answer.', diagram: { versus: ['Ask in the chat already open', 'Open the system and find the screen'], labels: ['With the agent', 'Before'] } },
      ],
    },
    {
      name: 'How MCP works here',
      detail: 'Tools the agent can call',
      title: 'How MCP works here',
      lead: 'MCP, the Model Context Protocol, gives the agent a standard way to find and call tools, so new abilities can be added without rebuilding the agent.',
      blocks: [
        { title: 'One protocol for many tools', text: 'The MCP server lists the tools it offers, each with a name, a description and the inputs it needs. The agent picks the right tool for the request and calls it. A new tool on the server is available to the agent straight away.', diagram: { steps: ['Agent', 'MCP server lists its tools', 'Agent picks a tool', 'Tool calls the business system', 'Result back to the agent'] } },
        { title: 'Custom connectors where needed', text: 'Systems without an MCP server are reached through custom connectors with a fixed set of actions.', diagram: { versus: ['Many tools, discovered at run time', 'One system, fixed actions'], labels: ['MCP server', 'Custom connector'] } },
      ],
    },
    {
      name: 'Lookups and updates',
      detail: 'Reading is easy, writing needs care',
      title: 'Lookups and updates',
      lead: 'Reading data and changing it carry very different risks, so they are designed differently.',
      blocks: [
        { title: 'Lookups', text: 'A lookup runs straight away and answers with the details the person asked for.', diagram: { steps: ['“Status of order 1042?”', 'Lookup tool', 'Order system', 'Answer with details'] } },
        { title: 'Updates need a confirm', text: 'Before any change, the agent shows exactly what it will do and waits for the person to confirm. Only then does the update run, and it leaves a record.', diagram: { steps: ['“Move delivery to Friday”', 'Agent shows the change', 'Person confirms', 'Update tool runs', 'Done, and recorded'] } },
      ],
    },
    {
      name: 'Guardrails',
      detail: 'An agent that acts safely',
      title: 'Guardrails',
      lead: 'An agent that can change business data needs limits designed in from the start.',
      blocks: [
        { title: 'Confirm before any write', text: 'A misunderstood request should cost a “no”, not a wrong record.', diagram: { versus: ['Show the change, then confirm', 'Write straight away'] } },
        { title: 'Act as the user', text: 'Tool calls run with the signed-in person’s identity and permissions, so the agent can never do something that person couldn’t do themselves.', diagram: { steps: ['Person in Teams', 'Their identity', 'Their permissions', 'Tool call'] } },
        { title: 'Narrow tools', text: 'Each tool does one job with checked inputs. There is no general tool that runs any query, which keeps what the agent can do easy to review.', diagram: { versus: ['Small tools with checked inputs', 'One tool that runs any query'] }, decision: ['Many small tools instead of one powerful one', 'A single “run any query” tool would be flexible, but impossible to review or secure. Small tools make every action predictable.'] },
      ],
    },
    {
      name: 'Measuring it',
      detail: 'How I’d know it worked',
      title: 'How I’d know it worked',
      lead: measuresLead,
      blocks: [
        { title: 'Time saved', text: 'Lookups and updates handled in Teams, and the time each takes compared with going to the system.' },
        { title: 'Reliability', text: 'Failed tool calls, and how often the agent picks the wrong tool.' },
        { title: 'Trust', text: 'Updates confirmed versus cancelled. A high cancel rate shows where the agent misunderstands requests.' },
      ],
    },
  ],
}

export const erpSync: DomainStudy = {
  key: 'erp',
  title: 'Power Automate and ERP Integration',
  meta: [powerMeta, 'Power Automate, Dataverse'],
  summary:
    'Flows that sync orders, invoices and customers between Business Central or Dynamics 365 and Dataverse, with JSON parsing, error handling and retry alerts. It is the plumbing that every app and agent on top depends on, so reliability came first.',
  facts: [
    ['Platform', 'Power Automate, Dataverse'],
    ['Systems', 'Business Central, Dynamics 365'],
    ['Data', 'Orders, invoices, customers'],
    ['Reliability', 'Error handling, retries, alerts'],
  ],
  overview: { steps: ['Business Central or D365', 'Power Automate flows', 'JSON parsed and mapped', 'Dataverse'], loop: 'Failures are retried, then alerted' },
  intro: [
    {
      title: 'At a glance',
      text: 'Apps and agents are only as good as the data under them. These flows keep that data in step with the ERP, and say clearly when they can’t.',
      points: [
        'Orders, invoices and customers kept in sync with the ERP',
        'Responses parsed against a schema and mapped field by field',
        'Records matched by ERP ID, so a rerun never duplicates',
        'Retries, then alerts a person can act on',
      ],
    },
  ],
  chapters: [
    {
      name: 'The integration',
      detail: 'What moves, and why',
      title: 'The integration',
      lead: 'Apps on Dataverse needed the ERP’s orders, invoices and customers. Retyping them caused mismatches, so the flows keep both sides in step.',
      blocks: [
        { title: 'What gets synced', text: 'Three kinds of record move through the flows into Dataverse, where the Power Apps and agents use them.', diagram: { steps: [['Orders', 'Invoices', 'Customers'], 'Power Automate flows', 'Dataverse', 'Apps and agents'] } },
      ],
    },
    {
      name: 'Data mapping',
      detail: 'From JSON to tables',
      title: 'Data mapping',
      lead: 'ERP responses arrive as JSON. Turning them into clean Dataverse records without duplicates was the core of the work.',
      blocks: [
        { title: 'Parsing the JSON', text: 'Each response is parsed against a schema, mapped field by field, and written with an upsert, which updates a record if it exists and creates it if not.', diagram: { steps: ['ERP response', 'Parse JSON with a schema', 'Map the fields', 'Upsert by ERP ID'] }, decision: ['Match records by the ERP ID, not by name', 'Names change and repeat. Upserting by the ERP’s own ID means a sync can run twice without creating duplicates.'] },
      ],
    },
    {
      name: 'Error handling',
      detail: 'Failing loudly',
      title: 'Error handling',
      lead: 'Integrations fail: a system is down, a field is missing, a limit is hit. The flows are designed around what happens next.',
      blocks: [
        { title: 'Try, retry, then alert', text: 'A failed step is retried with growing waits. If it keeps failing, the flow stops that record and alerts someone, instead of skipping it quietly.', diagram: { steps: ['Run', 'Step fails', 'Retry with longer waits', 'Still failing: alert', 'Fixed and rerun'] } },
        { title: 'Alerts people can act on', text: 'Every alert says exactly what failed, so the fix starts straight away.', points: ['Which record failed', 'Which step, and the error message', 'A link to the flow run'] },
      ],
    },
    {
      name: 'Where AI fits',
      detail: 'The data foundation',
      title: 'Where AI fits',
      lead: 'These flows aren’t AI. They are what makes AI on top of them trustworthy.',
      blocks: [
        { title: 'Clean data for agents', text: 'An agent answering questions about orders or invoices is only right if the data underneath is current and consistent.', diagram: { steps: ['ERP data synced', 'Consistent Dataverse tables', 'Agent answers about orders and invoices'] } },
        { title: 'AI to explain failures', text: 'A natural next step is an AI summary of each failure: the likely cause and the fix, written for the person who gets the alert.', diagram: { steps: ['Failed run', 'AI reads the error', 'Likely cause and fix', 'Person fixes it'] } },
      ],
    },
    {
      name: 'What I traded off',
      detail: 'The choices, and what they cost',
      title: 'What I traded off',
      lead: 'Each decision favoured something the team could run and fix over something clever.',
      blocks: [
        { title: 'Power Automate over custom middleware', text: 'A custom service would handle bigger volumes, but flows use built-in connectors and can be maintained by the team that runs the apps.', diagram: { versus: ['Power Automate flows', 'A custom integration service'] } },
        { title: 'Fail loudly', text: 'Stopping and alerting creates more work in the moment, and it keeps the data honest.', diagram: { versus: ['Alert on every failure after retries', 'Skip failed records quietly'] } },
      ],
    },
    {
      name: 'Measuring it',
      detail: 'How I’d know it worked',
      title: 'How I’d know it worked',
      lead: measuresLead,
      blocks: [
        { title: 'Fewer failures', text: 'Failed runs per week, and which steps fail most.' },
        { title: 'Faster fixes', text: 'Time from an alert to a fixed and rerun record.' },
        { title: 'Data in step', text: 'Records that differ between the ERP and Dataverse, checked regularly.' },
      ],
    },
  ],
}
