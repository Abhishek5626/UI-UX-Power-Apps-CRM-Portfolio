# Island portfolio: session hand-off (30 Dec 2026, ~08:40)

Live Wi-Fi link: http://192.168.0.178:5292/city-src/island/index.html (serves commit 79ef5eb, no-cache HTML).
Refresh after a good commit: bash C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/refresh_stable.sh <hash>
Checks after every refresh: /tmp/lp.sh (leg lift ~0.45) and /tmp/mp.sh (walk 3.7, ride ~14, fps ~130) = copies of island/tools/legsprobe.sh + moveprobe.sh pointed at :5292.

## Done today (all on studio-page, not pushed)
- Legs animate (comment had swallowed blend weights), his 0.4 capsule + slide round small props, scooter reaches top speed.
- Ride/Jump fire on finger-down (2nd finger while walking). Sound on by default; music + island beds + board-pop/pin/horn/wind-bell (d2e0896).
- Home building rebuilt (db63854, 64a7718): gap left = red blade sign letters unreadable; 6,992 tris.
- Daytime glow 0.25 + dusk (a4e80bd).
- Tiles t6b (79ef5eb): bevelled cream grid 1.05 m + off-colour slabs + few rectangles. Pairs: final/parity/raw_bld/t6b/pair_both.jpg.

## Reference studies
- LIVELY_TEARDOWN.md, TILES_REF.json, DETAIL_INVENTORY.md (+ stairs/balustrade/kerb numbers), probe/inventory/.

## Next, one element at a time (user rule), each ending in a his-vs-ours pair on phone + desktop
1. Two-tone stone: tops one shade lighter than sides (plinth top #F4ECE4, kerb tops #DCD4C4, walls/risers #D4C8B8, bottom course #B8AC9C; map through our light ~x1.15).
2. Stairs (treads/landings/risers/cheeks), balustrade (octagonal posts every 4 m, domed caps, 3 rails), kerb blocks (staggered courses, per-block shade, moss).
3. Hall 7 colours; small buildings wall/trim/frame/glass; lawns + tufts + flowers; trees two-tone; stone lanterns + light pools; 3D place banner; bench/bushes/dock; clouds/birds.
4. Open: phone joystick turn strip vs his; birds may face backwards; Figma HUD texts.

Crop boxes used for tile pairs: ours_m2 (150,640,570,1040), ours_d2 (720,560,1920,1280); his crops in raw_bld/t3b/crop_his_*.jpg.

## 30 Dec, afternoon (s1-s4)
- s1 two-tone stone: box2() helper (up faces S_TOP, sides S_SIDE/S_ALT/S_LOW); rim = 3 running-bond courses + moss + kerb caps; terrace = block steps 0.6 deep + cheek walls + octagonal posts every 4 m + 3 rails.
- Clear paths: CLEAR_R wrapper drops any standing prop within 0.9 m + footprint of a path centreline (log 'clear ...').
- s2/s3 props: taxi() Padmini kaali-peeli, new lamp() (2.2 m iron post + lantern), bin_, hydrant, fountain (studio), shamiana (brands path square), name_board per island, edge_tufts (110/island). put_first() + grid fallback; why() logs blockers. Piers + boats removed (sky islands).
- Helpers: sky + rock undersides + clouds (461d2f2, World.tsx), calm piano music calm_loop.mp3 (81d385a), MISSING_PROPS.md (aa08b67), VIDEO_NOTES_arLzM7iU6DM.md (video = 6 prompt tips; applied: bloom-ish lamp Halos in World.tsx, detail; skipped rain/reflections/god rays/motion blur).
- Camera base x1.25 (World.tsx line ~282) after s3 pair: his hero read 1.3x ours.
- Committed bb934dc + Wi-Fi refreshed. After that, uncommitted: placement fixes, edge tufts, lamp marks -> island.json 'lamps', Halos.
- Next: pair s4, probes, commit, refresh; then MISSING_PROPS rows: big island sign like his Seoul board, food stall, more trees, flowers, steam puffs from chai stall, hydrant/bin on NYC-like brands kerb; music loads after first tap (fine).

## 30 Dec, evening (b1, helper ran out of calls)
- island.py patched in ONE pass (not one-bake-per-item as briefed): name_board() rewritten (5.3 x ~2 m, tilted 20 deg, two lines name + NB_SUB subtitle, per-island palettes from MISSING_PROPS row 2, scans front row left-to-right for a clear spot); vada_cart() (brands, put_first, steam puffs, CLEAR_R 0.75, marks 'steam'); flowers() 30/island after fill (lawn edges + lamp rings, near_path >= 1.05); bench() restyled stone legs + wood, 1.25 m (CLEAR_R 0.65); new benches on studio + brands via put_first. Lawn marks now carry z (5th value).
- Pre-patch copy: C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/island_before.py
- Chain started: bake -> shrink -> bldpair b1 -> sheet final/parity/raw_bld/b1/sheet.jpg -> moveprobe -> legsprobe; log C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/b1.log
- NOT done: look at the sheet, fix what reads wrong (umbrella tilt sign, text fit, board spot), glb sizes check (<1 MB), probes read, commit.

## 30 Dec, late (c1 helper, hit its call limit after item 1)
- Item 1 DONE: brands board skipped because the front row had no 5.3 m clear span: scooter row (x -3.2..-0.5, y -8.6) + taxi pushed to (1.5, -8.0) by planter (3.6, -8.4) (put_first grid). Fix: scooters -> x -9.2 + i*0.75, y -8.2; planter (3.6, -8.4) dropped. Log: 'name board Places I love -0.5 -8.8'; all 4 boards placed. Sheet final/parity/raw_bld/c1/sheet.jpg (pair camera shows the studio, not brands: brands board not seen in the live page yet). glb: brands 0.62, studio 0.87, travel 0.84, work 0.74 MB.
- NOT done: item 2 lawns, item 3 feature trees, moveprobe, legsprobe.
- Item 2 plan: in lawn() swap the stripe boxes for prism('lawn', rrect(w/2-0.2, h/2-0.2, min(0.6, ...)), cx, cy, TOP+0.15, 0.1, dark '#7CA15C') (= his #6C8C50 x1.15) + an offset wobbly-ellipse prism (light '#AAC17C' = his #94A86C x1.15, top +0.012, offset <= 0.3 of half-size; second smaller blob when max side > 4 m); ledge as rounded prism. Use a local random.Random seeded by coords, never the global rnd (would move trees = colliders).
- Item 3 plan: feature_tree(x, y, s, tones) defined before the CLEAR_R loop + CLEAR_R 'feature_tree': 0.25; trunk '#8C7460', core ball mid, 4 dark side balls, 3 light top balls (sub=2, sq 0.9); tones ginkgo #E8B83C/#D4A844/#B88A2C, maple #DC6C34/#D05830/#A8442A; after BUILD try lawn corners (inset 0.8, lawn z) with near_path >= 1.15 and free(x, y, 0.5), 1-2 per island.
- bldpair note: ours prints 'no look around / no zoom in' (button names differ), so ours shots are the default view. sheet = his_d2 | ours_d2 | his_m2 | ours_m2 at 900 px high (PIL inline).

## 30 Dec, late (d helper: lawns + feature trees)
- Item 2 DONE d8d496a: lawn() = rounded ledge prism + dark rrect #7CA15C + 1-2 offset wobbly light blobs #AAC17C (local random.Random, collisions/spots/paths unchanged). Sheet final/parity/raw_bld/d1/sheet.jpg.
- Item 3 DONE 473052a: feature_tree()/feature_trees(iid) after BUILD, CLEAR_R 0.25; placed studio ginkgo+maple (west lawns), work maple, travel ginkgo, brands maple. Sheet final/parity/raw_bld/d2/sheet.jpg.
- Gap: pair camera shows the studio plaza; new lawns/trees sit off-frame, not yet judged side by side. Next: a shot aimed at the west lawns / other islands.
- glb: brands 0.65, studio 0.92, travel 0.85, work 0.76 MB. moveprobe walk 3.7, ride max 13.3 (W+ride 9.4), fps 144; legs foot lift 0.450.

## 30 Dec, 13:45 (e1 helper: steam, hit its call budget)
- Item 1 code DONE, baked + shrunk, NOT committed (not seen on screen yet): island.py vada_cart() drops the 3 baked steam balls, mark 'steam' moved to the kadhai -> island.json spots.steam = [37.3, -14.58]. World.tsx new Steam(): 10-puff instancedMesh (icosahedron detail 1 = 80 tris, non-indexed), per-puff aFade via onBeforeCompile, rise 1.2-1.8 m over 3.2 s, drift +0.25 m, renderOrder 4, mounted after <Halos />. Live page has the mesh (count 10).
- Probes after bake: walk 3.7, ride max 13.5, fps 144; foot lift 0.467. glb: brands 0.65, studio 0.92, travel 0.85, work 0.76 MB.
- Look blocked: setting __rt.G.glide to the steam spot does not move the camera at the welcome card (hero stays at spawn -39.6, 8.1; cart is ~77 m east). Shots final/parity/raw_bld/e1/steam/pair.jpg show spawn only. Next: click 'Look around' / dismiss the card first, then glide, or walk the hero there; then shoot, commit item 1 (island.py, src/World.tsx, assets/isl_*.glb, island.glb, island.json).
- Look script: C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/e1look.sh (fix: REP uses geometry.index -> use attributes.position.count/3).
- Items 2 (taxi_gloss: third export material by name in the bake loop at 'PALM/GLOWM', World.tsx roughness 0.35 metalness 0.1) and 3 (zoomed-out lawns/trees sheet e1/sheet.jpg + 5 gaps) NOT started.

## 30 Dec, f1 helper (steam seen, glossy taxis, zoomed-out gaps)
- Why __rt.G.glide "did nothing": with G.view 'hero' + G.follow, the glide finishes and the follow branch (World.tsx ~402) snaps back to the hero. Aim for shots: `G.view="world"; G.follow=false; G.glide={t:[x, groundZ+0.8, -y], dist:14, ms:1}` then wait 5 s. Our page has no welcome card / 'Look around' any more (buttons: About, Work, Contact, Zoom in/out, See all the islands, Back to me).
- Steam SEEN: final/parity/raw_bld/f1/steam_a.jpg + steam_b.jpg (0.7 s apart): 1164 px change in the cart crop (600,250,820,450), 0 px in a static corner -> puffs move.
- Taxi gloss: island.py TGLOSS mat 'taxi_gloss' (exports as 'taxi_gloss.001', bake loop slot 2 GLSM rough 0.35 so palette/dedup keep it apart); World.tsx IslandModel: name startsWith('taxi_gloss') -> roughness 0.35, metalness 0.1 (3 meshes found live). Shot f1/taxi.jpg (camera 6 m dist; the highlight is small at this zoom, judge closer if needed).
- glb: brands 0.65, studio 0.92, travel 0.85, work 0.76 MB. moveprobe walk 3.7, ride max 13.3, fps 144; legs lift 0.462.
- Sheet f1/sheet.jpg = his zoomed out | ours zoomed out. His 'Look around' click did not close his welcome card, so his zoom-outs barely moved; reshoot with 'Esc' or 'See my work' if a wider his view is needed.
- 5 biggest look gaps (zoomed out):
  1. Ground: his world sits on deep teal water filling the frame; ours floats in pale empty sky -> the world reads small. Add a dark ground/sea-of-clouds plane or a richer sky gradient under the chain.
  2. Massing: his is one tight landmass, ~70% of frame is world; ours is 4 islands strung corner to corner with long bridges, ~40% empty. Tighten island spacing / fit the zoom-out to the chain.
  3. Landmarks: his hero buildings (palace, towers) stand 2-3x taller than the rest; ours are all low and similar. Give each island one tall landmark.
  4. Colour: his greens, reds and water are saturated and dark against light; ours is beige paving with low contrast. Darken/warm paving tiles, more and darker greenery.
  5. Edges: his shores have water, docks and green banks; ours end in uniform stone kerbs + rock. Add greenery spill, steps, a few varied edge pieces per island.

## 30 Dec, g helper (landmarks, stone tone, dark joints) - handed back at the context limit, chain still running
- Scripts in C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/g/: apply.py (3 patches to island.py, applied one per stage), shoot.sh, chain.sh, sheet.py, msgs.txt; log chain.log there. Pre-patch copy island_pre.py.
- chain.sh (background): per stage k=1..3: apply patch k -> GATE=3 run.sh -> shrink.sh -> shoot.sh k (final/parity/raw_bld/g<k>/: ours_d0/ours_d2 bldpair view, lm_<island>.jpg towers, lm_studio_m.jpg phone, kerb.jpg studio south kerb) -> moveprobe + legsprobe (stages 1, 3) -> commit island/island.py + modified island/assets if every isl_*.glb <= 1.1 MB. Probes are logged, NOT gating the commit: read them.
- g1 code: clock_tower (Rajabai Gothic, 8.7 m), shikhara (Nagara, ~8.4 m, saffron flag), lamp_tower (Marine Drive light, 7.6 m) with faces4 helper; landmark(iid) after BUILD tries back corners (+-9.6, 7.4), (+-10, 6.4) with free(r 1.15); spot + collider 1.9x1.9x8; CLEAR_R 1.0/1.0/0.9; marks -> island.json spots.landmark_<iid>. Work island has none (by design). Check bake_log for 'landmark blocked'.
- g2: tone() in mat() scales TONED stone/tile/path names by (0.867, 0.873, 0.93) in sRGB. Exposure untouched.
- g3: JOINT_DK #6E604E for the rim core (seen through block gaps) + kshadow under kerb caps; rim joints 0.09 -> 0.12, kerb 0.05 -> 0.08.
- NOT done / NOT checked: chain result, sheets (run `python sheet.py` from the scratch g dir after CHAIN DONE: prints crop means of t3b/his_d2, c1/ours_d2, g1..g3/ours_d2 on box (720,560,1920,1280) and writes g1/g2/g3 sheet.jpg), visual check of towers/colour/joints, probe numbers, his welcome-card button name (sheets reuse old his shots f1/his_zoom.jpg, t3b/his_d2.jpg), whether the kerb crop of his shows the kerb.
- Chain DONE 14:17. Commits 0b08a6b (g1), f25bf93 (g2), 26e7534 (g3), not pushed. Only the studio clock tower placed; travel shikhara + brands lamp tower 'landmark blocked' at all 4 back-corner candidates (free() r 1.15 fails: buildings/props there). Fix next: more candidates (e.g. scan y 3..7.4, x +-8..10.4) or smaller r, then re-bake.
- Crop means (box 720,560,1920,1280): his t3b 174,158,138; ours before 191,171,133; after g2 168,150,123 (within 6-15 of his). The brief's 163,145,121 came from another crop.
- Probes after g3: walk 3.7 all 4 dirs, W+ride 9.4 (line cut off; ride >= 12 on 2 directions and fps NOT read), foot lift 0.449. glb: brands 0.65, studio 0.92, travel 0.85, work 0.76 MB.
- Sheets written, NOT looked at: final/parity/raw_bld/g1/sheet.jpg, g2/sheet.jpg, g3/sheet.jpg.

## 30 Dec, k1 helper (item 4: clouds + birds) - hit its call budget, proof NOT done
- Code: Hero.tsx Bird faces its real travel direction (yaw = atan2(dx, dz) from the frame's position delta, damped dt*8; model forward +Z like the dog). Old `rotation.y = -a` was wrong by a+pi-(-a) -> flew sideways/backwards (math check, not seen live). Rest pose rotation-y i*1.7 as a group prop.
- World.tsx Clouds: drift 0.5 m/s -> per-cloud 0.10-0.16 m/s (his number from LIVELY_TEARDOWN); icosahedron detail 1 -> 2 (softer silhouette, 136 inst x 320 tris).
- Probe scripts: scratchpad/k1/ (run.sh <tag> <his|ours>, job.mjs, sample.js: clouds count/scale/height/speed/material, movers speed/pathR/fwdZ/flapHz). His run: hook gave fps 0.66 and no instanced/movers (his page barely renders headless at DPR 2; try DPR 1 + longer wait). Ours run 'noscene' and moveprobe printed {} because the 5207 dev server stopped answering (curl hung) - not started by me, not touched.
- His clouds per probe/inventory/his.json are likely 64x64 textured soft quads (MeshBasicMaterial #fbf7f0 / #ffffff tr1, 9-37 instances), not icospheres - worth a soft sprite layer next.
- Strip final/parity/raw_bld/k1/strip.jpg: his row OK, ours row is shot while the server hung (likely blank) - reshoot. Flap rate not matched (his not measured). moveprobe/fps NOT verified.

## 30 Dec, h1 helper (pair sheet, 5 gaps, verge + cream rim) - NOT committed, page not mounting
- Shoot script: C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/h1/shoot.sh <outdir> <sheet> [ours] (his card closes with 'c:Skip'; phone HUD has no 'Zoom in', so m0 = m2). Before sheet final/parity/raw_bld/h1/sheet.jpg.
- 5 gaps (default + plaza close-up, desktop + phone):
  1. Backdrop: his world sits on teal water filling the frame; ours pale sky + big brown rock underside (World.tsx, outside island.py).
  2. Edge greenery: his edges carry continuous green grass verges/banks; ours stone right to the kerb.
  3. Rim tone: his plinth reads cream with fine courses; ours chunky blocks with many S_LOW swatches read brown-grey and heavy.
  4. Plaza props: his plaza has 4 stone lanterns + jar cluster + birds in the open paving; ours centre is empty paving.
  5. Underside: our dark rock cone dominates the phone view (his has none visible).
- Fixed in island.py (baked GATE=3 + shrink OK, glb brands 0.65, studio 0.93, travel 0.89, work 0.77 MB): rim course swatches (S_LOW 60%->30% bottom, 8% elsewhere) and new verge() (grass G1 strips 1.0 x 0.75 inside the kerb, skips paths < 1.3 m and kerb gaps; bake log 'verge 78' seen once only - check per island).
- BLOCKER: after the bake the live page at :5207 does not mount (no canvas, empty body, no __rt after 40 s) though main.tsx/World.tsx/ui.css return 200. Before-shots an hour earlier loaded. src/ui/ui.css has an uncommitted edit not from this helper. after.jpg (final/parity/raw_bld/h1/after.jpg) shows ours blank - not a valid after.
- NOT done: valid after-sheet, moveprobe, legsprobe, commit, Wi-Fi refresh. Next: open the page in a visible browser / read console for the mount error, then reshoot ours, probes, commit island/island.py + island/assets.

## 30 Dec, h2 helper (queue item 2: gaps 4 + 5) - committed
- Page mounts again (h1 blocker gone); after-sheet final/parity/raw_bld/h2/after.jpg (his h1 vs ours h2, d0/d2/m0/m2).
- Gap 4: build_studio() adds 4 stone lanterns in open paving + a 4-matka cluster via put_first (matkas added to CLEAR_R 0.95); none skipped. Spawn (local -6,-5) is >3 m away.
- Gap 5: World.tsx Undersides now ~6 m deep (was 14.5), pale stone rings fading to #bcd2e6 (~low sky) at the tip; no dark mass on phone.
- Probes: walk 3.7, fps 120, foot lift 0.451. glbs: brands 0.65, studio 0.95, travel 0.89, work 0.77 MB (combined island.glb 3.26 MB, as before).
- Next: queue item 3 (hall colours). Tip colour is static: night sky (#aeb3d6) shows a slight mismatch.

## 30 Dec, h3 helper (queue item 3: hall + small-building colours) - code + bake only, hit the 120k helper limit
- Pre-patch copy: C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/island_pre_h3.py. Bake log: scratchpad/h3_bake.txt (GATE=3 run.sh + shrink.sh, one combined bake for hall + shops).
- Hall (_studio_hall_kit): his part split x1.15: roof tiers #86868B / #8F8F93 (was #5E6268 / #73777D), roof deck + cap #7A7A7F, columns PILL #C14E37 / #9A3E2C, beam = soffit #296E6A + new soffit2 plate under tier 2, bracket bands (band() ring on the column line: teal #37A185 0.28 tall + gold #F8C153 0.1 below; gold band under tier 2; beam2 teal), plinth + steps box2 S_SIDE / S_TOP treads (foot S_LOW), 8 ghanta bells at the eave corners (teal #276C6A body, gold cord/top/lip). Ochre lattice walls kept. Size + colliders untouched.
- Small buildings: new shop_recol() maps Kenney commercial families (#60667D wall, #5A6078 wall dark, #737990/#C9C9DD trim #EFE0C4, #E8E8F0 sill #FFF4E8, #3D3F4B/#4E5160 frame #738A8F, #7DA6E1 glass #E4EAEE). my_work brick #A14E3C, how_i_work pink #F8DDCF, starbucks brick #B9604A, nike stone #E6DACB with frame #3E4246. Home: frame #E2DCD2 -> #738A8F, glass #86A6B8 -> #9EB6C4. Glass is colour only, no emissive.
- Risk: which Kenney family is wall vs trim was guessed from face counts, not seen. Roof was darkened on purpose in r9/r10 (phone read 126 vs ref 78); now lighter per his #7C7C80 - check on phone.
- NOT done: bake result check (Traceback? glb <= 1 MB), shoot.sh to final/parity/raw_bld/h3, hall close-up (refshot.mjs, 'c:Look around' + glide to the my_studio mark), after.jpg vs h1/his_*.jpg, moveprobe, legsprobe, commit, refresh_stable.sh.
- Next: read scratchpad/h3_bake.txt; if DONE, from city-src/ run shoot.sh final/parity/raw_bld/h3 sheet.jpg ours, then probes, then commit island/island.py + island/assets on studio-page (Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>), refresh_stable.sh <hash> in the background.
- First h3 bake FAILED (soffit2 used t2 before it was defined; glbs are still the h2 ones). Fixed (n * t * 1.15). Re-bake NOT run: next helper runs `GATE=3 bash run.sh && bash shrink.sh` first.

## 30 Dec, m1 helper (queue item 6: phone joystick + scooter feel) - hit the 120k helper limit, NOT committed
- Probe: C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/m1/m1.mjs + run.sh <his|ours...> (CDP 9482, muted, killed by PID). Numbers written to MOTION_TEARDOWN.md "phone joystick 30 Dec". Valid run kept in final/parity/raw_bld/m1/run1/*.json (his first run was good; a 2nd his run was broken: hero barely moved).
- Tuned: src/ui/UI.jsx Joystick move(): dead zone m < 0.125 -> 0, else speed min(1, 0.28 + 2 m^2) (his measured curve); knob visual unchanged. Hero.tsx NOT changed (flip within 13%, scooter uses the same BODY-scaled constants as his).
- Running in background at hand-back: run.sh his ours (-> final/parity/raw_bld/m1/run3.log, his/ours.json, *_flip_NN.jpg) then moveprobe (move.log) then legsprobe (legs.log); ends with "done" in the task output.
- NOT done: check run3.log (ours walk curve should now be 0 at 0.05/0.1, ~0.34 at 0.15+ of R... i.e. matches his), clean scooter stop distance (needs open ground on both), strip final/parity/raw_bld/m1/strip.jpg (6 flip frames his row + ours row from *_flip_00..18.jpg, centre crop), look at it once, read move.log (walk 3.7, ride >= 12 on 2 dirs) + legs.log (lift ~0.45), commit island/src/ui/UI.jsx + MOTION_TEARDOWN.md + HANDOFF_session.md on studio-page (Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>), then refresh_stable.sh <hash> in the background.

## 30 Dec, i5 helper (queue item 5: bridges + street lights) - committed
- Bridges (island.py bridge loop): two-tone deck (S_LOW/S_SIDE + S_TOP), shorter pave slabs show dark joints, camber (side slabs 1.5 cm below the crown), parapet blocks S_SIDE/S_ALT with dark b_joint #A89880 plates, S_TOP coping on the parapet, end posts = plinth + shaft + cap slab + ball, piers raised to the deck, 11-voussoir segmental arch on both faces (S_TOP keystone) + dark barrel soffit + spandrel blocks, keel 3.0 -> 2.7 wide. Path, width 2.4 and INFO colliders unchanged.
- Lamps: GLOW #FFD9A0 e6 -> #FFE0AE e8.5 (all lamp heads + lantern windows). New lamp2() heritage cast-iron double lamp (gold collars, crossarm, 2 hung lanterns, CLEAR_R 0.3) on brands (3 spots). stone_lantern now adds its fire box to marks 'lamps' (halos). island.json lamps = 18. Studio keeps stone lanterns; work/travel keep the iron lamp.
- Bake GATE=3 + shrink OK: brands 0.63, studio 0.98, travel 0.89, work 0.79 MB (studio is at its limit: no more studio tris). This bake also includes the h3 hall/shop colours.
- Shots: final/parity/raw_bld/h4/sheet.jpg (ours d0/d2/m0/m2, NOT looked at), h4/bridge_close.jpg (middle bridge, looked at: arch ring, coping, posts, joints read). refshot 'c:Look around' printed 'no look around' (button name differs), but the glide still worked.
- Probes: walk 3.7 all 4 dirs, ride 9.4-14.0, KeyS 1 drop + HITS at world -36.8,1.9 (1.4x0.7 box, not a bridge collider; not checked). Foot lift 0.451. Crossing a bridge NOT walked explicitly.
- Background chain finished after hand-back. run3: his walk [[0.05,0],[0.1,0.64],[0.15,0.824],[0.2,1.051],[0.3,1.613],[0.45,1.9],[0.6,1.899],[0.8,1.899],[1,1.898],[1.2,1.895]] flip {"tFace_ms":267,"overshoot_rad":0,"peak_rate":15,"total_rad":3.14}
ours walk [[0.05,0],[0.1,0],[0.15,1.207],[0.2,1.337],[0.3,1.709],[0.45,2.544],[0.6,3.662],[0.8,3.714],[1,3.674],[1.2,3.714]] flip {"tFace_ms":233,"overshoot_rad":0,"peak_rate":15,"total_rad":3.14}
- moveprobe tail: no look around
"KeyW max 3.7 drops 0 moved 8.0 | KeyD max 3.7 drops 0 moved 6.9 | KeyS max 3.7 drops 1 moved 7.4 | KeyA max 3.7 drops 0 moved 7.9 | KeyW+ride max 9.4 drops 3 moved 7.3 | KeyD+ride max 12.5 drops 2 moved 6.6 | KeyA+ride max 14.0 drops 4 moved 16.3 HITS S sp3.7->2.0 pos-35.5,3.0 1.4x0.7@-36.8,1.9 gap
- legsprobe tail: no look around
"bones 2 foot_l,foot_r | foot lift idle 0.004 walk 0.457"
- CHECKED after hand-back: compared at the same finger px (his offsets are of R 113, ours of R 64), ours now matches his within ~10% (11 px 0.33 vs 0.34, 23 px ~0.53 vs 0.55, 34 px ~0.85 vs 0.85, full at ~38 px). moveprobe PASS (walk 3.7 x4, ride 12.5 D + 14.0 A), legsprobe PASS (lift 0.457). Still NOT done: strip, scooter stop distance, commit, refresh.

## 30 Dec, h5 helper (bridge walk test + his-vs-ours pass h5) - committed
- Bridge walk (scratchpad/h5/bridge.js via run.sh, CDP 9484, joystick steered along each bridge, both ways, walk + ride): all 12 crossings reach the far island, no fall (deck z 1.08-1.15, ends 1.0/1.25). Speed kept on b4 + b-10 (walk 3.7 all along, ride 14 max, min on deck 8.9-13). Middle bridge (y -3) eastbound snagged at its east mouth (walk 3.7 -> 1.5, ride 14 -> 1.7): travel matkas(-9.6, 1.6) collider sat on the north half of the exit. Moved to (-10.0, 3.4); re-test walk 3.7 / ride 8.8+ with 0 drops.
- (-36.8, 1.9) = studio chai_stall (local 8.2,-8.6), 1.4 m from the south kerb, east of the plaza square (not in it). Left in place; the KeyS probe still bumps it after 7.5 m (it is the stall front, not a snag).
- Before sheet final/parity/raw_bld/h5/sheet.jpg. 5 gaps: 1 backdrop teal water vs our pale sky (World.tsx); 2 no tall landmark (his tower on the lawn); 3 his birds on the open paving; 4 his broad rounded lawn patch + stepping stones vs our thin verges; 5 his wooden jetty at the water edge (n/a for sky islands?) / paving inlay rows.
- Fixed in island.py (gaps 2 + 3): deepstambh() lamp pillar ~7 m via put_first (-10,-2.4 first; lamp halo mark + collider 1.5 m), pigeons() 3 static grey birds in the plaza. Bake GATE=3 + shrink OK: studio 1029828 B (0.98 MiB, at the cap), travel 0.89, work 0.79, brands 0.63 MiB. Bake log says 'fountain skipped' (not checked whether new).
- After sheet final/parity/raw_bld/h5/after.jpg (his h5 vs ours h5a): pillar reads top-left on desktop d0, not in the phone frames.
- Probes: walk 3.7 all 4, ride D 12.5 / A 14.0 / W 9.5, fps 144; legs foot lift 0.470.

## 30 Dec, h6 helper (fountain restore + broad lawns) - committed
- Fountain cause: the h2 plaza lanterns (-2.9,-6.5) and matkas (-1.6,-6.9) took (-1.5,-7.8) (1.9 / 0.9 m); (7.0,-8.0) is the chai stall. Fix: fountain() now runs right after chai_stall, before lanterns/matkas, at (-1.5,-7.8) (2.6 m off the path, >6 m from the spawn). Lanterns move by put_first grid (-3.0,-6.5)/(2.0,-6.5).
- Matkas moved to (-8.4,-5.6) west of the plaza square: front-row spots blocked the studio name board (now at 3.0,-8.8); (6.8,-1.6) blocked the KeyS walk from the spawn.
- Lawns (gap 4): work east lawn 8.9..11.4 x 0.9..8.8 (was 9.2..11.3 x 2.4..8.2), work SW 2 m deep; travel new broad west lawn -11.3..-7.2 x -7.4..-3.9 (rnd state saved/restored so later scatter does not shift). Studio lawns untouched.
- Bake GATE=3 + shrink: no skipped lines, all 4 name boards placed. studio 1036424 B (0.988 MiB, cap 1 MiB), travel 0.91 MiB, work 0.79 MiB.
- Sheet final/parity/raw_bld/h6/sheet.jpg; after-sheet h6/after.jpg (top his h5, bottom ours h6) built but NOT looked at (helper context limit).
- Probes: walk 3.7 all 4 dirs (KeyS bumps the chai stall after 7.5 m, as before), ride 9.8/12.5/13.3; fps not printed by moveprobe tail (not checked); legs foot lift 0.458.
- Next: look at h6/after.jpg once; check fps >= 120.

## 30 Dec, f26 helper (SCAN fix 2 plaza clutter + fix 6 trees) - committed
- Fix 2 (island.py): removed all 10 bridge-mouth bollards, studio 2 extra row lanterns (3.4/7.4,-3.8) + planter (-0.3,-1.6); work bin, hydrant, crates, planter; travel bin, hydrant, 2nd parked scooter; brands 2 planters, crates, bin, hydrant, 2nd signboard (4.6,-5.0), parked scooter row 4 -> 2. Kept fountain, 4 lanterns, matkas, taxis, vada cart, shamiana, name boards, landmarks, benches, pigeons.
- Fix 6: tree() = dark core + 3 dark side puffs (FT green dk #577C53) + 1-2 light top puffs (#81A16A), trunk #885844, leaf arg ignored; same ball count/sub (no tri change), same global rnd draws (placement unchanged). Feature trees untouched. Not done: smooth normals / higher poly.
- Bake GATE=3 + shrink: no skipped lines, 4 name boards placed. studio 1031396 B, travel 950864, work 825960, brands 642828.
- Sheet final/parity/raw_bld/h7/sheet.jpg, after.jpg (top his, bottom ours), looked at once: plaza calmer, trees read round two-tone.
- Probes: walk 3.7 x4, ride 10.1/12.5/13.5, fps 145; legs lift 0.456.

## 30 Dec, q45 helper (SCAN fix 4 rim/kerb + fix 5 paving) - committed
- Fix 4 (shell()): rim = 5 body courses 0.33 m (was 3 x 0.55) of 1.05 m blocks (was 1.45), each a front slab + 3.5 cm chamfer ring (10 tris, was 44-tri box) on a dark recessed backing wall (rim_back, JOINT_DK, 4 cm behind) + one S_ALT ledge/underside ring (rim_ledge). Same outer face (line +0.45), zb -0.7..zc TOP-0.06. Kerb cap 0.26 -> 0.21 tall, same top TOP+0.21, 1.25 m blocks; kshadow 0.06 tall closes the gap under it. Colliders/walk untouched.
- Fix 5: tiles #FBF1DD/#FFF8E8/#D6CBB8 (were #F3E6C7/#FFF3D6/#CDBFA4), JOINT #E2D6C2 (was #D6C4A6), plaza tile bevel 0.03 -> 0.02.
- Bake GATE=3 + shrink: studio 964640 B (was 1031396, rim got cheaper), travel 887056, work 764292, brands 582512.
- Crop means (box 720,560,1920,1280 scaled to 1440 shots): ours h8/ours_d2 171,157,136 vs his t3b 174,158,138 (h7 ours 168,151,124).
- Sheet final/parity/raw_bld/h8/sheet.jpg; after.jpg (top his h7, bottom ours h8) looked at once: rim reads as fine courses like his; paving paler, but our slab grid still reads denser than his bigger slabs.
- Probes: walk 3.7 x4, ride 9.9/12.5/13.3, KeyS bumps the chai stall as before; fps not printed (not checked); legs lift 0.462.

## 30 Dec night: close-out (user: wrap by 12)
- Live on Wi-Fi (5292, gzip server): b7cfd63 + whatever the final check commits. Private; nothing pushed or deployed.
- Done today: two-tone stone, clear paths, sky islands (pale fading undersides, night-aware), calm piano + wind, taxis/fountain/shamiana/vada cart+steam/lanterns/matkas/pigeons, 4 big name signs, 3 landmarks + lamp pillar, bridges detail, 3 lamp styles + halos, grass verges, broad two-tone lawns, round two-green trees, hall in his colours + bells, shop trim/glass, thin rim courses, paler paving, his sun angle + deeper shadows, joystick curve like his, HUD final picks (phone/desktop) + mixer, clay scrollbar, button press, sheet drag-close, faster phone load (preloads).
- Deferred (next pass): grass tufts/flowers density, stone rails on hall terraces, desktop shadow contrast a bit high (4.1 vs his 2.9), slab grid busier than his, phone first view still slow on throttled 4G (~24 s busy PC), faceted tree normals, exact building pixel match.
- Final check results: final/FINAL_30dec/CHECK.md + board.jpg.
- Final check 30 Dec night (final/FINAL_30dec/CHECK.md): 19/21 pass. Load desktop 2.2 s / 3.14 MB, phone (4x CPU, Fast 4G) 5.5 s. Walk 3.7 all ways, joystick 3.71, ride 12.4-13.5, 141 fps, 27/27 sounds, night OK, HUD presses 2-4 px, drag-close OK.
- Joystick ride PROVEN 30 Dec 23:xx: clear straight (-38.8,13.8) heading S, keys 14.04/14.08/14.05, joystick 14.08/13.41/13.99 m/s (old 5.1 = blocked start spot). Desktop: passport slides from left, menu + place panel (panel-4 card) slide from right (f8a34b1).

## 31 Dec ~00:00 close
- Bridge floors extended 1.2 m into each island + 0.6 m wider (store.ts, ecdc58a): scooter crossed work<->travel bridge 6/6 runs (3 west, 3 east). Full westbound tour script not re-run.
- Live on Wi-Fi: ecdc58a. Lively pass 3d4307d (15 people, 4 taxis 1.3x, Say Hello squared), rider seated with hand IK (bc3fe44), phone sheets hug content, desktop side panels, real orders.
- Open: 1 Starbucks person + 1 brands bench short; Say Hello/brands-taxi close-up shots not retaken; full tour_back re-run.

## 31 Dec ~11:30 state (City)
- Committed+pushed: 68dcbae (studio-page). Uncommitted since (user: no commit/push until asked): tiles rows (d31t), path strip + detailed taxi nodes (d31p/d31b), glow-by-albedo, name boards Alfa Slab caps, night default (EVE 0.9, warm light, teal sky), bloom (UnrealBloom, ?bloom=0 off), dog walks to hero, taxi loop driver (World.tsx at()/cabs, island.json taxis[].lane/loop), rider bone reset (Hero.tsx rest), phone Prox pill hidden, HUD z 30, Minh Hien's House content (site-content.json places/sections 'minh-hien', NAMES, KEY, banner, pin).
- Running: helper on brands roads + taxi loop + walkway recolour (STATE_road.md in scratchpad/d31).
- Next: Minh Hien's House (small Vietnamese tube house on brands, place mark 'minh_hien' in PLACES), detailed glowing McD arches + Starbucks round sign (LED glow material name with 'glow').
- Phone link: tunnel to dev 5207 (scratchpad/tun5207.log).
- Lesson: never append a '// comment' in a replace when the original line continues (it broke glow, sky, dog pill).
- WHEN BLENDER WORK IS DONE: delete C:/Users/Kuki/Downloads/2027 Plan/control-desk/locks/ram_hold.lock (RAM hold for other sessions, user 31 Dec)
## 31 Dec 15:20 Blender done
- Baked + gated: brands road ring + 2 loop taxis, real McD/Starbucks logos (glow by vertex colour), shop facades, Minh Hien's 2-storey house (+scooter, small dog in page), people at hero page height (1.75*1.7), detailed parked + ride scooters (chars.py ONLY=scooter via scratchpad/sc_run.sh), sidewalk unblock, corner floors, brands west bridge floor patch (# d31w2) - tour_back 3/3 + eastbound 3/3 finish.
- ram_hold.lock deleted (Blender done). Nothing committed since 68dcbae (user: commit/push only when asked).
- Open: scooter slows to ~1.4 m/s at brands west turn (needs pre-turn braking in Hero.tsx); rare stop at work/travel bridge mouth (-4.4,-4.5); lighthouse + brands name board dropped (no room); 40-route drive script broken (drive9502b.sh long waits).
