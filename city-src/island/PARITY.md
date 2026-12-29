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

## Look
| item | ref | ours | status |
|---|---|---|---|
| chain of 4 square stone-plinth islands on a diagonal, bridges | yes | 4 islands 24x20 m, 3 arched stone bridges, chain upper-left -> lower-right with island.json camera.dir (final/parity/look_chain_d.jpg, look_chain_m.jpg; asset viewer final/preview_island/view.html, page port pending) | match |
| flat matte colours, palette texture + vertex AO, no image textures | yes | COLOR_0 = flat colour x baked AO, PaletteMaterial + GlowMaterial, 0 textures (look_hero_d.jpg) | match |
| chunky bevelled forms, recessed windows | yes | r3: My Studio hall, Travel globe + kiosk, McDonald's toy shop procedural, bevelled, deep-set windows; Starbucks/Nike/My Work/Say Hello still decimated city models; scripted forms still plainer than the ref's hand-modelled palace (final/parity/look_live_d_r3.jpg) | wip |
| one oversized hero landmark per island | yes | r3: My Studio 15.6 x 9.8 m roof, 14.6 m tall (was 10 m / 9.6 m), slate hip roof, deep eaves, red pillars, 1.1 m balustraded terrace; globe 8.7 m vs Say Hello 3.6; McDonald's 8.3 m pylon vs Starbucks 4.2 / Nike 2.9; My Work 9.2 m wide x 7.2 vs How I Work 4.6. Dominance reads in the live pair; detail/finish below the ref (look_live_m_r3.jpg, look_live_d_r3.jpg) | wip |
| dense props, no empty paving | yes | r3: kerb band of hedges + grass strips with tall tufts, tufts on every lawn edge, 4-9 extra blob trees per island (4 colours), 2 m-grid check = 0 open cells over ~3x3 m on all four. Ours now reads busier than the ref, whose palace plaza is open paving (final/preview_island/r3/) | wip |
| colour: warm cream stone, mid-green grass, strong roofs | yes | r3 asset colours warmer/more saturated, 1.2 m tiles with joints, slate roof #5C636B. Measured in the live desktop frame: stone #b69d7a v0.71 vs ref #c9af91 v0.79 (ours darker/muddier), grass #456a0d s0.87 vs ref #576829 s0.62 (ours too saturated) | wip |
| hero big on screen (~1/3 storey) | yes | hero.glb 1.75 m adult, slim, smooth flat colours (island/assets/chars) | wip (not in page yet) |
| water: light shallow rim, deeper teal, fades into sky gradient | yes | ref colours #a5cbc3/#6b97a1/#f7f3ea, rings removed, highp; world view still reads dark far out | wip |
| sky gradient #f4e6d6 -> #cddcda | yes | same values + own dusk pair | wip |
| animals with speech bubbles | yes | dog/cat/pigeon/myna/crow glbs with idle/sit/happy clips; bubbles not wired | wip |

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
