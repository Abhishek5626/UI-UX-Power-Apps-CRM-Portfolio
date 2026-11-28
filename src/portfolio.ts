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
    projects: ['quikAssistant', 'agenticAi', 'powerAppsCrm'],
    /** All Projects sheet tabs, by label. */
    categories: ['Product Design / UI UX', 'Power Apps', 'RELEX'],
  },
  'ui-ux': {
    title: 'Abhishek Kashid · UI/UX',
    projects: ['quikAssistant', 'agenticAi', 'titleColumnTop'],
    categories: ['Product Design / UI UX'],
  },
  'power-apps': {
    title: 'Abhishek Kashid · Power Apps',
    projects: ['powerAppsCrm'],
    categories: ['Power Apps'],
  },
  relex: {
    title: 'Abhishek Kashid · RELEX',
    projects: ['relexPlaceholder'],
    categories: ['RELEX'],
  },
} as const satisfies Record<string, { title: string; projects: readonly ProjectCardKey[]; categories: readonly string[] }>

export type PortfolioKey = keyof typeof portfolios

const requested = import.meta.env.VITE_PORTFOLIO as string | undefined
export const portfolioKey: PortfolioKey = requested && requested in portfolios ? (requested as PortfolioKey) : 'master'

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
}

/** Case studies this portfolio links to anywhere (project column, All Projects, nav). */
export const portfolioCaseStudies = (projectsInSheet: readonly ProjectCardKey[]) =>
  new Set([...portfolio.projects, ...projectsInSheet].map((key) => caseStudyOf[key]).filter(Boolean))
