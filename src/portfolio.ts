import type { ProjectCardKey } from './pages/landingContent.ts'

/**
 * One codebase, four sites. The master holds every case study; each domain portfolio shows
 * only its own. Chosen at build time by VITE_PORTFOLIO (set per Vercel project); anything
 * else builds the master. Effects, cards and behaviour stay shared.
 */
const portfolios = {
  master: {
    title: 'Abhishek Kashid',
    /** The landing page's project column, top to bottom (1 to 3 cards). */
    projects: ['quikAssistant', 'agenticAi', 'pmApp'],
    /** All Projects sheet tabs, by label. */
    categories: ['Product Design / UI UX', 'Power Apps', 'RELEX'],
  },
  'ui-ux': {
    title: 'Abhishek Kashid · UI/UX',
    projects: ['quikAssistant', 'agenticAi'],
    categories: ['Product Design / UI UX'],
  },
  'power-apps': {
    title: 'Abhishek Kashid · Power Apps',
    projects: ['pmApp', 'claimApp', 'mcpAgent'],
    categories: ['Power Apps'],
  },
  relex: {
    title: 'Abhishek Kashid · RELEX',
    projects: ['relexRollout', 'relexHypercare', 'relexExceptions'],
    categories: ['RELEX'],
  },
  /** Portfolio 4: Power Platform leads, RELEX and supply chain second; reuses the Power Apps copy. */
  'relex-power-apps': {
    title: 'Abhishek Kashid · Power Apps & RELEX',
    projects: ['pmApp', 'relexRollout', 'mcpAgent'],
    categories: ['Power Apps', 'RELEX'],
  },
} as const satisfies Record<string, { title: string; projects: readonly ProjectCardKey[]; categories: readonly string[] }>

export type PortfolioKey = keyof typeof portfolios

const requested = import.meta.env.VITE_PORTFOLIO as string | undefined
export const portfolioKey: PortfolioKey = requested && requested in portfolios ? (requested as PortfolioKey) : 'master'

/** Whose copy a site uses: the combined site shares the Power Apps copy, UI/UX shares the master's. */
export const domainKey = portfolioKey === 'relex' ? 'relex' : portfolioKey === 'power-apps' || portfolioKey === 'relex-power-apps' ? 'power-apps' : 'design'
export const combined = portfolioKey === 'relex-power-apps'

export const portfolio: {
  title: string
  projects: readonly ProjectCardKey[]
  categories: readonly string[]
} = portfolios[portfolioKey]

/** Which case study each project card opens; cards without one are placeholders. */
const caseStudyOf: Partial<Record<ProjectCardKey, string>> = {
  titleColumnTop: 'case-study-1',
  titleColumnMiddle: 'case-study-2',
  titleColumnBottom: 'case-study-3',
  agenticAi: 'case-study-4',
  quikAssistant: 'case-study-5',
  pmApp: 'case-study-6',
  relexRollout: 'case-study-7',
  relexAi: 'case-study-8',
  relexExceptions: 'case-study-9',
  relexWaste: 'case-study-14',
  relexHypercare: 'case-study-17',
  relexSku: 'case-study-15',
  officeSupply: 'case-study-16',
  complexApp: 'case-study-10',
  claimApp: 'case-study-11',
  mcpAgent: 'case-study-12',
  erpSync: 'case-study-13',
  agentControlRoom: 'case-study-18',
  clinicCopilot: 'case-study-19',
  keel: 'case-study-20',
  lilt: 'case-study-21',
  veer: 'case-study-22',
  upskill: 'case-study-23',
  wealth: 'case-study-26',
  databraid: 'case-study-25',
}

/** Case studies this portfolio links to anywhere (project column, All Projects, nav). */
export const portfolioCaseStudies = (projectsInSheet: readonly ProjectCardKey[]) =>
  new Set([...portfolio.projects, ...projectsInSheet].map((key) => caseStudyOf[key]).filter(Boolean))
