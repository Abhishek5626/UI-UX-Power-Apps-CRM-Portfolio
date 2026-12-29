# Parity tracker: our islands vs danielyesung.com (every item, every frame)
Update a row whenever you change it. Status: todo / wip / match / ours-better (say why). Proof = the paired frame in final/parity/<id>_{ref,ours}.jpg (phone 390x844 AND desktop 1440x900), made with island/refshot.mjs (same steps on both sites) and island/pair.py.

## Frames (same moment on both sites, compared side by side)
| id | moment | ref | ours | status |
|---|---|---|---|---|
| F01 | loading: clay chain of islands + name chips + one-line tagline | ref_desk/00_loading, refnew_phone/00_loading | F_{phone,desk}_00_loading | match (29 Dec, ortho rig: whole chain small + centred, zoom = fit x0.6 desk / x0.8 phone, 10% above centre). Gap: our clay = boxes, theirs = real models in clay |
| F02 | welcome card (bottom sheet on phone, floating card on desktop), 2 buttons | 01_welcome, ref_desk/01_welcome | F_{phone,desk}_01_welcome | match (hero 2.5 m in front of My Studio like their palace; desk camera buttons + help shown under the card like theirs). Gap: their islands are 9-14 m, ours 24x20 m, so our view holds less of an island |
| F03 | look around: hero close, controls visible (joystick + action buttons on phone) | 02_lookaround, ref_desk/02_lookaround | F_{phone,desk}_02_lookaround | match (hero 1.7x, landmark + neighbours in view) |
| F04 | menu sheet: passport row, sound, whole world, how to explore list | 03_whole_world | F_phone_03_menu | match |
| F05 | passport sheet: work slots + places slots | 05_passport, ref_desk/05_passport | F_{phone,desk}_05_passport | match (our slot art: coral seal, not dashed stamps) |
| F06 | work dropdown from top nav | 06_work | F_{phone,desk}_06_work | match |
| F07 | drag result | 07_dragged | F_phone_07_dragged | match by code: their drag never turns the camera, it PANS 1:1 under the finger (read from their bundle); ours now the same (200 px drag at zoom 18.1 = 11.0 m), fling cap 40 m/s, e^-5t, eases back 1.2 s after the hero moves |
| F08 | whole world overview (diagonal chain) | ref_f/d_08_world | F_desk_08_world, ours_phone/08_world | wip: framing + angle match on desk; water lighter/hazier + clouds in theirs; phone ref not captured (menu click failed headless); no far-water stripes in either of our frames |
| F09 | pin tapped: hero travels, panel opens, island stays visible | | ours_*/09_panel | wip: panel opens, hero walks the A* path to the door, title + line per service/plan |
| F10 | proximity pill near an animal/bench ("Pet the dog") | | ours_*/10_prox | wip: scene sets prox + heroXY (tested: Pet the dog -> act -> dog happy) |
| F11 | dusk/lights | | ours_*/11_dusk | wip: GlowMaterial windows/lamps on, no ref frame |
| F12 | crossing a bridge | | ours_*/12_bridge | wip: all 3 bridges walked + ridden end to end (test), wood footsteps on decks |


## Camera scale (29 Dec, hero view = welcome = look around, same zoom)
| measure | ref phone 390x844 | ours phone | ref desk 1440x900 | ours desk |
|---|---|---|---|---|
| hero height (css px, head to feet) | 47 | 47 (zoom 18.1, unchanged) | 77 | 80 (zoom 35.4 -> 30.2; was 94) |
| palace roof width / screen width | >=0.57 (cut at left edge) | 0.59 | 0.32 | 0.31 (was 0.36) |
| hero position (x, y of screen) | 0.49, 0.50 | 0.50, 0.47 | 0.50, 0.51 | 0.50, 0.46 |
| palace side | upper-left | upper-left (was upper-right) | upper-left | upper-left (was upper-right) |
Fix: desk base zoom / (HS x 1.35) instead of 1.15 (World.tsx zoomRange); spawn 9 m east of My Studio's door (main.tsx), so the hall sits upper-left like his palace. Phone zoom already matched his hero size: the 'farther out' look came from the framing (hero in front of the hall's centre, water above-left), not the zoom.
Gaps: our island still ends in water at the top-left on phone where his land runs off every edge (our island shape, not the camera). Desk ours 80 px measured as 94 x 0.852, not re-cropped after the change.

### Phone camera vs the user's iPhone video (29 Dec, r2)
Video final/ref_video/ref_phone_walk.mp4 is 1180x2556 = iPhone 393 css wide x3, Safari viewport ~393x667 css (bars shown). Frames t=0.5/3.5/13.5 s (walking on Austin).
| measure | his video (3 frames) | ref still 390x844 | ours 390x844 | ours 393x667 |
|---|---|---|---|---|
| hero height (device px / css px) | 120, 135, 128 -> mean 128 / 42.7 | 142 / 47 | 141 / 47 | 126 / 42 |
| main building width / screen width | Zello 0.38, 0.39, >=0.32 (cut at right) | palace ~0.60 (cut at left) | hall ~0.77 (cut at left) | hall ~0.53 (cut at left) |
Finding: his hero is NOT bigger on the real phone; it is ~9% smaller than in the 390x844 still. Both fit a zoom that follows sqrt(viewport area) (sqrt(393*667)/sqrt(390*844) = 0.89 -> 47 x 0.89 = 42). Fix: World.tsx zoomRange phone base = sqrt(w*h)/16.18 (same value at 390x844, so the still stays 47 px; 42 px at 393x667 = video). Proof final/parity/F_phone_01_welcome_r2.jpg, F_phone_walk_video_393x667.jpg.
Gap: his buildings are a smaller share of the screen than ours at the same hero size (Zello 0.38 W vs our hall 0.53 W at 393x667); that is our hall's size in metres, not the camera. Not changed.

## Look
| item | ref | ours | status |
|---|---|---|---|
| chain of 4 square stone-plinth islands on a diagonal, bridges | yes | 4 islands 24x20 m, 3 arched stone bridges, chain upper-left -> lower-right with island.json camera.dir (final/parity/look_chain_d.jpg, look_chain_m.jpg; asset viewer final/preview_island/view.html, page port pending) | match |
| flat matte colours, palette texture + vertex AO, no image textures | yes | COLOR_0 = flat colour x baked AO, PaletteMaterial + GlowMaterial, 0 textures (look_hero_d.jpg) | match |
| chunky bevelled forms, recessed windows | yes | r5 (kit): My Studio = Kenney Fantasy Town walls/roofs, light thin ridge #8A8E94, slim dark-red posts, ochre walls; chunky stone lanterns; My Work/How I Work/Starbucks/Nike = Kenney City buildings. Still blockier and plainer than the ref's palace; r6: front lattice albedo x1.3 + softer AO, upper band reads yellow, main front still browner than the ref in shade; lanterns 1.3x (final/parity/sheet_kit_d_r6.jpg); r7: hue-keeping front lift 1.5 -> front reads golden yellow, lanterns k 0.85 (~0.7 hero, ref ~0.68), brand side walls lifted 1.4x, paving 1.4 m straight grid + thin lighter joints (final/parity/sheet_kit_m_r7.jpg). Hall + lanterns + paving close; Starbucks/Nike NOT seen in r7 (isl3 framing moved) r8: soft-AO tag now survives the albedo write (it was reset, so r6/r7 lifts got hard AO); soft AO 0.85+0.15ao. Live hall-front yellow median (131,92,8) vs ref palace (145,97,0), r7 (114,80,6) same crop: ~10% darker still. Brands side walls (brands_r8 starbucks/nike) read lit, not black. r9: roof darker (phone upper tier 126 -> 101 vs ref ~78, closer not matched); joints #C9B797 not measurable at look zoom (0.68 r8 and r9, ref 0.61, tools/measure.py); hall k 1.6 no-op (R capped), hall ochre (127,89,4) vs ref palace (104,71,1) same crop; trees still unlike his puffy crowns (r9b ball-cluster fix not baked) (final/parity/sheet_kit_d_r9.jpg, look_kit_m_r9_look.jpg). | wip |
| one oversized hero landmark per island | yes | r5: hall 12.2 x 9.2 m, 8.4 m tall, big round yellow tree beside it; r6 green tree moved west of the hall, now visible; globe, McDonald's, My Work each dominate their island in look_kit_{d,m}_r5_isl0..3.jpg. Ref palace sits upper-left with the whole island in view; our welcome camera is closer ; r10: hall + My Work 0.78x (were ~25% too big vs hero), look_kit_m_r10.jpg ; r11b (look_kit_m_r11b.jpg): hall 0.86x (10.5 x 7.9 x 7.7 m) spans 0.60 of the phone width = his ~0.60 (r10 0.78x ~0.50, r11 0.94x 0.655); his palace still taller/two-tier | match (width); height wip r12 (look_kit_m_r12.jpg): hall 10.5 x 7.9 x 8.8 m (was 7.7), two tiers + ochre band + upturned eave tips read; phone height ~ his; his upper hip roof is still bigger vs the band -> wip. | r14: upper hip one ring wider (n x m at 1.15 t = 10.4 m vs skirt 12 m); phone pair look_kit_m_r14.jpg NOT yet viewed -> wip.
| dense props, no empty paving | yes | r5: kennel removed (mat + bowl only), clay jars #7A4A32 bigger (0.46 m). Studio plaza open like the ref; r6: trees on work + travel cut about half (look_kit_d_r6_isl1.jpg, _isl2.jpg), calmer, closer to the ref; colliders not walked yet ; r11: studio plaza ~65% props: 4 lanterns in one row at y -3.8 like his, tulsi + 2 benches + 3 jar groups dropped; big yellow tree 0.7x tucked behind the brick house; pink kit tree still reads louder than his plaza; colliders not walked | wip r12: pink plaza tree dropped; 3 lawn strips with tufts on the terrace (west + both sides of the steps), visible as a grass line on the terrace front; his lush lawn left of the palace still missing (our west edge is off frame) -> wip. | r14: hall + steps 1 m east, west terrace lawn 0.8 -> 1.5 m with an interior row of tall tufts, front-left bed widened to x -6.2; colliders walked (all 8 plaza lantern/planter colliders block, gaps 0.52-0.81 m; steps reach terrace z 2.20); pair not viewed -> wip.
| colour: warm cream stone, mid-green grass, strong roofs | yes | r3 asset colours warmer/more saturated, 1.2 m tiles with joints, slate roof #5C636B. Measured in the live desktop frame: stone #b69d7a v0.71 vs ref #c9af91 v0.79 (ours darker/muddier), grass #456a0d s0.87 vs ref #576829 s0.62 (ours too saturated) r8: joints exempt from hard AO: live plaza joint/slab 0.78 (r7 0.47) vs ref ~0.72, a touch light. ; r10 roof #5E6268/#73777D, darker in look_kit_m_r10.jpg, not measured; trees: smooth ball clusters (r9b) + flat-pad pines (r10, not in phone frame yet) | wip r12 re-shot after ab1ba85: joint/slab 0.73 vs his 0.61 (2-step zoom, our joints too faint); paving median (220,199,169) vs his (210,180,145) = ours lighter + less warm; hall ochre (94,67,11) vs (104,71,1) -> wip. | r14: joint #A3947B -> joint/slab 0.62 vs his 0.61 (zoom2 measure); hall ochre (99,55,15) vs (104,71,1) -> joints match by number, colour row wip.
| hero big on screen (~1/3 storey) | yes | hero.glb 1.75 m adult, slim, smooth flat colours (island/assets/chars) | wip (not in page yet) |
| water: light shallow rim, deeper teal, fades into sky gradient | yes | r2 (29 Dec): deep #6b97a1 -> #518093, shallow #a5cbc3 -> #86b1b3, + ripple streaks (+7% at crests, fade by 45 m) + lighter shallow band 0.4-2.2 m at the stone. Median of water pixels (B>R, G>R), phone 390x844 welcome, same crops: open water (0,300,150,500) ref (90,124,121), ours before (118,146,133), after (88,125,122); near shore (0,1450,120,1650) ref (113,144,133), before (140,165,145), after (108,141,133); all within 5%. Ripple lum p10/p90 near shore ref 127/147, ours 123/139. Proof final/parity/water_phone.jpg. Gap: our far open water varies more (p10/p90 102/129 vs ref 114/120: our shallow-to-deep gradient), world view not re-measured | match (phone welcome) |
| sky gradient #f4e6d6 -> #cddcda | yes | same values + own dusk pair | wip |
| animals with speech bubbles | yes | dog/cat/pigeon/myna/crow glbs with idle/sit/happy clips; bubbles not wired | wip |

## Brightness (29 Dec late, "his feels brighter, mine dark")
Lights only (World.tsx): exposure 1.0 -> 1.2 (NeutralToneMapping), sun #ffe1bd 2.5 -> #fff0dc 2.7, fill 0.6 -> 0.65 (sun:fill 4.2, same), hemi sky #f8f1e6 -> #fbf6ee 1.45; dusk end unchanged. Lit water got brighter + bluer with the whiter light, so water deep/shallow went #518093/#86b1b3 -> #496d77/#7f9b94 to keep its match. Luminance (Rec.709 of sRGB), same crops, ref / before / after:
| frame (crop) | mean | median | p95 | mean RGB |
|---|---|---|---|---|
| phone welcome 390x844 (top 58%, above card) | 131 / 116 / 125 | 122 / 104 / 110 | 247 / 255 / 255 | (133,133,113) / (117,117,98) / (125,126,110) |
| phone, land only (water px removed, 10-58%) | 119 / 106 / 121 | 110 / 107 / 119 | p90 190 / 165 / 189 | (134,118,88) / (128,103,69) / (138,119,92) |
| desk look-around 1440x900 (x<65%, card excluded) | 128 / 114 / 123 | 124 / 118 / 124 | 242 / 171 / 198 | (126,131,112) / (110,118,98) / (117,126,107) |
| desk, land only | 130 / 110 / 126 | 120 / 111 / 127 | p90 218 / 171 / 198 | (140,129,102) / (130,107,72) / (142,124,93) |
| whole world 1440x900 (ref = F_desk_08_world left half) | 150 / 104 / 107 | 144 / 95 / 95 | 208 / 148 / 169 | (143,153,142) / (82,110,106) / (87,113,108) |
| phone water medians: open / near shore | ref (90,124,121) / (118,145,133); after (92,124,119) / (117,143,130) | | | |
Land now matches (mean -2 to +2%, p90 within 1% on phone; our land was orange (B 69 vs 88) and is now neutral like his). Proof final/parity/bright_{phone,desk,world}.jpg. Gaps: (1) desk highlights p95 198 vs 242 (his sunlit walls/roofs are paler; pushing more light blows our water); (2) whole-frame medians stay 5-10% low on phone and -34% in world view because his far water fades into a pale cream haze + sky band (and clouds) that we do not draw; that is haze/fog work, not light level; (3) welcome desk ref still shows the card, ours had dismissed it, so desk crop excludes x>65%.

### Haze + clouds (29 Dec late)
Water only (World.tsx Water + Clouds): open water lightens toward #9cb6ae from 8-26 m off the islands (his world-view water is lighter than our old deep teal), then fades into a cream haze (214,205,189 sRGB; dusk 196,186,204) from 20-66 m off the islands, old sky blend pushed to 110-220 m; far normals flattened. 12 low-poly clouds (4 puffs each, one instanced draw, drift 0.5 m/s, shrink away within 4-12 m of a plinth). Rec.709 luminance, ref / before / after (same frames, full frame unless noted):
| frame | mean | median |
|---|---|---|
| whole world 1440x900 (ref = F_desk_08_world left) | 153.7 / 109.1 / 152.0 | 147.9 / 94.6 / 155.0 |
| phone welcome 390x844 full | 157.7 / 159.4 / 163.8 | 137.2 / 139.9 / 144.2 |
| phone top 58% | 131.5 / 126.2 / 131.1 | 122.0 / 112.1 / 121.8 |
| phone land only (10-58%) | 119.4 / 123.9 / 120.7 | 110.3 / 124.7 / 118.0 |
| desk look-around full | 130.8 / 121.6 / 126.6 | 124.8 / 118.0 / 123.9 |
| phone water px median RGB | ref (95,129,125) / before (68,105,107) / after (94,125,120) | |
World mean -1%, median +5%. Draws +1 (phone 22), headless fps 138-144 at 390x844 DPR 2. Proof final/parity/haze_{world,phone}.jpg. Gaps: haze edge is slightly mottled at 25-40 m (his is one smooth band); haze follows distance from islands (as his does), not from the camera target, and land is not hazed (his land is not either).

## Tech (from TECH_TEARDOWN.md)
| item | ref | ours | status |
|---|---|---|---|
| React + R3F 9.8.2, three r186, drei, zustand, rapier | yes | R3F page live (island/src, 29 Dec), Rapier char controller + box colliders | wip (no ref pair yet) |
| shadows percentage (PCF), NeutralToneMapping, antialias | yes | stage 1 yes | wip |
| adaptive DPR (PerformanceMonitor, -0.25 steps) | yes | drei PerformanceMonitor flipflops 2, -0.25 to 1 | wip |
| hemi 1.45 + sun 2.5 tight ortho shadow box following hero + cool fill | yes | R3F: box on hero's island; shadow map re-rendered every frame while moving, every 3rd idle | wip |
| meshopt + quantization glbs, one PaletteMaterial each | yes | stage 1 yes | wip |
| island-by-island loading, clay first, requestIdleCallback preload | yes | coded (Suspense per island, clay plinth+boxes fallback, idle preload); chain glbs not landed | wip |
| total first load ~4.3 MB | yes | prod build: 1.63 MB gzip / 4.20 MB raw to the welcome frame (JS 391 KB gz, rapier wasm separate file 585 KB gz, studio glb 489 KB gz, chars); whole chain +1.27 MB gz after | ours-better (smaller) |

## Interactions (INTERACTIONS.md list; ideas only, our own words/characters)
| # | item | status |
|---|---|---|
| 1 | boot: clay overview, first island colours in first, tagline | todo |
| 2 | intro camera dive + welcome card (Look around / See my work) | todo |
| 3 | tap/click to walk, pathfinding; long trips by scooter | todo |
| 4 | tapping water -> friendly toast | wip: UI in island/src/ui (store.js), needs scene wiring |
| 5 | WASD walk, camera follows | todo |
| 6 | Shift = ride (our scooter), faster | wip: scooter.glb + hero ride / ride_lean_L/R |
| 7 | small trick label (our own) | todo |
| 8 | proximity pill with key + verb | wip: UI in island/src/ui (store.js), needs scene wiring |
| 9 | postcards/memories floating over places, counter ticks | wip: UI in island/src/ui (store.js), needs scene wiring |
| 10 | pins: hover tooltip, tap -> travel + panel, deep link #id, prev/next | wip: UI in island/src/ui (store.js), needs scene wiring |
| 11 | top-right nav About / Work / Contact / sound | wip: UI in island/src/ui (store.js), needs scene wiring |
| 12 | passport sheet + how-to-explore | wip: UI in island/src/ui (store.js), needs scene wiring |
| 13 | passport complete -> reward moment (our own) | wip: UI in island/src/ui (store.js), needs scene wiring |
| 14 | animals with verbs + sounds when bubble shows | wip: dog happy/wag/sit, cat sleep/twitch clips ready (CHARS.md) |
| 15 | birds take off when near | wip: idle_peck -> takeoff -> fly clips ready |
| 16 | hidden easter egg | todo |
| 17 | ambient life: rickshaw, boat, wind | wip: auto.glb drive/idle ready |
| 18 | sit on a bench | wip: hero sit clip (seat 0.45 m) |
| 19 | camera buttons: zoom, whole world, back to hero | wip: UI in island/src/ui (store.js), needs scene wiring |
| 20 | sound toggle, AudioContext on first gesture, suspend when hidden | todo |
| M | phone: joystick, action buttons, docked postcards | wip: UI done (joy {x,y,mag} tested: mag 1 at edge, 0 on release), needs scene wiring |

## Motion (MOTION_TEARDOWN.md numbers; measured in headless Chrome 29 Dec, window.__rt.motion log)
| item | theirs | ours (measured) | status |
|---|---|---|---|
| walk top speed | 1.9 m/s | 1.90 m/s | match |
| walk 0 -> 90% | accel 7 -> ~0.24 s | 0.21 s | match |
| brake / pivot / turn | 11 / 16 / 15 rad/s, yaw only > 0.3 m/s | same constants (Hero.tsx P table) | match (no curve plot yet) |
| jump | h 0.85, g 22 up / 38 down, cut 0.45, coyote 0.1, buffer 0.13 | measured 29 Dec: peak 0.83 m (rAF sampling), air 494 ms (theory 0.278 + 0.211 = 0.489 s) | match |
| board (our scooter) | top 7.2, accel 1.8, push 2 / 0.7 s, friction 0.9, brake 7, turn 5 -> 2.1 | top 7.20 m/s, 0 -> 6.5 m/s in 1.48 s, same constants | match (numbers); a motor scooter that "kicks" is ours-different |
| controller | offset 0.02, autostep 0.3/0.12, snap 0.35, climb 45 / slide 50 | same Rapier calls | match |
| tap-to-walk | grid path, arrive slow-down, switch 0.35 / 0.06 | path.ts 0.5 m A* (height steps > 0.3 m blocked), same arrive formula; long trips (> 28 m) auto-ride | match: every door + dog reached, 3 bridges walked |
| animation blend | damp(w, target, 10), walk timeScale = speed | same (Hero.tsx, birds, dog) | match |
| camera | damp zoom 9, pan 6, ground height 5, zoom x1.35 | same | match |
| sound | buses .45/.6/.55, master .8, step every 0.42 m stone/wood, roll loop, suspend hidden | sound.ts: real CC0 files (island/assets/sounds, CREDITS.md): stone x4, wood x2, land, tap/open/close, stamp, bell, dog, wings, birds, water loop, scooter loop; 17/17 decode | match (files); levels by ear not yet checked |
| paired walk/ride video-frame sheet | final/parity/motion/walk_ride_sheet.jpg (ref + ours, W walk 2 s, Shift+S ride 2.4 s, ~0.2-0.3 s apart) | | wip: ours walks straight into My Studio from the spawn (moves little); camera follow matches |

## FPS proof, walking (29 Dec late; headless Chrome 159, d3d11 GPU, W held 10 s after Look around; rAF deltas)
| site | size | mean fps | 1% low | frames > 20 ms | worst |
|---|---|---|---|---|---|
| ref danielyesung.com | 390x844 DPR2 | 110 | 68 | 1 | 21 ms |
| ref danielyesung.com | 1440x900 | 115 | 52 | 6 | 28 ms |
| ours | 390x844 DPR2 | 140 | 35 | 1 | 292 ms |
| ours | 1440x900 | 140 | 33 | 1 | 327 ms |
Ours is faster on average, but has ONE 290-330 ms freeze on the first key press (frame 1-3). It is a synchronous keydown handler: dispatching the first keydown takes 122 ms in JS before any frame. Prime suspect: main.tsx `unlock` (A.unlock + SND.unlock, audio context / decode) still registered because the CDP-tapped "Look around" pointerdown did not remove it. Not yet proven. Our hero also only moved 3.8 m in 10 s with W (blocked by the hall in front of the start point); his walked freely.

## Walk motion r2 (29 Dec, BODY = HS*1.15, CLIP_V walk 1.2*HS) - strip city-src/final/parity/motion_walk_r2.jpg (top 2 rows his 10 fps, bottom ours ~7 fps)
| | his | ours | diff |
|---|---|---|---|
| top walk speed | 1.9 m/s | 3.715 m/s (= 1.9*BODY, measured __rt.motion) | scaled |
| steps/s | ~4.4 (40 fps crop: kick every ~9 frames) = 4.5 by his 0.42 m footstep rule | 4.12 (walk clip 0.883 s, timeScale 3.715/2.04 = 1.82) | -8% |
| body-heights/s | 1.40 (1.9 / 1.36 m capsule) | ~1.35-1.43 (3.715 / 2.6-2.75 m hero, bone span 2.60) | -4..+2% |
| rest -> 90% speed | - | 0.49 s | not measured on his |
Gap: our walk clip strides 0.38 body-heights vs his 0.31, so the 1.2 clip speed makes feet slip ~14% (0.31*HS m/s). Real fix: shorten the walk clip stride ~18% in chars pipeline, then CLIP_V back to 1.4.

### Haze r2: even teal + smooth chain haze (29 Dec, late)
World.tsx Water only: open water past 5-12 m goes to one even teal (uFar #9cb6ae -> #688c8e, mixed on plain island distance, no wobble) instead of shallow -> dark deep (#496d77) -> lighter far, so the dark 8-25 m ring is gone; 0-5 m shore/foam/shallow band untouched. Haze now follows distance from the chain's spine (segments between island centres, smooth, wide: 26-72 m) instead of per-island box contours; his haze has the same shape (cream top-right AND bottom-left of the world view, teal along the chain), which a screen-position haze did not give (tried, rejected). Ripple streaks and normal ripples now fade with the haze factor, not with island distance, which removed the mottled 25-40 m edge. Clouds unchanged.
Water medians (sRGB), band = distance from land in px at 1440 width: near 0-60, mid 60-200, far >200; world mask includes haze pixels, phone mask is teal water only:
| frame | band | his | ours before | ours after |
|---|---|---|---|---|
| world 1440x900 | near | (109,139,133) | (117,143,131) | (112,139,130) |
| world 1440x900 | mid | (174,185,178) | (154,177,160) | (101,136,132) |
| world 1440x900 | far | (188,198,191) | (166,184,167) | (133,156,147) |
| world 1440x900 | all | (139,158,152) | (147,169,155) | (107,139,132) |
| phone welcome 390x844 | near | (104,133,128) | (111,135,126) | (97,131,125) |
| phone welcome 390x844 | mid | (95,129,127) | (89,121,118) | (96,131,126) |
| phone welcome 390x844 | far | (91,125,124) | (87,119,117) | (97,133,129) |
| phone welcome 390x844 | all | (97,130,127) | (99,127,122) | (97,132,126) |
World luminance grid (9x6 patches) now has his layout: top-right 196-202 (his 200-209), bottom-left 173-201 (his 182-194), teal 122-139 along the chain (his 117-148). fps headless 144 at 1440x900 and 390x844 (DPR 3), same as before. Proof final/parity/haze_{world,phone}_r2.jpg.
Gaps: (1) world-view haze covers less area than his: his cream starts nearer the chain (his mid band median (174,185,178), ours (101,136,132)); pull the haze start in from 26 m only if the phone welcome stays clean. (2) phone near-shore band reads a little darker than before (97 vs 111 R; his 104), not traced.
