# Studio page hand-off (24 Dec 2026)

Branch `studio-page`, all local, nothing pushed. Last commit: 35ef9e9. Dev server "portfolio-studio" on port 5197, page `#/studio`.
Live staging (commit 99ccf62, so without the ticket animation and card tweaks): https://ui-ux-power-apps-crm-portfolio-isiihnmb7.vercel.app/#/studio
Deploy: `npx vercel deploy --yes` from the project folder (Preview only). Vercel free plan refuses after 100 deploys a day; retry later. After a new link is live, remove the old one: `npx vercel remove <host> --confirm-name <host>`.

## Decided this session
- Reflect-style effects (arch, beam, spire) and the pin-style streak aurora: rejected, removed.
- Hero, Services, How I Work, Testimonials, Contact: faint drifting colour discs (`.st-blob`, added by SectionFx.tsx, styled in studio-system.css). Recent Work aurora, Pricing sky, About haze stay as they are.
- Sections must NOT be `isolation: isolate`: Glint lives in the hero and travels over every section. Background layers sit at z-index 0, section content at 1.
- Cal Sans headings: tried, rejected. Headings are Inter.
- Pricing: flat icon (ring only, no tile), flat badge, bold price, no card strokes, dark Subscription card with the purple button, pill buttons. White ticket = plain notched stub (`paper-*-4.webp`); gold = `gold-*-3.webp`.
- Ticket open/close: dialog clipped to the card panel's box while the pass slides in the pocket, small face cross-fades into the big one, start and landing measured on the real elements (PricingStudio.tsx `aim`).
- Contact section (ContactStudio.tsx): three cards + Contact now button to cal.com. No hover lift. Tiles have tooltips/badges, the call can be muted and hung up, the meeting notes write themselves.
- Portfolio nav bar (`PortfolioNav`) is mounted on the Studio page; How I Work / All Projects go to the home page from here.

## State at the end of 24 Dec
- Phone previews: Cloudflare tunnel to port 5197 (see ~/.claude/CLAUDE.md, last section). No Vercel staging deploys any more.
- Done: phone contact layout (stacked cards), Glint's designed empty seat (presses in when he sits), flights that cross behind the cards, three ticked points on each pricing card, About word hop on the reference's measured timings, old-Wiza section gradients + corner dots at 55% strength.
- Waiting on the user: letters from `public/studio/bg-lab.html` (12 code-drawn backgrounds, A to L) and which section each goes on; a yes on `public/studio/toggle-lab.html` (pixel theme toggle from their recording) and how far dark mode should go (the Studio page has no dark styles yet).
- Deliberately not copied from adamperlis.com: it locks page scrolling while the words play.

## Not checked
Real phone for anything; the ticket animation by eye (verified by stepping the animation clock: start, 26%, 45%, rest, landing all on target for both tickets); hover effects by eye; desktop pricing; testimonial cards are placeholders and must not go to Production.

## Theme tokens (light and dark)
- All Studio colours come from one token rule at the top of `src/studio/studio-system.css` (selector `.studio`). Each token is `light-dark(light, dark)`; the comment above it lists every token and its role.
- How dark is switched: `ThemeToggle` sets `html[data-theme]`; the single rule `:root[data-theme='dark'] .studio { color-scheme: dark }` flips every token. No per-component dark rules, except the short "Dark only" list under the tokens.
- In the section files a colour is `var(--token)` when its light value is the token's, or `light-dark(#old-light, var(--token))` when light keeps its own exact old value and only dark comes from the token.
- To add a colour: pick the token by role (surface, text, line, shadow, accent) and write `var(--token)`. Need a light value no token has: `light-dark(#value, var(--token))`. A new role: add one `light-dark()` line to the token rule and one line to its comment. Never a raw hex on its own.
- To keep a piece light inside the dark page (a printed ticket): add its selector next to `.studio` on the token rule.
- Canvases: `SectionFx.tsx` (uniform `d` for the section gradients, `uD` for the About haze, and the work iframe's hash `#silk-light` / `#silk-dark`) and `PricingStudio.tsx` (uniform `dk`, night sky) read `html[data-theme]` and redraw on change.
- Not themed on purpose: hero stack card, terminal, skills tray and cartridges, call and meeting windows, app icons, the dark premium pricing card, gold ticket art, brand tiles, traffic lights, footer arcade (`.fa*`, `.ft[data-v='3']`), the theme switch itself.
- Other pages are untouched: the tokens and `color-scheme` sit on `.studio` only.
- `hero-copies.css` and most of `studio.css` are old variants not shown on the live page (v27); they got the same token pass but were not looked at in dark.
- The token pass was done by a script (property-aware: text, fill, gradient stop, ring, shadow each map to their own token). Check after any colour change: `npm run build`, then in dark no text under 4.5:1 and no near-white fill outside the list above.

## Footer game (24 Dec)
- Footer picker 1/2/3, default 3 = `FooterArcade.tsx` (shell, handheld console in CSS, D-pad/A/B) + `arcadeGame.ts` (town, art, loop) + CSS at the end of `footer-studio.css`.
- Controls: D-pad / arrows / WASD walk (hold), A / Z / Space = talk, feed the dog, open a stop's link; B / X = whistle for the dog or dismiss a message.
- Traffic: cars have green 7.5s of every 12s; townsfolk wait at the curb; if the player crosses on the cars' green, the driver shouts.
- `INSTAGRAM` in `arcadeGame.ts` is empty: the Instagram stop shows its line with no button until the handle is filled in.
- Art: code-drawn + Kenney RPG Urban Pack (CC0), see `public/studio/arcade/CREDITS.txt`. Pack people columns: 23 left, 24 front, 25 back, 26 right.
- Wanted by the user: seat the game in the Free3D "Gameboy" model (free3d.com/3d-model/gameboy-10824.html, Personal Use licence, no textures). The site's download did not complete from automation; the user needs to download the zip by hand.
- Before any push: merge origin/main and use the site's corner theme toggle (`PixelThemeToggle`) instead of Studio's own fixed `.tg`.

## Footer console = real 3D model (24 Dec, ongoing)
- `src/studio/handheld3d.ts`: three.js model built from primitives + painted canvases (mm units, 90 x 148 x 32). No downloaded mesh. Wordmark reads GAME BOY at the user's request (24 Dec), in our own type; no Nintendo logo.
- The game's screen stays DOM (`.fa-cab`), rotated by CSS with the same `--rx/--ry`; sizes come from `place()` in `FooterArcade.tsx` (`--cw`, `--top`). Scene is in CSS px, camera at the CSS perspective distance (1400).
- Reference to match: artstation.com/artwork/d8gPrQ (front, back, sides). Ongoing job: compare each side and close gaps (see the open list in the last report).
- Older CSS-shell rules (rounds 1-4 in `footer-studio.css`) are overridden by the round 5 block and can be deleted in a clean-up.
