# HUD mixer state (helper hand-back, 30 Dec 2026)
DONE + checked
- Slot CSS: island/src/ui/mix/*.css (nav1-5 chip1-5 menu1-5 panel1-5 toast1-3 pass1-5 ctrl1-3 zoom1-4 icon1-3) + _mix.css base (shared --m-* vars) + load.js.
- Loader imported in src/ui/preview.jsx and src/main.tsx (one line each). ?layout and ?skin untouched. ui.css untouched.
- Loader rules: nav=4 forces chip=4; chip=4 without nav 3/4 becomes chip=2.
- 3 phone combos shot (final/hud-mixer/shots/c1..c3_*.jpg, sheet combos_sheet.jpg); measure.js: no overlap with joystick/Ride/Jump, no tap < 44px, joy 16 left = acts 16 right, top bar 16/16, dock 77/77.
  C1 nav=3&chip=3&menu=1&panel=3&ctrl=2&toast=3 | C2 nav=4&menu=3&panel=1&pass=4&ctrl=3&skin=b | C3 nav=2&chip=5&menu=2&panel=5&toast=2&ctrl=1&skin=d
KNOWN conflicts
- nav=2 + panel=5: anchored card runs under the right icon stack (fix: panel-5 right = pad + var(--m-right)).
- menu=1/3 sheets cover the joystick while open (intended, modal).
- chip=3 + nav=3 stack 148px above the bottom edge before the controls: tall on phone.
NOT DONE
- mixer.html (tiles, sticky iframe preview, state switcher, combo string + Copy my picks, localStorage). Next helper: build island/mixer.html with vanilla JS; SLOTS list from src/ui/mix/load.js and rows from BREAKDOWN.md; tile crops by shooting each option with refshot.mjs (CDP Chrome --mute-audio) + ref thumbs in final/hud-layouts/refs and final/hud-refs.
- mixer shots at 390x844 / 1440x900; desktop combo shots; index.html game check with mix params; zoom slot never shot.
- Server listens on 127.0.0.1:5207 only: phone needs a cloudflared tunnel.
