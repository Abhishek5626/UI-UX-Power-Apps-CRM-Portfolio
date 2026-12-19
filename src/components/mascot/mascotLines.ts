/**
 * Everything the guide says. One line per card, read when that card settles in the middle of the board.
 * Draft for the user's review (19 Dec 2026): every line must stay true, and project names stay the NDA names.
 * The voice comes later; each line will get a recording and word timings, like adamperlis.com's guide.
 */
export const MASCOT_NAME = 'Glint'

export const introLine = `Oh, hello. I'm ${MASCOT_NAME}. I live in this portfolio and give the tours. Drag the board, I'll follow.`

/** Matched against the focused card's classes, first match wins. */
export const cardLines: readonly [selector: string, line: string][] = [
  ['.hero-introduction', 'That’s Abhishek. He designs the screens, then builds them in code. I’m the proof. Someone had to code me.'],
  ['.about-me-card', 'The human behind all this. Tap How I Work, he wrote down exactly how he runs a project.'],
  ['.project-card-tools-shipped', 'His toolbox. Figma to draw it, Claude to build it, and a lot of saying no in between.'],
  ['.project-card-building-in-code', 'Yes, that code is real. No, I don’t read it. I’m mostly shine.'],
  ['.project-card-designing-ai-product', 'He designs AI products. Agents, copilots, the bits where a human still says yes.'],
  ['.project-card-storytelling-play', 'Storytelling and play. Which explains me, honestly.'],
  ['.design-strategy', 'Strategy before pixels. He picks the problem first, then the screen.'],
  ['.work-experience', 'Where he works now, and where he worked before. Short version: he ships.'],
  ['.testimonial-card', 'Real people said these things. I checked. Very thorough, for a puddle.'],
  ['.music-card', 'His design soundtrack. You can’t skip the song. I’ve tried. No hands.'],
  ['.all-projects-card', 'Every case study in one place. Pick one, I’ll come with you. Portability is my one skill.'],
]

/** Project cards: the card's own title goes in front. Picked in turn, so two cards in a row never share a line. */
export const projectLines = [
  'Tap it and the whole story opens, decisions and all.',
  'A real client, a real problem. The names are changed. I’m sworn to secrecy.',
  'Problem first, then every screen that solved it.',
  'Open it, I’ll wait here. Looking shiny.',
] as const

/** Tap him: he spins into the next outfit and says why. */
export const outfitLines = [
  'Back to just me. Liquid, and proud of it.',
  'Shades on. Too much shine otherwise.',
  'Headphones. I’m listening. To nothing. I have no ears.',
  'Party hat. Every shipped project is a party.',
] as const
