import type { CardIconName } from './CardIcon.tsx'
import { combined, domainKey } from '../portfolio.ts'

type CertArea = 'RELEX' | 'Supply chain' | 'UI UX'

const benefit = (body: string) => ({ title: 'What this means for you', body })
// Every certificate here is from Abhishek's own resumes (confirmed 2026-11-30); none are placeholders.
// Images can be added when the files arrive. No Power Platform certificate is listed anywhere yet.
const realCerts = [
  { area: 'RELEX' as CertArea, code: 'RELEX', name: 'RELEX Product Fundamentals', issuer: 'RELEX Solutions · 2024', logo: '/how-i-work/relex.webp' as string | null,
    benefit: benefit('I know how RELEX is built to work, so I configure it the standard way first.'),
    detail: 'RELEX Solutions product training.', topics: ['How RELEX forecasting works', 'Replenishment and order proposals', 'How planners work in RELEX'] },
  { area: 'Supply chain' as CertArea, code: 'SCM', name: 'Supply Chain Planning Fundamentals', issuer: 'Coursera · 2025', logo: null,
    benefit: benefit('The planning basics behind every RELEX setting, from demand to supply.'),
    detail: 'Online course on Coursera.', topics: ['Demand and supply planning', 'Inventory and safety stock', 'Planning across the supply chain'] },
  { area: 'Supply chain' as CertArea, code: 'Forecasting', name: 'Demand Forecasting and Inventory Optimization', issuer: 'LinkedIn Learning · 2024', logo: null,
    benefit: benefit('Forecasts and stock levels judged by the numbers that matter: bias, accuracy and availability.'),
    detail: 'Online course on LinkedIn Learning.', topics: ['Demand forecasting methods', 'Forecast accuracy', 'Inventory optimization'] },
  { area: 'UI UX' as CertArea, code: 'UI UX', name: 'UI/UX Designing Professional Certification', issuer: 'EDIT Institute · 2024', logo: '/how-i-work/figma.webp',
    benefit: benefit('Screens tested with real users before they are built, not after.'),
    detail: 'Professional certification from EDIT Institute.', topics: ['Usability testing', 'UI design', 'Design process'] },
  { area: 'UI UX' as CertArea, code: 'UX', name: 'UX Design Certificate', issuer: 'Interaction Design Foundation (IxDF)', logo: null,
    benefit: benefit('User research and interaction design grounded in a recognised curriculum.'),
    detail: 'Course certificate from the Interaction Design Foundation.', topics: ['User research', 'Interaction design', 'User experience principles'] },
].map((item) => ({ ...item, status: 'Completed', score: null as string | null, image: null as string | null }))

/** The real certificates, the given areas first, numbered in that order. */
const certsFirst = (areas: CertArea[]) =>
  [...realCerts].sort((a, b) => areas.indexOf(a.area) - areas.indexOf(b.area)).map((item, index) => ({ ...item, id: `C.${String(index + 1).padStart(2, '0')}` }))

const certText = {
  view: 'View Certificate',
  passed: 'Passed with',
  covers: 'What it Covers',
}

/** Copy from Figma "Portfolio 2026", nodes 100-478 and 102-613. */
const design = {
  title: 'How I Work',
  process: {
    tab: 'How I Work',
    heading: 'What working together actually looks like.',
    summary:
      'I work closely with PMs and engineers when there’s a team, and own the process end-to-end when working independently, staying close to the product, constraints, and decisions.',
    items: [
      {
        id: 'H.01',
        title: 'Discovery in the open',
        body: 'I work closely with PMs and engineers when there’s a team, and own the process end-to-end when working independently, staying close to the product, constraints, and decisions.',
      },
      {
        id: 'H.02',
        title: 'Decisions documented, not just designed',
        body: 'I keep discovery visible and collaborative, sharing early thoughts, questions, references, and tradeoffs so the direction gets sharper before the design gets polished.',
      },
      {
        id: 'H.03',
        title: 'Decisions documented, not just designed',
        body: 'I don’t just design the final state. I make the reasoning visible, so decisions feel clear, intentional, and easier to build on.',
      },
      {
        id: 'H.04',
        title: 'Clear specs, fewer gaps',
        body: 'I design with implementation in mind, defining states, specs, components, and context so the work moves smoothly from Figma to build.',
      },
    ],
  },
  // Figma "Portfolio 2026", nodes 393-1745 (overall), 399-2444 (Blueprint), 399-2882 (phone).
  method: {
    tab: 'Process',
    heading: 'The process that brings magic',
    summary:
      'Every build starts with a 2 week Blueprint, so nothing rests on a guess.\nYou click a working prototype and see the fixed price before you commit.',
    aiHeading: 'AI in action',
    getHeading: 'What you get',
    steps: [
      {
        title: 'Research',
        icon: 'compass' as CardIconName,
        shift: 'Problem to insight',
        timing: 'Blueprint · week 1',
        body: 'I find where your team loses time and money today. That is what the tool has to win back.',
        ai: 'AI reads your spreadsheets, tickets and tool exports for repeated work. I sit with the people who do it, so the tool fits their day.',
        get: ['Where the team loses time today', 'What that costs, in hours and dollars', 'Why today’s tools do not fit'],
      },
      {
        title: 'Insights',
        icon: 'twinkle' as CardIconName,
        shift: 'Insight to solution',
        timing: 'Blueprint · week 1',
        body: 'We agree what the agent will do, and where a person decides. Rules come first, so nothing acts on a guess.',
        ai: 'AI turns your past cases into draft rules. I test each rule on the hard cases before anything is built.',
        get: ['What the agent will do, inside which rules', 'Where a person decides', 'The business case, in numbers'],
      },
      {
        title: 'Design',
        icon: 'flower' as CardIconName,
        shift: 'Solution to design',
        timing: 'Blueprint · week 2',
        body: 'I design a prototype your team can click. You try the real thing before the build starts.',
        ai: 'AI drafts the first screens fast, so more ideas get tried. I design the final flow around your team’s real tasks.',
        get: ['A working prototype you can click', 'A fixed price and timeline for the build', 'What gets built, for you to approve'],
      },
      {
        title: 'Build',
        icon: 'pinwheel' as CardIconName,
        shift: 'Design to build',
        timing: 'Build',
        body: '1 senior leads it, with a live demo every week. Scope and price are fixed in writing, so you know the cost upfront.',
        ai: 'AI writes and tests code beside me, so every week ends in a demo. I review what it writes before it reaches your team.',
        get: ['Led by 1 senior, start to finish', 'A live demo every week', 'Scope and price fixed in writing'],
      },
      {
        title: 'Results',
        icon: 'star' as CardIconName,
        shift: 'Build to results',
        timing: 'Retainer',
        body: 'We launch together, then I track weekly use. A tool nobody opens pays back nothing.',
        ai: 'AI watches how the tool gets used and flags where people stop. I fix what slows them down, week by week.',
        get: ['Launch with you', 'Track weekly use after launch', 'Keep improving what people use'],
      },
    ],
  },
  bestWhere: {
    tab: 'I Work Best Where',
    heading:
      'I work best where the stakes are real and the data is dense. My job is to remove the friction, so the next decision comes faster.',
    items: [
      {
        id: 'A',
        title: 'I design from the lifecycle, not the screen.',
        body: 'I design around how people discover, use, return to, and grow with a product, creating systems that feel connected and easy to trust.',
      },
      {
        id: 'B',
        title: 'Systems first, screens second.',
        body: 'I start with the structure behind the product, then shape the screens around it, so the experience feels consistent, scalable, and easier to use.',
      },
      {
        id: 'C',
        title: 'Density is not the enemy.',
        body: 'I don’t simplify by removing what matters. I organize dense information so people can scan, understand, and act with confidence.',
      },
    ],
  },
  certificates: {
    tab: 'Certificates',
    heading: 'Certified in the tools I design and build with.',
    summary: 'UI/UX certification first, then RELEX and supply chain planning.',
    filters: ['All', 'UI UX', 'RELEX', 'Supply chain'],
    ...certText,
    items: certsFirst(['UI UX', 'RELEX', 'Supply chain']),
  },
}

const relex: typeof design = {
  title: 'How I Work',
  process: {
    tab: 'How I Work',
    heading: 'What a RELEX rollout with me looks like.',
    summary:
      'I work with planners, category managers and IT from setup to hypercare, and stay close to the data, the nightly runs and the decisions planners make every morning.',
    items: [
      { id: 'H.01', title: 'Standard first', body: 'I keep to the standard RELEX setup and challenge customisations without a clear business reason, so the solution stays supportable and upgradeable.' },
      { id: 'H.02', title: 'Root cause, not workarounds', body: 'When the numbers look wrong, I trace them back to the data or setup behind them, like unflagged promotions in the sales history, and fix it there.' },
      { id: 'H.03', title: 'Planners in the loop', body: 'I work daily with planners on order proposals and exceptions before the cut-off, and train planners and category managers on the new way of working.' },
      { id: 'H.04', title: 'Measured every week', body: 'I review waste, availability, forecast bias and accuracy every week, so we know whether a change helped before moving on.' },
    ],
  },
  method: {
    tab: 'Process',
    heading: 'How a RELEX rollout runs',
    summary: 'From the data to hypercare, each phase ends with something planners can check.\nThe models are only as good as the data and setup behind them.',
    aiHeading: 'AI in action',
    getHeading: 'What you get',
    steps: [
      {
        title: 'Data',
        icon: 'compass' as CardIconName,
        shift: 'History to clean data',
        timing: 'Phase 1',
        body: 'Sales history and master data come first. A forecast is only as good as the history it learns from.',
        ai: 'The forecast models learn from this history, so promotions, recodes and gaps are fixed before they can teach the model the wrong lesson.',
        get: ['Validated sales and master data', 'Promotions flagged in the history', 'Recoded products linked to their history'],
      },
      {
        title: 'Forecasting',
        icon: 'twinkle' as CardIconName,
        shift: 'Data to forecast',
        timing: 'Phase 2',
        body: 'Pool models, automatic references for new products, and model estimation, configured for fresh.',
        ai: 'Machine-learning models find weekday, seasonal and promotion patterns across every product and store.',
        get: ['Forecasts per product and store', 'References for new products', 'Bias and accuracy baselines'],
      },
      {
        title: 'Replenishment',
        icon: 'flower' as CardIconName,
        shift: 'Forecast to orders',
        timing: 'Phase 3',
        body: 'Store and DC replenishment, standard first and then advanced, with rules for sharing short DC stock.',
        ai: 'Adaptive order parameters let safety stock follow the forecast instead of staying fixed.',
        get: ['Store and DC replenishment', 'Adaptive order parameters', 'Short DC stock shared by need and priority'],
      },
      {
        title: 'Exceptions',
        icon: 'pinwheel' as CardIconName,
        shift: 'Orders to decisions',
        timing: 'Go-live',
        body: 'Alerts tuned to the few that need a decision, and auto-ordering for the routine rest.',
        ai: 'Orders within the normal range go out automatically; everything else is routed to a planner.',
        get: ['A short list of real alerts', 'Auto-ordering within set limits', 'Planners trained on the new way of working'],
      },
      {
        title: 'Hypercare',
        icon: 'star' as CardIconName,
        shift: 'Go-live to stable',
        timing: 'Hypercare',
        body: 'Nightly run checks, ticket root causes and a weekly KPI review until it runs on its own.',
        ai: 'Run checks catch failed jobs and odd results before planners start their day.',
        get: ['Nightly runs checked', 'Tickets traced to their root cause', 'A weekly KPI review'],
      },
    ],
  },
  bestWhere: {
    tab: 'I Work Best Where',
    heading: 'I work best where planning data is messy and the stakes are on the shelf. My job is to turn that data into decisions planners trust.',
    items: [
      { id: 'A', title: 'I start from the data, not the screen.', body: 'Most forecast problems are data problems. I check what the models learn from before changing the models.' },
      { id: 'B', title: 'Standard setup, fewer surprises.', body: 'A standard setup is easier to support, upgrade and explain. I customise only when the business reason is clear.' },
      { id: 'C', title: 'Fresh is unforgiving.', body: 'Fresh products punish both too much and too little stock. I work where that pressure makes good planning matter every day.' },
    ],
  },
  certificates: {
    tab: 'Certificates',
    heading: 'Certified in the planning tools I work with.',
    summary: 'RELEX product training, backed by supply chain planning, demand forecasting and UI/UX courses.',
    filters: ['All', 'RELEX', 'Supply chain', 'UI UX'],
    ...certText,
    items: certsFirst(['RELEX', 'Supply chain', 'UI UX']),
  },
}

const powerApps: typeof design = {
  title: 'How I Work',
  process: {
    tab: 'How I Work',
    heading: 'What building on the Power Platform with me looks like.',
    summary:
      'I turn Excel and email processes into Power Apps, Copilot Studio agents and flows, working with the people who run the process every day.',
    items: [
      { id: 'H.01', title: 'Start from the process', body: 'I map how the work really runs, across spreadsheets, inboxes and approvals, before choosing a canvas app, a model-driven app, an agent or a flow.' },
      { id: 'H.02', title: 'Data model first', body: 'I design the Dataverse tables, relationships and security roles before the screens, so apps and agents share one source of truth.' },
      { id: 'H.03', title: 'Agents with guardrails', body: 'Copilot Studio agents act with the user’s own permissions and confirm before they change anything.' },
      { id: 'H.04', title: 'Built to be run', body: 'Delegation-safe queries, solution-based ALM, error handling and alerts, so the solution keeps working as the data grows.' },
    ],
  },
  method: {
    tab: 'Process',
    heading: 'How a Power Platform build runs',
    summary: 'Every build starts with the process and the data, so nothing rests on a guess.\nAgents and automation come once the foundations are right.',
    aiHeading: 'AI in action',
    getHeading: 'What you get',
    steps: [
      {
        title: 'Discover',
        icon: 'compass' as CardIconName,
        shift: 'Process to requirements',
        timing: 'Week 1',
        body: 'I sit with the people who run the process today and map where Excel and email slow it down.',
        ai: 'AI helps sort the spreadsheets, emails and tickets into the steps that repeat most.',
        get: ['The process as it really runs', 'Where time is lost', 'What to build first'],
      },
      {
        title: 'Model',
        icon: 'twinkle' as CardIconName,
        shift: 'Requirements to data',
        timing: 'Week 1–2',
        body: 'Dataverse tables, relationships and security roles, designed before any screen.',
        ai: 'A clean data model is what lets a Copilot agent answer correctly later.',
        get: ['Dataverse tables and relationships', 'Security roles', 'A plan for the apps and flows'],
      },
      {
        title: 'Build',
        icon: 'flower' as CardIconName,
        shift: 'Data to apps',
        timing: 'Build',
        body: 'Canvas or model-driven apps and Power Automate flows, demoed every week.',
        ai: 'AI Builder reads documents and drafts summaries inside the flows, so people only review.',
        get: ['Working apps, demoed weekly', 'Flows for approvals and reminders', 'Delegation-safe queries'],
      },
      {
        title: 'Agents',
        icon: 'pinwheel' as CardIconName,
        shift: 'Apps to agents',
        timing: 'Build',
        body: 'Copilot Studio agents that answer questions and take routine actions in Teams.',
        ai: 'Agents call business systems through connectors and MCP, with the user’s permissions and a confirm before any change.',
        get: ['An agent grounded in your data', 'Tools for lookups and updates', 'Guardrails on every action'],
      },
      {
        title: 'Run',
        icon: 'star' as CardIconName,
        shift: 'Build to running',
        timing: 'After launch',
        body: 'Managed solutions, pipelines across Dev, Test and Prod, and alerts when something fails.',
        ai: 'Usage and failure data show where people stop and what to fix next.',
        get: ['Solution-based ALM', 'Alerts on failures', 'Improvements based on real use'],
      },
    ],
  },
  bestWhere: {
    tab: 'I Work Best Where',
    heading: 'I work best where work still runs on spreadsheets and email. My job is to turn it into apps and agents people actually use.',
    items: [
      { id: 'A', title: 'Processes, not just screens.', body: 'An app that copies a broken process stays broken. I fix the process, then build it.' },
      { id: 'B', title: 'One source of truth.', body: 'Apps, flows and agents share one Dataverse model, so the answers agree wherever people ask.' },
      { id: 'C', title: 'AI where it saves time.', body: 'Agents and AI Builder go where they remove repeated work, with a person deciding wherever it matters.' },
    ],
  },
  certificates: {
    tab: 'Certificates',
    heading: 'Certified in the tools I design and plan with.',
    summary: 'UI/UX, RELEX and supply chain certificates. Power Platform certificates are on the way.',
    filters: ['All', 'UI UX', 'RELEX', 'Supply chain'],
    ...certText,
    items: certsFirst(['UI UX', 'RELEX', 'Supply chain']),
  },
}

/** How I Work follows the portfolio's domain (src/portfolio.ts). */
// Portfolio 4 leaves off the RELEX and supply chain certificates until he confirms which he holds.
const combinedSite: typeof design = {
  ...powerApps,
  certificates: { ...powerApps.certificates, summary: 'UI/UX certificates. Power Platform certificates are on the way.', filters: ['All', 'UI UX'], items: powerApps.certificates.items.filter((item) => item.area === 'UI UX') },
}
export const howIWorkContent = combined ? combinedSite : domainKey === 'relex' ? relex : domainKey === 'power-apps' ? powerApps : design
