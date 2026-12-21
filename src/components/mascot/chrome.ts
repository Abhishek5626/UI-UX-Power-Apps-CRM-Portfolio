/** The site's chrome (user's pick H "Lilac pastel", 20 Dec 2026, from the ?metal-board takes): intro, Run button, guide. */
import type { Finish } from './buddyHead.ts'

/** The guide's skin (user's pick B "Aurora", 20 Dec, from the ?mascot-board takes): no colour split, a soft gradient. */
export const SKIN: Finish = { top: '#ff9fc9', mid: '#ad97ff', bot: '#86c9ff', rim: '#ffffff', rimAmt: 0.22, gloss: 0, angle: -0.6, shade: 0.2, velvet: 1 } // velvet: Blender board pick C
/** The same gradient in CSS, for the orb the intro window melts into. */
export const SKIN_CSS = 'radial-gradient(90% 90% at 32% 22%, #ffe3f0 0%, #ff9fc9 26%, #ad97ff 60%, #86c9ff 100%)'

export const CHROME = { tint: '#efcdf0', /* pink-lilac, his own colours, so chrome blends into him */ shiftRed: 0.45, shiftBlue: 0.45 } as const
