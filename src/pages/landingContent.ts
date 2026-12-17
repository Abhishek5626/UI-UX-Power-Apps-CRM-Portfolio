import { combined, domainKey, portfolio, portfolioCaseStudies } from '../portfolio.ts'

/** Landing copy that changes with the portfolio's domain; the master and UI/UX sites share the design copy. */
const domain = {
  design: {
    headline: 'Design, Code & AI Workflows.',
    roles: [['Design', 'Engineer'], ['CRM', 'Developer'], ['Power', 'Apps'], ['RELEX', 'Developer']],
    summary: 'A professional maker across design, code and automation. I take ideas from first Figma frame to production build, and wire up the workflows that keep them running.',
    statements: ['Building in Code', 'Designing AI Product', 'Storytelling + Play'],
    tools: ['Claude', 'ChatGPT', 'Cursor', 'Figma', 'Microsoft Dynamics 365', 'Obsidian', 'RELEX', 'Microsoft Power Apps'],
  },
  relex: {
    headline: 'Planning, Data & AI.',
    roles: [['RELEX', 'Consultant'], ['Demand', 'Planning'], ['Supply', 'Planning'], ['Fresh', 'Retail']],
    summary: 'A RELEX Forecasting & Replenishment consultant for fresh and grocery retail. I turn planning data into decisions planners trust.',
    statements: ['Forecast & Replenish', 'Planning with AI', 'Fresh & Grocery Retail'],
    tools: ['RELEX', 'Claude', 'ChatGPT', 'Microsoft Dynamics 365', 'Microsoft Power Apps', 'Cursor', 'Obsidian'],
  },
  'power-apps': {
    headline: 'Apps, Agents & AI.',
    roles: [['Power', 'Apps'], ['Copilot', 'Studio'], ['Power', 'Automate'], ['AI', 'Agents']],
    summary: 'A Power Platform and Copilot Studio developer. I turn Excel and email processes into AI-powered apps and agents.',
    statements: ['Building Power Apps', 'Copilot Agents', 'Automating Workflows'],
    tools: ['Microsoft Power Apps', 'Microsoft Dynamics 365', 'Claude', 'ChatGPT', 'Cursor', 'Obsidian'],
  },
  combined: {
    headline: 'Apps, Agents & Planning.',
    roles: [['Power', 'Apps'], ['Copilot', 'Studio'], ['RELEX', 'F&R'], ['Supply', 'Planning']],
    summary: 'A Power Platform and Copilot Studio developer with RELEX Forecasting & Replenishment and supply chain planning experience. Based in Navi Mumbai.',
    statements: ['Building Power Apps', 'Copilot Agents', 'Forecast & Replenish'],
    tools: ['Microsoft Power Apps', 'RELEX', 'Microsoft Dynamics 365', 'Figma', 'Claude', 'ChatGPT', 'Cursor', 'Obsidian'],
  },
}[combined ? 'combined' : domainKey]
import type { CardIconName } from '../components/CardIcon.tsx'
/** Crop box inside the 417×360 showcase surface, taken from the Figma image layer. */
export type ProjectImageFrame = {
  left: string
  top: string
  width: string
  height: string
}

/** Dark navy media vs light glass surface on the Project column cards. */
export type ProjectShowcaseTone = 'dark' | 'light'

export type LandingTool = {
  name: string
  /** Logo file. Omitted tools render as a text label. */
  logoSrc?: string
  /** Full-color artwork that should not be recolored in dark mode. */
  preserveColor?: boolean
}

export type LandingCardContent = {
  id: string
  label: string
  status?: 'Shipped'
  statement?: string
  /** One-line description under the title on a showcase card. */
  summary?: string
  href?: string
  mediaSlot?: string
  mediaHeight?: number
  surfacePadding: 10 | 14
  height?: number
  tools?: readonly LandingTool[]
  /** Set when the project image is ready. The slot keeps its size until then. */
  imageSrc?: string
  imageAlt?: string
  /** When set, the image fills the showcase surface instead of a separate slot. */
  imageFrame?: ProjectImageFrame
  /** Surface treatment for Project column cards. Defaults to dark when omitted. */
  showcaseTone?: ProjectShowcaseTone
  /** Optional corner radius applied to the absolute media image. */
  imageRadius?: string
  /** Looping muted video that fills the showcase surface, like a fill image. */
  videoSrc?: string
  /** Card icon from the Figma set; project cards fall back to the aperture. */
  icon?: CardIconName
  /** Animated text wall behind a statement card's text. */
  textWall?: boolean
  /** Animated AI tool graph behind a statement card's text. */
  aiGraph?: boolean
  /** Keywords that scroll along the bottom of a project card. */
  badges?: readonly string[]
}

export const heroContent = {
  headline: domain.headline,
  // The hero cycles through these; the first word of each is set in italic.
  roles: domain.roles,
  themeLabel: 'Light Mode',
  // Under the role, after dousanmiao.com's "Currently at" line: the current employer, then a past one.
  current: { label: 'Currently at', now: 'KPMG', past: 'Ex-Real' },
  summary: domain.summary,
}

/**
 * Visible copy matches the Figma frame. Showcase crops are the image layers
 * inside each 417×360 surface (Project column, node 9:377).
 * Card 1 is a dark media surface; cards 2–3 use the light glass surface.
 * The tools list fills the Tools card (node 132:1780), in the frame's order.
 */
const allTools = [
  { name: 'Claude', logoSrc: '/landing/tools/claude.webp', preserveColor: true },
  { name: 'ChatGPT', logoSrc: '/landing/tools/chatgpt.webp', preserveColor: true },
  { name: 'Cursor', logoSrc: '/landing/tools/cursor.webp', preserveColor: true },
  { name: 'Figma', logoSrc: '/landing/tools/figma.webp', preserveColor: true },
  {
    name: 'Microsoft Dynamics 365',
    logoSrc: '/landing/tools/dynamics-365.webp',
    preserveColor: true,
  },
  { name: 'Obsidian', logoSrc: '/landing/tools/obsidian.webp', preserveColor: true },
  { name: 'RELEX', logoSrc: '/landing/tools/relex.webp', preserveColor: true },
  {
    name: 'Microsoft Power Apps',
    logoSrc: '/landing/tools/power-apps.webp',
    preserveColor: true,
  },
] as const satisfies readonly LandingTool[]

/** The domain's own tools first; Figma only on the design sites. */
export const landingTools: readonly LandingTool[] = domain.tools.map((name) => allTools.find((tool) => tool.name === name)!)

export const landingCards = {
  buildingInCode: {
    id: 'building-in-code',
    label: 'I',
    statement: domain.statements[0],
    icon: 'dots',
    surfacePadding: 14,
    textWall: true,
    height: 297,
  },
  designingAiProduct: {
    id: 'designing-ai-product',
    label: 'Specialize',
    statement: domain.statements[1],
    icon: 'sparkle',
    surfacePadding: 14,
    aiGraph: true,
    height: 297,
  },
  toolsShipped: {
    id: 'tools-shipped',
    label: 'Tools',
    icon: 'pinwheel',
    surfacePadding: 14,
    tools: landingTools,
  },
  storytellingPlay: {
    id: 'storytelling-play',
    label: 'in',
    statement: domain.statements[2],
    icon: 'flower',
    surfacePadding: 14,
    height: 176,
  },
  titleColumnTop: {
    id: 'designer-os',
    label: 'Designer OS',
    summary: 'Connecting anyone to emergency satellite',
    status: 'Shipped',
    href: '/case-study-1',
    badges: ['Stakeholder interviews', 'AI research', 'MVP design system', 'Placement-first', 'Community-led', 'Shipped website'],
    surfacePadding: 14,
    showcaseTone: 'dark',
    imageSrc: '/project-assets/designer-os.webp',
    imageAlt: 'Violet light ring glowing across a black horizon.',
    imageFrame: {
      left: '-57.7938%',
      top: '29.7222%',
      width: '215.3477%',
      height: '140.2778%',
    },
  },
  titleColumnMiddle: {
    id: 'gen-z-learning-platform',
    label: 'Gen-Z Learning Platform',
    summary: 'An LMS Dashboard developed from scratch.',
    status: 'Shipped',
    href: '/case-study-2',
    badges: ['Gamified', 'React', 'HTML & CSS', 'Replayable lessons', 'Designed and coded', 'Self-paced'],
    surfacePadding: 14,
    showcaseTone: 'light',
    imageSrc: '/project-assets/gen-z-learning-platform.webp',
    imageAlt:
      'Edge learning dashboard with Home, Bookmarks, Courses, and Continue Learning.',
    imageFrame: {
      left: '6.8345%',
      top: '26.9444%',
      width: '113.9089%',
      height: '87.5%',
    },
    imageRadius: '22px 0 0 0',
  },
  titleColumnBottom: {
    id: 'enterprise-qa-platform',
    label: 'Enterprise QA Platform',
    summary: 'Digitalizing QA Process for a trillion-dollar company',
    status: 'Shipped',
    href: '/case-study-3',
    badges: ['Paperless', 'Workshops', '20+ interviews', 'Journey maps', 'Audit-ready', '86% fewer errors'],
    surfacePadding: 14,
    showcaseTone: 'light',
    imageSrc: '/project-assets/enterprise-qa-platform.webp',
    imageAlt: 'Dark enterprise dashboard with a sidebar and a grid of panels.',
    imageFrame: {
      left: '3.8374%',
      top: '26.9444%',
      width: '122.782%',
      height: '105.2778%',
    },
  },
  agenticAi: {
    id: 'agentic-ai',
    label: 'Agentic AI',
    summary: 'AI agents that take urgent B2B orders',
    videoSrc: '/project-assets/agentic-ai-explainer.mp4',
    href: '/case-study-4',
    badges: ['Orchestrated', 'Delegated', 'Gated', 'Augmented', 'Supervised', 'Synced'],
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  quikAssistant: {
    id: 'quik-assistant',
    label: 'Quik assistant',
    summary: 'An AI assistant that plans, then runs on approval',
    href: '/case-study-5',
    videoSrc: '/project-assets/quik-assistant.mp4',
    badges: ['Intent-driven', 'Conversational', 'Three-panel', 'Agent-led', 'CLI in sync', 'Light & dark'],
    surfacePadding: 14,
    // Dark: the video is dark, so the title and summary need light text.
    showcaseTone: 'dark',
  },
  // Placeholder until the case study is written: no link yet.
  pmApp: {
    id: 'ai-project-management',
    label: 'AI Project Management App',
    summary: 'Projects, timesheets and a Copilot agent for status',
    href: '/case-study-6',
    badges: ['Power Apps', 'Dataverse', 'SharePoint', 'Copilot Studio', 'Power Automate', 'Approvals'],
    videoSrc: '/project-assets/ai-project-management.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  complexApp: {
    id: 'complex-power-app',
    label: 'Complex Power App Solution',
    summary: 'Role-based canvas app, built to stay right at scale',
    href: '/case-study-10',
    badges: ['Canvas app', 'Security roles', 'Delegation-safe', 'PCF control', 'Bulk editing', 'Multi-level approvals'],
    videoSrc: '/project-assets/complex-power-app.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  claimApp: {
    id: 'damage-claim-app',
    label: 'Damage Claim App with AI Intake',
    summary: 'AI reads the documents, an agent answers claimants',
    href: '/case-study-11',
    badges: ['Canvas app', 'AI Builder', 'Document processing', 'Copilot Studio', 'Power Automate', 'Field capture'],
    videoSrc: '/project-assets/damage-claim-app.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  mcpAgent: {
    id: 'mcp-copilot-agent',
    label: 'MCP-Powered Copilot Agent',
    summary: 'Lookups and updates from Teams, confirmed first',
    href: '/case-study-12',
    badges: ['Copilot Studio', 'MCP server', 'Custom connectors', 'Teams', 'Guardrails', 'Acts as the user'],
    videoSrc: '/project-assets/mcp-copilot-agent.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  erpSync: {
    id: 'erp-integration',
    label: 'Power Automate and ERP Integration',
    summary: 'Orders, invoices and customers kept in step',
    href: '/case-study-13',
    badges: ['Power Automate', 'Business Central', 'Dynamics 365', 'Dataverse', 'JSON parsing', 'Retry alerts'],
    videoSrc: '/project-assets/erp-integration.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  relexRollout: {
    id: 'relex-fr-rollout',
    label: 'RELEX F&R Rollout',
    summary: 'Fresh grocery: 3 DCs, about 300 stores',
    href: '/case-study-7',
    badges: ['RELEX', 'ML forecasting', 'Pool models', 'Advanced replenishment', 'Adaptive parameters', 'Hypercare'],
    videoSrc: '/project-assets/relex-fr-rollout.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  relexExceptions: {
    id: 'relex-exceptions',
    label: 'Exception-Based Planning',
    summary: 'From 2,000 alerts a night to about 50',
    href: '/case-study-9',
    badges: ['Alert tuning', '2,000 to 50', 'Auto-ordering', '30% rule', 'Before cut-off', 'Planner training'],
    videoSrc: '/project-assets/relex-exceptions.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  relexHypercare: {
    id: 'relex-hypercare',
    label: 'Hypercare Tickets',
    summary: 'Five RELEX tickets, each traced to its root cause',
    href: '/case-study-17',
    badges: ['Hypercare', 'Root cause', 'Jira', 'Nightly run', 'Fallback model', 'Before the cut-off'],
    videoSrc: '/project-assets/relex-hypercare.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  relexWaste: {
    id: 'relex-fresh-waste',
    label: 'Fresh Waste Root Cause',
    summary: 'Waste from 15% back to 8% in two weeks',
    href: '/case-study-14',
    badges: ['Root cause', 'Fresh', 'Promotion flagging', 'Clean history', '15% to 8%', 'Category managers'],
    videoSrc: '/project-assets/relex-fresh-waste.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  relexSku: {
    id: 'relex-sku-recode',
    label: 'SKU Recode Migration',
    summary: '1,500 products, no forecast cold start',
    href: '/case-study-15',
    badges: ['Master data', '1,500 SKUs', 'Sales history', 'No cold start', 'Data migration', 'Forecast continuity'],
    videoSrc: '/project-assets/relex-sku-recode.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  officeSupply: {
    id: 'office-supply-rollout',
    label: 'New-Office Supply Rollout',
    summary: '650 offices, 2 warehouses, 150 new sites',
    href: '/case-study-16',
    badges: ['Supply planning', '650 offices', 'Reorder levels', 'Third-party suppliers', 'Delivery in lots', 'Lookalike planning'],
    videoSrc: '/project-assets/office-supply-rollout.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  relexAi: {
    id: 'relex-ai',
    label: 'AI Module for RELEX',
    summary: 'Explains exceptions, answers questions, reviews orders',
    href: '/case-study-8',
    badges: ['RELEX', 'AI module', 'Exceptions explained', 'Ask in chat', 'Order review', 'Planner decides'],
    videoSrc: '/project-assets/relex-ai-module.mp4',
    surfacePadding: 14,
    showcaseTone: 'light',
  },
  agentControlRoom: {
    id: 'agent-control-room',
    label: 'Agent Control Room',
    summary: 'From a failed AI agent run to an approved fix',
    href: '/case-study-18',
    badges: ['Client project', 'AI agents', 'Run trace', 'Review queue', 'Design system', 'Coded prototype'],
    surfacePadding: 14,
    showcaseTone: 'light',
    imageSrc: '/project-assets/agent-control-room.webp',
    imageAlt: 'Agent Control Room alerts screen: a list of failed agent runs.',
    imageFrame: { left: '6.8345%', top: '26.9444%', width: '93.1655%', height: '73.0556%' },
    imageRadius: '22px 0 0 0',
  },
  clinicCopilot: {
    id: 'clinic-copilot',
    label: 'Clinic Copilot',
    summary: 'AI intake for clinics: faxed referral to booked patient',
    href: '/case-study-19',
    badges: ['Client project', 'Healthcare', 'AI intake', 'Human check', 'Accessible', 'Coded prototype'],
    surfacePadding: 14,
    showcaseTone: 'light',
    imageSrc: '/project-assets/clinic-copilot.webp',
    imageAlt: 'Clinic Copilot schedule screen with booked patients.',
    imageFrame: { left: '6.8345%', top: '26.9444%', width: '93.1655%', height: '73.0556%' },
    imageRadius: '22px 0 0 0',
  },
  keel: {
    id: 'keel',
    label: 'Keel',
    summary: 'A money and compliance hub for a small manufacturer',
    href: '/case-study-20',
    badges: ['Client project', 'Fintech', 'Four banks', 'One verification', 'Payment checks', 'Coded prototype'],
    surfacePadding: 14,
    showcaseTone: 'light',
    imageSrc: '/project-assets/keel.webp',
    imageAlt: 'Keel home screen: total cash across four accounts and what needs you.',
    imageFrame: { left: '6.8345%', top: '26.9444%', width: '93.1655%', height: '73.0556%' },
    imageRadius: '22px 0 0 0',
  },
  lilt: {
    id: 'lilt',
    label: 'Lilt',
    summary: 'A two-minute daily speaking coach with a calm AI orb',
    href: '/case-study-21',
    badges: ['Client project', 'Consumer mobile', 'Voice practice', 'Streaks', 'Blender 3D', 'Coded prototype'],
    surfacePadding: 14,
    showcaseTone: 'light',
    imageSrc: '/project-assets/lilt.webp',
    imageAlt: 'Lilt Today screen: the week of practice and one daily warm-up card.',
    imageFrame: { left: '6.8345%', top: '26.9444%', width: '93.1655%', height: '73.0556%' },
    imageRadius: '22px 0 0 0',
  },
  veer: {
    id: 'veer',
    label: 'Veer',
    summary: 'One EV app for a household’s car and scooter, with chargers that work',
    href: '/case-study-22',
    badges: ['Client project', 'Consumer mobile', 'Electric vehicles', 'Charger trust', 'Trip check', 'Coded prototype'],
    surfacePadding: 14,
    showcaseTone: 'light',
    imageSrc: '/project-assets/veer.webp',
    imageAlt: 'Veer Overview: range today split by trips, and a verdict that the car is good for today.',
    imageFrame: { left: '6.8345%', top: '26.9444%', width: '93.1655%', height: '73.0556%' },
    imageRadius: '22px 0 0 0',
  },
  upskill: {
    id: 'upskill',
    label: 'Upskill',
    summary: 'A mentor-led learning platform whose home picks up where each learner stopped',
    href: '/case-study-23',
    badges: ['Client project', 'Education', 'Desktop web', 'Learner progress', 'Monthly challenge', 'Coded prototype'],
    surfacePadding: 14,
    showcaseTone: 'light',
    imageSrc: '/project-assets/upskill.webp',
    imageAlt: 'Upskill home for Rahul: lesson 7 stopped at 17:04, the December challenge at 7 of 8, and what is up next.',
    imageFrame: { left: '6.8345%', top: '26.9444%', width: '93.1655%', height: '73.0556%' },
    imageRadius: '22px 0 0 0',
  },
} as const satisfies Record<string, LandingCardContent>

/**
 * All Projects sheet (Figma 352-843): category tabs, then type chips. A project
 * can sit under more than one type. Keys point at landingCards.
 */
export type ProjectCardKey =
  | 'titleColumnTop'
  | 'titleColumnMiddle'
  | 'titleColumnBottom'
  | 'agenticAi'
  | 'quikAssistant'
  | 'pmApp'
  | 'complexApp'
  | 'claimApp'
  | 'mcpAgent'
  | 'erpSync'
  | 'relexRollout'
  | 'relexExceptions'
  | 'relexWaste'
  | 'relexHypercare'
  | 'relexSku'
  | 'officeSupply'
  | 'relexAi'
  | 'agentControlRoom'
  | 'clinicCopilot'
  | 'keel'
  | 'lilt'
  | 'veer'
  | 'upskill'

export const allProjectsContent: {
  title: string
  action: string
  empty: string
  categories: readonly { label: string; filters: readonly { label: string; projects: readonly ProjectCardKey[] }[] }[]
} = {
  title: 'All Projects',
  action: 'View All',
  empty: 'More projects are on their way.',
  categories: ([
    {
      label: 'Product Design / UI UX',
      filters: [
        { label: 'E-Comm', projects: ['agenticAi'] },
        { label: 'SaaS', projects: ['titleColumnBottom', 'keel'] },
        { label: 'AI', projects: ['agenticAi', 'quikAssistant', 'agentControlRoom', 'clinicCopilot'] },
        { label: 'Client projects', projects: ['agentControlRoom', 'clinicCopilot', 'keel', 'lilt', 'veer', 'upskill'] },
      ],
    },
    { label: 'Power Apps', filters: [
        { label: 'AI', projects: ['pmApp', 'claimApp', 'mcpAgent'] },
        { label: 'Canvas apps', projects: (combined ? ['claimApp', 'pmApp'] : ['complexApp', 'claimApp', 'pmApp']) as ProjectCardKey[] },
        { label: 'Integration', projects: ['mcpAgent', 'erpSync'] },
      ] },
    { label: 'RELEX', filters: [
        { label: 'Forecasting & Replenishment', projects: ['relexRollout', 'relexWaste', 'relexSku'] },
        { label: 'Hypercare', projects: ['relexHypercare', 'relexWaste', 'relexSku'] },
        { label: 'Exceptions', projects: ['relexExceptions', 'relexAi'] },
        { label: 'AI', projects: ['relexAi', 'relexRollout', 'relexWaste'] },
        { label: 'Supply planning', projects: ['officeSupply'] },
      ] },
  ] as const).filter((category) => portfolio.categories.includes(category.label)),
}

/** Case studies this portfolio links to (project column, All Projects, nav, shortcuts), e.g. 'case-study-4'. */
export const shownCaseStudies = portfolioCaseStudies(
  allProjectsContent.categories.flatMap((category) => category.filters.flatMap((filter) => filter.projects)),
)

export type AboutPlaceId = 'thailand' | 'vietnam' | 'azerbaijan' | 'india' | 'russia'

export type AboutPlace = {
  id: AboutPlaceId
  name: string
}

/**
 * Middle-column About Me card (Figma node 2:270).
 * The portrait crop is the 418×237 image layer inside the 289×231 photo.
 * Place names are the accessible flag labels. They are not shown on the badges.
 */
export const aboutMeCard = {
  id: 'about-me-portrait',
  label: 'About Me',
  imageSrc: '/landing/about-me-portrait.webp',
  imageAlt:
    'Portrait on a city street, wearing sunglasses, earphones, and a dark coat.',
  imageFrame: {
    left: '-22.1453%',
    top: '0%',
    width: '144.6367%',
    height: '102.5974%',
  },
  places: [
    { id: 'india', name: 'India' },
    { id: 'vietnam', name: 'Vietnam' },
    { id: 'russia', name: 'Russia' },
    { id: 'azerbaijan', name: 'Azerbaijan' },
    { id: 'thailand', name: 'Thailand' },
  ],
} as const satisfies {
  id: string
  label: string
  imageSrc: string
  imageAlt: string
  imageFrame: ProjectImageFrame
  places: readonly AboutPlace[]
}
