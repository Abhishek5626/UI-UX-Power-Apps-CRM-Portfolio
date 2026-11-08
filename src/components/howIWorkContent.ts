import type { CardIconName } from './CardIcon.tsx'

/** Copy from Figma "Portfolio 2026", nodes 100-478 and 102-613. */
export const howIWorkContent = {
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
    summary:
      'Credentials across CRM, the Power Platform, UI/UX, RELEX and AI. Placeholder list for now.',
    filters: ['All', 'CRM', 'Power', 'UI UX', 'RELEX', 'AI'],
    view: 'View Certificate',
    passed: 'Passed with',
    covers: 'What it Covers',
    // shortcut: placeholder certificates in the layout of Figma 399-3605 / 403-4147. Replace each with the real
    // code, name, issuer, status, score, benefit, summary, topics and certificate image before launch.
    items: [
      { id: 'C.01', area: 'CRM', code: 'CRM', name: 'CRM certificate', issuer: 'Issuer · 2025', logo: '/how-i-work/dynamics-365.webp' },
      { id: 'C.02', area: 'CRM', code: 'CRM', name: 'CRM certificate', issuer: 'Issuer · 2025', logo: '/how-i-work/dynamics-365.webp' },
      { id: 'C.03', area: 'Power', code: 'Power Platform', name: 'Power Platform certificate', issuer: 'Issuer · 2025', logo: '/how-i-work/power-apps.webp' },
      { id: 'C.04', area: 'Power', code: 'Power Platform', name: 'Power Platform certificate', issuer: 'Issuer · 2025', logo: '/how-i-work/power-apps.webp' },
      { id: 'C.05', area: 'UI UX', code: 'UI UX', name: 'UI UX certificate', issuer: 'Issuer · 2025', logo: '/how-i-work/figma.webp' },
      { id: 'C.06', area: 'UI UX', code: 'UI UX', name: 'UI UX certificate', issuer: 'Issuer · 2025', logo: '/how-i-work/figma.webp' },
      { id: 'C.07', area: 'RELEX', code: 'RELEX', name: 'RELEX certificate', issuer: 'Issuer · 2025', logo: '/how-i-work/relex.webp' },
      { id: 'C.08', area: 'AI', code: 'AI', name: 'AI certificate', issuer: 'Issuer · 2025', logo: null },
    ].map((item) => ({
      ...item,
      status: 'Placeholder',
      score: null as string | null,
      benefit: { title: 'What this means for you', body: 'Placeholder: one line on what this certificate changes for a client.' },
      detail: 'Placeholder: how it was earned, for example the number of courses and exams.',
      topics: ['Placeholder topic', 'Placeholder topic', 'Placeholder topic'],
      image: null as string | null,
    })),
  },
} as const
