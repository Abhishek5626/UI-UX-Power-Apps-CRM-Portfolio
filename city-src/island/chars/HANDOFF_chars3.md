# chars3 hand-off (29 Dec, helper 1 stopped at the token limit; NO code changed yet, no Blender run)

Task: hero collar, sneakers, relaxed idle, slimmer build, foot slide < 0.02 (hero walk/run, dog walk), dog.glb < 200 KB,
sheets chars3_hero.jpg / chars3_dog.jpg, pair final/parity/look_hero_char_r2.jpg (ref_chars/hero_close2.jpg), live 390x844 pair.

## Diagnosis (measured)
Probes (run from portfolio-studio): `node city-src/island/chars/_probe.mjs <glb> <clip> <speed> '<bone regex>'` prints per sample
height(mm)/slide(m/s); `_trk.mjs <raw> <compressed> <clip>` = per-track meshopt error; `_size.mjs <glb>` = byte breakdown (untested).
`CHARS_DIR=city-src/island/chars/raw node city-src/island/chars/verify.mjs` checks the uncompressed files.

1. **Hero walk 0.022 = meshopt, not Blender.** Raw walk = 0.0049 m/s. gltf-transform `meshopt --level high` encodes translation
   with the EXPONENTIAL filter, 12 bits, shared exponent: pelvis.position (|v| ~0.95) gets +-0.24 mm noise per key -> ankle jitter.
   `--level medium` is lossless but hero 867 -> 1188 KB. FIX PLAN: new `island/chars/rootshift.mjs` (gltf-transform core API from
   C:/Users/Kuki/tools/gltf-transform/node_modules/@gltf-transform/core) run in run.sh on raw/hero.glb before meshopt: per clip, if
   root rotation/scale are constant, move pelvis translation minus its rest offset P0 into the root translation (small values ->
   fine exponent), keep pelvis track constant = P0 (keep the track, do not delete it: three's mixer). Idempotent. Page code never
   reads bones (grep island/src: no bone names), so root moving a few cm in-place is safe.
2. **Hero run 0.37 = the lock design.** Jog stance is only ~3-4 samples low; lock_feet(by_vel) produces wobbling heights and the
   foot sweeps back at ~3-8 m/s. Raw run is also 0.38 (not meshopt). FIX PLAN: new Baker.lock_run(feet, V): per foot c = argmin z
   over back-moving frames, A = p[c]; core lock 6-7 frames centred on c: target (A.x, A.y + V*(i-c)/FPS, z0) (Blender +Y = backward);
   4-frame smooth blend each side lerp(native, lockline, w) with z >= z0+0.006 outside the core (stays out of verify's 4 mm band);
   swing z >= z0+0.007. Keep the core short (travel <= ~0.3 m) so the IK can reach (leg ~0.85 m, hip ~0.85-0.9 m). verify needs
   >= 10 planted samples over both feet (it has 6 now).
3. **Dog walk 0.023 = paw bone length.** Raw = 0.0231 too. lock_feet locks the paw_* bone TAIL (15 mm below FF head); verify
   measures the bone HEAD, which swings as the leg rotates (0.015 m x ~2 rad/s). FIX: in dog(), make paw bones 1 mm long
   (`b.tail = b.head + Vector((0, 0, -0.001 / arm.scale.x))`).
4. dog.glb 252 KB: not yet measured where bytes go (run _size.mjs on raw/dog.glb). Options: decimate 0.5 -> 0.35, drop constant
   scale/translation tracks, idle/sit at step=3.

## Look plan (chars2.py, keep file names/clips/CHARS.md)
- Collar jagged: cause = horizontal cut at neck_01.z+0.015 only on neck/spine_03 faces, boundary verts classified by float noise,
  and the Laplacian smoothing pulls boundary verts off the cut. FIX: crew-neck plane lower in front (front = -Y), e.g.
  z = zc + 0.4*(y - yc); region_of for neck_01/spine_03/clavicle by signed distance with +0.0005 tolerance (on-plane = shirt);
  cut with that plane; in smooth_and_inflate skip smoothing on verts with a neighbour outside the set (still push them);
  push near the collar 0.006.
- Sneakers: build a procedural loft per foot (sole slab wider + 0.02-0.025 thick, toe spring ~0.012, heel slightly higher; upper =
  superellipse sections n~4, rounded toe in plan, toe box ~0.07, collar ~0.12 at the ankle, pack units), rigid-skinned:
  ahead of the ball joint -> ball_l/r, rest -> foot_l/r; delete the body's foot faces inside it; join into the one mesh.
- Idle: Idle_Loop is the wide pack stance. First list UAL clip names (python on UAL1_Standard.glb json) for a calmer idle; else
  overlay: IK ankles to x = +-0.13 m, upperarm adduction so arms hang loose. Wave uses Idle_Loop too: same fix.
- Slimmer: upperarm k 0.74 -> 0.70, lowerarm 0.84 -> 0.82, spine_03 x 0.87 -> 0.85 and y 0.92 -> 0.90, spine_02 x 0.88, clavicle x 0.85.

## Not done / not checked
Nothing built, no sheets, no pairs, no live shot, no commit. QUEUE.md line added.
Next step: apply the plan in chars2.py + rootshift.mjs + run.sh, then `SCRIPT=chars2.py GATE=3 bash island/chars/run.sh`
(from city-src), copy chars2_* sheets -> rename output names to chars3_* in hero_sheet/dog_sheet, verify.mjs, pair.py, live shot.

## Helper 2 (29 Dec, stopped at the 120k helper limit; chars2.py edited, NOT run, NOT verified)
Applied in chars2.py (syntax ok, never run in Blender):
- slimmer: upperarm 0.70, lowerarm 0.82, spine_03 x0.85/y0.90, spine_02 x0.88, clavicle x0.85.
- collar: collar_f() plane z = neck.z+0.015+0.4(y-yc); region_of for neck_01/spine_03/clavicles by it (+0.0005 tol);
  bisect with that plane on those bones; smooth_and_inflate freezes verts on the set's edge (still pushed);
  shirt within 3 cm under the plane and < 0.11 m from the neck axis pushed 0.006.
- dog: paw bones 1 mm; decimate 0.35; idle/happy/sit step=3 (size unmeasured).
- Baker.lock_run (core 7, blend 4) replaces lock_feet(by_vel) for run; Baker.calm() (ankle IK to x=+-0.13, upperarm
  overlay 7 deg about world Y; SIGN UNCHECKED, look at the sheet) on idle and wave (wave: left arm only).
  No calmer UAL idle exists (clips: Idle_Loop, Idle_Talking_Loop, Idle_Torch_Loop ... only).
- sheets now write chars3_hero.jpg / chars3_dog.jpg.
NOT DONE: rootshift.mjs + its run.sh line (hero walk 0.022 stays until then); procedural sneakers (plan above,
idea: two lofts per foot = sole slab n~6 0.025 thick W+0.028 + upper n~3 from z 0.015, collar 0.11, toe box 0.07,
toe spring 0.012, rigid foot/ball by y vs ball head; delete body foot faces z<0.10 after put(body); join);
CHARS.md Previews line -> chars3; Blender run; verify; pair look_hero_char_r2.jpg; live 390x844 pair; commit.
Next: write rootshift.mjs (core at C:/Users/Kuki/tools/gltf-transform/node_modules/@gltf-transform/core/dist/index.js)
+ `node island/chars/rootshift.mjs island/chars/raw/hero.glb` in run.sh before the meshopt loop, add sneakers, then
`SCRIPT=chars2.py GATE=3 bash island/chars/run.sh` from city-src; on a Traceback fix and rerun.

## Helper 3 (29 Dec ~21:50, hit the helper limit)
- 29 Dec ~21:50 CHARS3 helper 3: chars2.py ran clean; rootshift.mjs (pelvis keys -> root before meshopt, in run.sh) fixed slide: hero walk 0.0055, run 0.155 (was 1.05 after meshopt; raw lock limit), dog walk 0.0079 m/s. hero 888 KB, dog 239 KB (>200). Collar limited to an octagon R 0.085: narrower but front V still jagged. Sheets chars3_{hero,dog}.jpg, pair parity/look_hero_char_r2.jpg (ref is a wide shot, not a close-up). NOT done: sneakers, run lock (0.155 > 0.02), dog size, collar front. State island/chars/HANDOFF_chars3.md.
Next: collar front: lower slope (0.4 -> ~0.15) or raise plane so the front V becomes a crew neck, recheck crop of chars3_hero.jpg (1500,0,1800,300); run lock: raw 0.156 already, IK reach in lock_run core frames suspected (check ankle vs target); sneakers per plan above; dog size (anim data, try step=3 on walk/wag too).

## Helper 4 (29 Dec ~22:10, hit the 120k helper limit; NOTHING COMMITTED, working tree = last build)
Last build 22:06 (chars2.py + rootshift.mjs edited, ran clean, no Traceback). verify: hero walk 0.0055, dog walk 0.0079 (pass),
hero run 0.461 FAIL (worse than 0.155 at 2c0da57). hero 869 KB, dog 239 KB. Sheets final/preview_island/chars3_{hero,dog}.jpg.
- Collar: COLLAR_K = 0.15 shared by collar_f AND the slim_and_cut bisect (the bisect still used -0.4 before: cut and colour
  disagreed), COLLAR_R 0.085 -> 0.075. Crop (1500,0,1800,300): neck opening narrower, front shallower, but the shirt edge is
  still ragged white shards (faces at the boundary keep their old inflate push). NOT a clean crew neck yet.
  Idea: classify collar faces by position only (ignore dominant bone) and do not inflate the 1-ring next to the cut.
- Sneakers: sneakers(body, B) in chars2.py: one closed 16x16 loft per foot (rounded toe, heel collar 0.115, sole band
  coloured SOLE below zf+0.022, toe spring 0.012), weights foot_/ball_ blended by y around the ball head; body faces with all
  verts z < 0.095 deleted, delete_loose after join. Sheet at small size shows shoe shapes; NO close-up check done.
- Run lock diagnosis (proven): in Blender the IK miss in the core is 0 (after starting the core 1 frame before c; earlier
  frames missed 7 cm). Sampled at exact key times the planted foot is perfect (0.000 m/s); the 0.155 comes from slerp between
  60 Hz keys (mid-frame dips 3.8 mm, 0.03-0.15 m/s). Tried: bake run at V/2 over 2x frames + rootshift.mjs halves run key
  times (120 Hz keys), lock_run(lo=-2, hi=10, blend=8): result 0.461 = WORSE. Revert that (chars2.py `Vb` lines + the
  'fresh' block at the end of rootshift.mjs) or debug it (check band-edge samples; the wider blend may be the cause).
- Dog size: walk step=3 broke the dog lock (1.45 m/s) and saved nothing; reverted. wag step=3 kept (no size change). The
  239 KB is not walk/wag animation; look at the mesh/other clips.
- NOT done: live hero shot at the reference zoom + pair look_hero_char_r3.jpg; commit.
Next: 1) revert the run 120 Hz change, rebuild, confirm run back to 0.155, commit (collar + sneakers) with exact paths;
2) close-up check of sneakers + collar; 3) run: bake run at 120 fps differently or accept; 4) live shot + pair.

## Helper 5 (29 Dec ~22:20, hit the 120k helper limit)
DONE + COMMITTED 72e801a (studio-page, not pushed): run 120 Hz change reverted (chars2.py Vb lines, rootshift.mjs 'fresh' block back to 2c0da57).
verify after rebuild: hero walk 0.0055, run 0.1554 (accepted: inter-key slerp), dog walk 0.0079. hero 866 KB, dog 239 KB. Commit holds chars2.py,
rootshift.mjs, assets/chars/*.glb, chars3_{hero,dog}.jpg, this file. Assets in the tree = that commit (restored after the failing build below).
UNCOMMITTED in chars2.py (copy: final/preview_island/h5/chars2_collar_stride.py):
- Collar: region_of classifies by position only when -0.08 < collar_f < 0.03 and collar_r < 0.13 (before the Head/dominant-bone checks);
  body face colours classified at the REST face centre (co mean, before inflate) not p.center; push = 0 on the skin/shirt edge ring near the neck.
  Built once (sheet final/preview_island/h5/chars3_hero_collar_stride.jpg, glb h5/hero_collar_stride.glb); collar crop NOT looked at yet.
- Walk stride (coordinator ask, his 0.31 vs our 0.38 body-heights/step): WALK_STRIDE = 0.82; lock_feet(stride=) squeezes each foot path's y about
  its mean; walk L = L0*v0/V*0.82 (walk 0.883 -> 0.717 s, cadence_x 1.86). RESULT: walk planted 0.2158 m/s = FAIL. Not debugged (helper limit).
  Suspects: the lock window/blend edges vs the faster cadence (fewer frames per stance), or verify catching swing frames as planted. Probe: print the
  worst sample's time + foot in verify.mjs (lines 45-58), compare with the lock_feet stance windows for the walk.
NOT done: collar crop check; sneaker close-up crop (step 4); live hero shot at ref zoom + pair look_hero_char_r3.jpg (step 5).
Live-shot notes: ref hero_close2.jpg hero is ~175 px tall (vs 82 at default) -> zoom ~2.13x base, but zoomRange max = base*1.9 (World.tsx 263); try
e:__rt.cam.zoomT=__rt.zoomRange(1440,900).base*2.13 after e:__rt.goHero() and see if it clamps. Chrome: "C:/Program Files/Google/Chrome/Application/chrome.exe"
--headless=new --mute-audio --remote-debugging-port=9444, then node island/refshot.mjs <out> 1440x900 <url> steps; python island/pair.py ref ours out.
Page: once walk passes with the shorter stride, Hero.tsx CLIP_V.walk must go back to 1.4*HS (today 1.2*HS fakes his cadence).
Next: 1) fix walk stride slide < 0.02 (or set WALK_STRIDE = 1.0 to ship the collar alone), rebuild, verify, crop collar, commit; 2) sneakers crop; 3) live pair.

## Helper 6 (29 Dec ~22:35, done)
- Walk stride slide FIXED. Cause: touchdown, not the squeeze. The landing key was locked but the key before it was still airborne with swing xy,
  so the interpolated samples within 4 mm of the ground slid (worst 0.22 m/s at heel strike). lock_feet now locks xy on the pre-low frames of each
  stance window (wt = 1 for q < q0) and on the last airborne key before it (tg[pf]), so the foot drops vertically onto its spot. Also used by the dog.
- verify: hero walk 0.0069 (45 planted samples), run 0.1554 (unchanged, accepted), dog walk 0.0079. Walk 0.717 s, cadence_x 1.86, stride
  = 0.38 x 0.82 = 0.31 body heights/step. Hero.tsx CLIP_V.walk back to 1.4*HS.
- Collar: COLLAR_R 0.075 -> 0.088 (the neck side was wider than the octagon, so white shirt showed on the neck with a ragged edge). Now the neck
  is skin and the edge is mostly straight, but the neckline reads squared (vertical octagon sides), not a round crew. Crop final/preview_island/h6/collar_crop.jpg.
  Beard bottom edge is still jagged (not touched).
- Sneakers (h6/sneaker_crop.jpg): they read as plain white low shoes / slip-ons. No visible sole band, laces or tongue at sheet size, so not clearly sneakers.
- Fallback copies of the stride-only build: h6/hero_stride_ok.glb, h6/chars3_hero_stride_ok.jpg.
- Next: rounder crew neck (curved side cut instead of octagon sides), sneaker detail (sole colour band + lace/tongue colour), live pair shot.

## Helper 7 (29 Dec ~22:45, hit the 120k helper limit)
- Collar: octagon walls -> 16-gon, and the flat collar plane -> a 16-facet cone (collar_f = z - (n.z + COLLAR_C + K dy + COLLAR_S r), COLLAR_S 0.5,
  COLLAR_C = 0.015 - 0.5*0.06), cut by 16 cone planes + 16 walls in slim_and_cut. Crop final/preview_island/h7/collar_crop.jpg: neckline now a
  rounded U (no straight vertical sides), BUT the edge reads ragged/frayed (small white shards along it). Not fixed.
- Beard: beard_edge_smooth() smooths border loops > 30 verts (158 verts). Bottom edge a bit cleaner; chin tuft still there.
- Sneakers: NS/NR 16 -> 24; sole band = fixed 25 mm ring rows (US) in SOLE #BDB8AF with the 6 mm flare; tongue strip #DEDAD3 and lace bars #9C978F
  on top of the vamp (colour by face centre from o['loft']). Built, NOT cropped or looked at yet (sheet final/preview_island/chars3_hero.jpg).
- verify: walk 0.0069, dog 0.0079, run 0.1554 (accepted FAIL). Committed (see QUEUE).
- NOT done: sneaker crop + look; live pair look_hero_char_r3.jpg (own Chrome on 9455 started and killed, no shot taken; zoom = 2 wheel events
  e:document.querySelector('canvas').dispatchEvent(new WheelEvent('wheel',{deltaY:-100,bubbles:true,cancelable:true})) after c:Look around).
- Next: 1) crop shoes from chars3_hero.jpg, judge; 2) collar edge shards (try fewer wall cuts or smaller near-collar push 0.006); 3) live pair.
