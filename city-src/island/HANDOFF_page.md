# Island page helper: state 30 Dec (see-through helper)
DONE + checked (commit 26c94e1, src/cut.ts + src/World.tsx):
- See-through cut now on ALL scenery: static_* and trees_* materials (cutout chains onto sway/glow; cache key = prev.toString()).
- One eased global uCutOn (rate 8): on while the hero(+UP)->camera ray hits any of 105 occluder boxes = 9 place footprints + 52 colliders with 2*c[5] > 1.5 m (rotated -> AABB) + 44 trees (1.3 m half, 5 m tall from base z), padded R*0.5. Footprint loop dropped; uBld kept for hover only. Instanced-safe vCutW.
- Pixel maths: gl.getDrawingBufferSize (gl_FragCoord space), radius = R*zoom*(buffer.h/css.h). Checked 393x667 DPR3 iPhone UA (renderer caps to 2) and forced 1.5: hole centred on the hero, same size. Ground: feet test only.
- Proof: city-src/final/parity/cut_phone_r2.jpg (top DPR3/cap2, bottom DPR1.5; studio, brick house, tree, McDonald's kit) + cut_brick.jpg. __rt.cut = {on, hit, box, px, boxes}.
- Dog mirror bug: YES, same as hero. Fixed (Hero.tsx Dog): yaw = atan2(dx, D[1] - hero.y). Math only, not eyeballed.
NOT done / NOT checked:
- Tree: ray hit the tree box but the tree was not visibly in front of him in the shot; tree cutting not visually proven. Re-shoot exactly behind a tall tree.
- Intro card covers lower half of the cut shots (cutjob.mjs does not click Look around).
- Step 3 strips NOT run: motion_turn.jpg / motion_mount.jpg, roll sign, wheel spin axis, 180 turn time on both sites. Harness: island/probe/cdp.mjs (node probe/cdp.mjs 390x844 2 <abs job.mjs>; job exports default async ({ev, shot, sleep, key, send, w, h}); headless Chrome on 9471). Job to write: click "Look around", hold W 1.5 s then S with 50 ms clip shots, log __rt.G.hero.yaw per rAF for the 180 time; W + Shift for mount/dismount. His site loads headless fine (same "Look around" button).
- Birds (Hero.tsx Bird, rotation.y = -a while circling): tangent maths says a + PI if model faces +Z. Not checked, not changed.

# Island page helper: state 30 Dec (motion helper)
DONE + checked (commit 9baf1b9, src/Hero.tsx only):
- ROOT BUG found: the model was drawn mirrored on every N/S move (rotation.y = yaw, but game y = -three z). Now three yaw = PI - yaw. Probe: holding W, toe dir (-0.08,-0.21) vs vel (-1.96,-3.15) = same way (before: z flipped).
- Foot turn = his: faces INPUT, yaw += clamp(diff*min(1,dt*30), +-15*dt); pivotBrake 16 when grounded, speed > 1.2*BODY, dot < -0.5. 180 turn measured 228 ms (his formula pi/15 = 209 ms, +9%). His site NOT measured.
- Board: lerp(5,2.1) steer, x0.35 air, |diff|>2 = brake (below 0.5*BODY it turns instead: shortcut). Fixed old bug: coasting with no input braked at 7 instead of friction 0.9.
- Mount: yaw snaps to velocity, boardSpeed max(speed, 2.2*BODY) (probe 4.03 at 150 ms), first kick, jump_up hop, scooter pops in 220 ms (ease-out cubic, +0.5*BODY, scale 0.6->1, roll flip in). Dismount: 0.55 speed, scooter stays, arcs 0.55*BODY, full flip, shrinks after 60% of 520 ms, 6-puff poof (instanced 48). Wheels spin speed/radius.
- Pose: pitch/roll/squash (his PH, units / BODY), roll -> ride_lean_L/R blend, blends ride 14 / air 12 / rest 10. Air clip was 'jump' (no such clip -> bind pose in air); now jump_up one-shot + fall.
NOT done / NOT checked:
- Not eyeballed: no strip yet of turn, lean, mount pop, dismount flip, poof, wheel spin axis (assumed local X), roll sign (reasoned, not seen).
- Dog (Hero.tsx Dog, rotation.y = atan2(dx,dy)) likely has the same mirror bug. Unchecked.
- Step 4 see-through on phone: NOT started. Found: cutout() only patches 'static*' meshes and only cuts inside WORLD.places footprints (9). Trees ('trees_*' meshes) and kit buildings outside places never cut. Plan: patch trees too (cut.ts cutout chains onto sway), add occluder boxes from colliders with height > 1.5 + trees ([x,y,z] in island.json, ~1.3 m half, 5 m tall), drive one eased global uCutOn = any box hit by the hero->camera ray, and drop the per-fragment footprint loop (keep uBld for hover). Then test 393x667 DPR 3 iPhone UA (refshot.mjs DPR=3) + capped DPR; shoot cut_phone_r2.jpg, cut_brick.jpg.
- Step 5 proof strips motion_turn.jpg / motion_mount.jpg (his site on top, 390x844, 0.05 s): NOT done.
Tools: scratchpad ev.mjs (CDP eval on 9470) and t2.js (turn/mount probe) are in the helper scratchpad, may be gone; easy to remake.

# Island page helper: state 29 Dec night (helper 3)
- Helper 4 (29 Dec): BODY verified (top speed 3.715 = 1.9*BODY, jump peak +1.13 m, scooter left 14 m/s untested), CLIP_V walk 1.2*HS (cadence 4.1 vs his 4.5 steps/s, ~14% foot slip, real fix = shorter clip stride), prox pill cleared outside hero view. Commits d838c4f, 8a78bab. Numbers in PARITY.md "Walk motion r2"; strip final/parity/motion_walk_r2.jpg.
DONE + checked:
- First-key freeze re-measured (headless Chrome 159, 1440x900 DPR1, CDP Profiler on the first W keydown): NOT caused by A.unlock/SND.unlock. The 250-600 ms frame was native "(program)" time, no JS keydown handler in the profile. Repeat runs (nokey / view change only / W key) showed NO spike over 34 ms in any of the three, so it does not reproduce now (warm cache). unlock code left unchanged. Probe: scratchpad prof.mjs (Profiler bucketed by 50 ms).
WIP, NOT committed, NOT verified (src/Hero.tsx working tree):
- Gliding fix: new `export const BODY = HS * 1.15` (our hero vs his on-screen-equal zoom, World.tsx zoomRange comment). P speeds, accels, brakes, jump, gravity, fall, board numbers, stepEvery, arrive radii multiplied by BODY in a loop after P; speed thresholds (yaw 0.3, blend 0.5, bump 0.5, stuck 0.15, steps 0.4, one-shot 0.6) x BODY. Kept unchanged on purpose: autostep 0.3, snap 0.35, capsule, path.ts 0.3 steps (tied to world geometry, not body). CLIP_V unchanged, so walk timeScale goes 0.8 -> ~1.56.
- Proof not done: in-page recorder scratchpad walkm.js (foot_l / foot_r bones exist) installs via eval (ins.txt) but its stats promise returns undefined (likely Math.max/empty filter on hero feet). Fix it, then measure planted-foot speed, steps/s, top speed.
NOT done (next helper, in order):
1. Make walkm.js work, verify BODY fix in the live page (feet planted < 0.05*HS m/s, no wall-clipping, jump onto ledges still sane, scooter 14 m/s acceptable?), then commit src/Hero.tsx.
2. Measure his video city-src/final/ref_video/ref_phone_walk.mp4 (1180x2556, ~40 fps avg, 586 frames): steps/s, hero-heights/s walk + skate, camera trail lag + settle, joystick knob travel vs speed, rest -> full speed frames. Match ours. Paired strip -> city-src/final/parity/motion_walk_r2.jpg.
3. UI from video: island chip (name, role, years), pin labels ("Work · Zello"), verb per target in proximity pill ("Open Zello", "Read the memory"), Skate button dark while active.
4. Bugs: "Open My Studio" pill stays on every island (prox not clearing); sea is flat haze (needs ripples, shallow rim, sky gradient).
5. Then original list: walk freedom (W walks into hall from spawn), welcome zoom pairs F_{phone,desk}_01_welcome.jpg, panel/passport/menu check + commit UI.jsx + ui.css, cut_phone.jpg retake, STABLE.txt, fps table rerun (PARITY.md).
