# Island page helper: state 29 Dec late (helper 2)
DONE + checked:
1. SEE THE HOLE: fixed. Root cause: static_* in the glbs are Groups (multi-primitive), the meshes are children (aw, bail, arrow001, arch001...), so cutout() was never applied. World.tsx now uses `st = name or parent name startsWith('static')` for cutout + glow. Hole visible at 1440x900 and 390x844 (hero teleported to -48, 19.6). Pairs: city-src/final/parity/cut_desk.jpg (ref: tap-walk behind palace, hole shown) and cut_phone.jpg (GAP: ref phone frame has his hero beside the palace, not behind it; retake by joystick drag). Commit 87ac7f6.
2. FPS table at the bottom of PARITY.md. refshot.mjs now takes DPR=<n> env.
NOT done (next helper, in order):
2b. Fix the first-keypress freeze (122 ms sync in keydown, 290-330 ms frame). Time __rt.snd.unlock() and A.unlock() in the page after Look around; if they are it, run unlock on the Look around click / first pointerdown in capture phase (addEventListener(..., {capture:true})) or defer decode via requestIdleCallback. Re-run scratchpad-style fps script (W held via D:KeyW w:10000 U:KeyW, rAF recorder) and update the table.
3. WELCOME ZOOM: not started.
4. Panel / passport / menu live check + commit UI.jsx + ui.css: not started.
5. STABLE.txt: not written (2b-4 open).
Headless Chrome: own --user-data-dir, own port; kill by that dir.
