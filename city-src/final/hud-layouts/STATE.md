# HUD layouts: state (30 Dec, helper 1 handed back at its token limit)

## Done and checked
- Mobbin: 2 standard searches (limit 6, iOS). 10 picks logged in mobbin_refs.py under island-hud.
- REFS.md written: 2 refs per layout. Thumbnails are in refs/L1a..L5b_*.jpg.
- Dev server 5207 answers 200. refshot.mjs needs a Chrome with CDP on port $CDP_PORT (default 9444). Start your own headless Chrome with --mute-audio on another port (e.g. 9471) and close it after.

## Not done (nothing in the code changed yet)
1. JSX hook in src/ui/UI.jsx TopBar: wrap the .u-name button and the <nav> in
   `<div className="u-top" style={{ display: 'contents' }}>`, with Menu/WorkMenu staying outside. With no box, the default output is the same. Layout CSS sets `display: flex !important`.
2. Loader: after the SKIN lines in src/ui/preview.jsx (./layouts) and src/main.tsx (./ui/layouts):
   `const LAYOUT = new URLSearchParams(location.search).get('layout'); if (LAYOUT && /^[1-5]$/.test(LAYOUT)) import(\`./layouts/layout-${LAYOUT}.css\`);`
3. CSS in src/ui/layouts/layout-1..5.css. Never edit ui.css (someone else has uncommitted edits in it). Use `.u-root.is-phone ...` / `.u-root.is-desk ...` for specificity. For backgrounds and shadows use var(--u-card) and var(--k-panel-sh, var(--u-shadow)) / var(--k-up, var(--u-shadow)) so the skins carry through. The skin nav background is `!important`, so the transparent nav inside a dock needs `.u-root .u-top .u-nav { background: transparent !important }`. Use `translate`, not `transform`, for centring (the animations use transform).
   - L1 Map sheet (AllTrails): phone .u-name becomes a full-width bottom peek sheet (radius 24 0, ::before drag handle, name left, progress right). Joystick and acts lift above it. Menu, work, panel and passport become bottom sheets (panel top ~22%, handle, slide up with its own keyframes plus an .is-out exit). Desk: the panel is a centred bottom sheet 560 wide, the menu a bottom-left sheet.
   - L2 Corner HUD (Dott/Instagram): compact name chip with count top-left (44 high). Nav becomes a top-right vertical stack of 48px round buttons: text font-size 0, icons from ::before mask SVG data URIs (user/briefcase/mail), sound shown on the phone too. The menu becomes a left side drawer, full height. Work drops left of the stack. Toast under the chip.
   - L3 Floating dock (OpenTable): .u-top becomes a bottom-centre pill dock (name+count, About/Work/Contact, sound). Phone controls lift by about 72px. The menu and work open as a centred card above the dock. Panel and passport become centred floating cards (phone inset 16, desk 560 wide, bottom above the dock) with card-in keyframes.
   - L4 Split (Google Maps): .u-top becomes a full-width top bar (left/right = --u-pad, space-between). The menu drops under the bar. Desk panel and passport: a right card at top 88, right 24, bottom 24, 420 wide. Phone: a full-width sheet from top 80 with radius 24 0, sliding up.
   - L5 Minimal (Instagram pin/Apple Maps): .u-name becomes a 52px round button (text hidden, mask icon, count badge from .u-pp__n). Nav is hidden unless `.u-root:has(.u-drop)`, then it shows as a row beside the button. Panel and postcard become small cards above screen centre with a ::after tail pointing at the hero/pin (phone left/right 16, bottom calc(50% + 32px); desk 380 wide). The phone passport becomes a centred card inset 16.
4. Proof (all not done): shots at 390x844 for play, menu, panel and passport, and 1440x900 for play and panel, per layout, with skin b and c checked. One JS call measuring left/right gaps of .u-name, .u-nav/.u-top, .u-drop, .u-panel, .u-pass, .u-post, .u-joy, .u-acts. Check 44px taps and no overlap with .u-joy/.u-acts.
5. Boards: row_1..5.jpg (ref thumbs first, then shots) + board.jpg with labelled rows.
6. Commit only the new files + UI.jsx/preview.jsx/main.tsx hook lines on studio-page, ending "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". Never push.

## Helper 2 (30 Dec): built, shot once, NOT visually reviewed
- Built: src/ui/layouts/_common.css + layout-1..5.css; `.u-top` display:contents wrapper in UI.jsx TopBar; ?layout= loader in preview.jsx + main.tsx (game page check: L3 .u-top = flex).
- Shots (first pass, before the 44px fix) in scratchpad shots/; row_1..5.jpg + board.jpg built from them (board.py, shoot.sh, measure.js in the helper scratchpad; copies in this folder).
- Measured (phone left/right): joy 16 / acts 16 all layouts; no overlap with joystick/Ride/Jump in any state.
  L1 sheet 0/0, nav 188/16. L2 chip 16, stack 16, drawer 0/60 (by design). L3 dock 27/27 (desk 552/552), cards 16/16. L4 bar 16/16 (desk 24/24), sheet 0/0. L5 button 16, cards 16/16.
- Fix added after the shots, NOT re-shot: _common.css 44px min for .u-btn--s (was 40), default nav buttons (40/42), sound icon (42).
- NOT done: look at board.jpg; re-shoot after the 44px fix (bash shoot.sh <scratch> <out>, CDP 9471, own headless Chrome --mute-audio); check L5 tail + L1 desk sheet visually.
