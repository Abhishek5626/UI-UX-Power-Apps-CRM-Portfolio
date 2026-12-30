# HUD tap test (30 Dec 2026, queue item 7) - PARTIAL, rerun needed
Default picks, Wi-Fi copy 127.0.0.1:5292, headless Chrome --mute-audio. Phone 390x844 dpr2 with CDP touch events; desktop 1440x900 mouse.
Job: C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/tapjob.mjs (run: island/probe `node cdp.mjs 390x844 2 <job>` with Chrome on :9471).
Caveat: the run after the fix (c063700) ran two copies of the job at once on the same tab by mistake, so its rows can clash. Rows marked * need a clean rerun.

control | tap result | pass/fail
--- | --- | ---
ph Look around | phase play | pass
ph nav About | opens About (travel) panel | pass (opens); press sink 0 px | fail*
ph nav Contact | opens say-hello panel | pass (opens); sink 0 px | fail*
ph panel close (x) | panel closes | pass
ph nav Work | opens work sheet; tap again closes | pass
ph Work sheet drag down on handle | before: stays open; after fix: closes | fail -> pass*
ph Menu sheet drag down on handle | before: stays open; after fix: closes | fail -> pass*
ph Work sheet row 1 / menu Stamps row | missed: the tap came while the sheet was still rising (0.3 s, slow headless frames); test timing, not proven a bug | rerun*
ph nav sound | toggles sound | pass
ph name chip | opens menu sheet | pass
ph passport open/close via menu | not reached (see row above) | rerun*
ph pin -> panel (walk to door, tap context button) | prox showed "Pet the dog" near the door, so it was not the pin's prompt | rerun*
ph Ride with joystick held (2nd finger) | ride false -> true while walking | pass; sink 0 px | fail*
ph Jump with joystick held (2nd finger) | jump 0 -> 1 | pass; sink 0 px | fail*
ph joystick release | joy back to 0 | pass
ph zoom / locate | none on phone by design (pinch); zoom=1 is desktop only | n/a
ph toast | no overlap with any control | pass
ph nothing stuck open | all closed | pass
dk Work menu row 1 | opens my-work panel | pass*
dk help -> centre menu (menu=6) | opens menu | pass*
dk menu Stamps row -> passport | opens passport | pass*
dk stamps chip -> passport, close x | opens, closes | pass*
dk zoom +, -, all islands, back to me | + fired (cam in); the other three were "not on screen" during the clashing run | rerun*
dk toast | no overlap | pass*

## Pressed state
Measured 0 px on touch and on mouse. Before the fix, `:active` never turned on under CDP touch, and ui.css only scales (.97/.94) with no sink.
Fix c063700: UI.jsx marks the pressed button with .is-down on pointerdown, tracked per pointer so a second finger works; _mix.css adds `translate: 0 3px`.
Not yet proven: the after-fix run still showed 0 px, but that run is the clashing one.

## Fixes (commit c063700 on studio-page, not pushed; refresh_stable.sh run)
- Buttons sink 3 px while pressed (UI.jsx pressDown + _mix.css).
- Phone sheets: Grab strip (32 px, touch-action none) at the top of the Menu and Work sheets; dragging down more than 60 px closes the sheet (UI.jsx Grab + menu-1.css).
Shots: tap/ (before_*, after_ride_press.jpg, after_sheet_drag_*.jpg, ph_*/dk_* states).

## Rerun 30 Dec (helper, Chrome :9474, one run at a time) - NOT A TEST OF THE FIX
- Root cause found: the Wi-Fi copy never served c063700. Live .u-root had no onPointerDownCapture (React props only className/children), so .is-down was never set; :active never turns on under CDP touch either.
- Second bug fixed in 58e2791: React rewrites className on re-render (Ride turns is-on mid-press), which would wipe .is-down. Marker is now data-down (UI.jsx, _base.css, _mix.css). The skin press itself (_base.css: translate 0 var(--k-dy) 2-4 px, --k-down with inset shadow, 80 ms) was already right.
- refresh_stable.sh 58e2791 reported BUILD FAILED, so this rerun still ran the old bundle: press sink 0 px on Jump, Ride, nav icon (phone touch) and nav icon, zoom + (desktop mouse); box-shadow unchanged while held. Tap rows on the old bundle: phone 16 pass / 7 fail, desktop 15 pass / 9 fail; most fails are the sink check. Also failing: Work sheet drag-down (phone, sheet stayed open), passport scrim tap (phone), pin my-studio -> got my-work (both), dk passport close once.
- Next: fix the stable build (scratchpad/island_stable/build.log), refresh to 58e2791, run scratchpad/run9474.sh steps again (pressjob.mjs + tapjob.mjs).
- Shots: tap/press_{ph,dk}_<button>_{before,during}.jpg (old bundle).

## k2 rerun 30 Dec (helper, headless Chrome :9476 muted, Wi-Fi build 5292 at 7ca2626)
Press = touchStart held (phone 390x844) / mouse held (1440), 220 ms, then cancel. Sink from getBoundingClientRect top; shadow = computed box-shadow changed.
- Phone: name chip 2, About 2, Work 2, Contact 2, sound 2, Ride 4, Jump 4 px. All change shadow (nav rings did not before 7ca2626). Phone has no zoom/help/stamps chip (they live in the menu sheet).
- Desktop: name chip 2, About/Work/Contact/sound 2, Zoom in/out/all/back-to-me 3, How to explore 3, Stamps chip 2 px, all change shadow. The old "0 px on desktop" was the stale bundle: no rule overrides translate.
- Fix 7ca2626: nav-2.css `.u-root.is-phone .u-nav button` outranked _base.css's pressed box-shadow; added a pressed rule (--k-down).
- Sheet drag-down on the handle (phone): Work and Menu sheets follow the finger (translateY 200px) and close. Passport has no handle (by design, scrim/x close).
- Phone load, Fast 4G 9 Mbps/170 ms + 4x CPU, cache off: loadMs 13.4 s, 3.16 MB on the wire (7.5 MB decoded), 39 requests. Biggest: rapier wasm 571 KB, isl_travel 488, isl_studio 467, hero 391, isl_work 373, isl_brands 315 KB. Far over the 4 s goal.
- Sky strip: final/parity/raw_bld/k2/strip.jpg (4 frames 0.5 s apart, 1440). Clouds barely move in 1.5 s (slow drift, OK). Only ground birds near the fountain visible; no bird in flight in frame, so facing was not judged.
Scripts: scratchpad/k2/ (run.sh <tag> [load], press.mjs, load.mjs).
