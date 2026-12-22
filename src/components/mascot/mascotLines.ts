/**
 * Everything the guide says. One line per card, read when that card settles in the middle of the board.
 * Draft for the user's review (19 Dec 2026): every line must stay true, and project names stay the NDA names.
 * The voice comes later; each line will get a recording and word timings, like adamperlis.com's guide.
 */
export const MASCOT_NAME = 'Glint'

/** Hatched: a quick hello centre stage (like Buddy's "Oh! Hi!"), then the rest once he's in his seat. */
export const helloLine = `Oh! Hi! I'm ${MASCOT_NAME}.`
export const introLine = "I give the tours here. Drag the board, I'll follow."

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

/** Tap him: one full turn into the next outfit (Buddy's order), then a line about it. Drafts for the user's OK. */
export const OUTFITS = ['dapper', 'artist', 'cool', 'build', 'royal', 'cosy', 'wizard', 'party', 'none'] as const
export const outfitLines: Record<(typeof OUTFITS)[number], string> = {
  dapper: 'Top hat and bow tie. This portfolio has a dress code.',
  artist: 'A beret. Very designer. Very French. Very me.',
  cool: 'Shades and headphones. Focus mode, on.',
  build: 'Hard hat on. He builds it in code, I supervise.',
  royal: 'A crown. Ruler of this tiny corner.',
  cosy: 'Beanie season. Soft hat, soft me.',
  wizard: 'Wizard hat. Figma to code, like magic. Almost.',
  party: 'Party hat! Every shipped project gets one.',
  none: 'Back to just me. Soft, round, and proud of it.',
}

/** Temper (user, 20 Dec): quick taps annoy him, more make him angry, keep going and he opens up. Drafts. */
export const annoyedLines = ['Easy. I am right here.', 'That is a lot of tapping.', 'Are you testing me?']
export const angryLines = ['Okay. Now I am getting hot.', 'One more and I am coming over there.']
export const crackLines = ['Still going? Something is about to crack.', 'I am cracking. Literally.']
export const furyLine = 'THAT. IS. IT. I am boiling over here!'
export const dareLine = 'Psst. Tap me fast. I dare you.'
export const eggLine = `You found it! You found my Easter egg! Look, I cracked. I'm ${MASCOT_NAME}, Abhishek's AI guide. Right now he's looking for his next UI/UX role. Got one in mind? Tell him on LinkedIn, he reads every message.`
export const chatLine = `Fine, you have my full attention. I'm ${MASCOT_NAME}, Abhishek's AI guide. Right now he's looking for his next UI/UX role. Got one in mind? Tell him on LinkedIn, he reads every message.`
export const goodbyeLine = 'Thanks for hearing me out.'
export const LINKEDIN = 'https://www.linkedin.com/in/abhishek-kashidd/' // the UI/UX profile (user, 22 Dec)
