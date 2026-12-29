# Parity tracker: our islands vs danielyesung.com (every item, every frame)
Update a row whenever you change it. Status: todo / wip / match / ours-better (say why). Proof = the paired frame in final/parity/<id>_{ref,ours}.jpg (phone 390x844 AND desktop 1440x900), made with island/refshot.mjs (same steps on both sites) and island/pair.py.

## Frames (same moment on both sites, compared side by side)
| id | moment | ref | ours | status |
|---|---|---|---|---|
| F01 | loading: clay chain of islands + name chips + one-line tagline | ref_phone/00_loading, ref_desk/00_loading | ui_pair_{phone,desk}_loading (overlay: name + tagline + bar) | wip: overlay done, clay scene + island chips todo |
| F02 | welcome card (bottom sheet on phone, floating card on desktop), 2 buttons | 01_welcome, ref_desk/01_welcome | ui_pair_{phone,desk}_welcome | match (UI over sky; desktop card floats beside heroXY); voice button skipped |
| F03 | look around: hero close, controls visible (joystick + action buttons on phone) | 02_lookaround, ref_desk/02_lookaround | ui_pair_{phone,desk}_play | wip: controls match, scene todo |
| F04 | menu sheet: passport row, sound, whole world, how to explore list | 03_whole_world | ui_pair_phone_menu, ui_desk_menu | match |
| F05 | passport sheet: work slots + places slots | 05_passport, ref_desk/05_passport | ui_pair_{phone,desk}_passport | match (our slot art: coral seal, not dashed stamps) |
| F06 | work dropdown from top nav | 06_work | ui_pair_phone_work, ui_desk_work | match |
| F07 | drag/orbit result | 07_dragged | | todo |
| F08 | whole world overview (diagonal chain) | | | todo |
| F09 | pin tapped: hero travels, panel opens, island stays visible | | | todo |
| F10 | proximity pill near an animal/bench ("Pet the dog") | | ui_phone_pet, ui_desk_prox | wip: UI done, scene must set prox + heroXY |
| F11 | dusk/lights | | | todo |
| F12 | crossing a bridge | | | todo |

## Look
| item | ref | ours | status |
|---|---|---|---|
| chain of 4 square stone-plinth islands on a diagonal, bridges | yes | 4 islands 24x20 m, 3 arched stone bridges, chain upper-left -> lower-right with island.json camera.dir (final/parity/look_chain_d.jpg, look_chain_m.jpg; asset viewer final/preview_island/view.html, page port pending) | match |
| flat matte colours, palette texture + vertex AO, no image textures | yes | COLOR_0 = flat colour x baked AO, PaletteMaterial + GlowMaterial, 0 textures (look_hero_d.jpg) | match |
| chunky bevelled forms, recessed windows | yes | my props/Home/How I Work/terraces bevelled, framed inset windows + chajjas; brand/place models are decimated city models (McDonald's breaks up at 11% decimate) (look_hero_d.jpg) | wip |
| one oversized hero landmark per island | yes | My Studio 10 m on a 0.85 m balustraded terrace, 9.6 m tall; others 6.6-8.2 m; ref palace dominates its island more (look_hero_d.jpg) | wip |
| dense props, no empty paving | yes | 40-60 props per island + fill pass; still more open paving and fewer lawns/grass tufts than ref (final/preview_island/islands_sheet.jpg) | wip |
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
| total first load ~4.3 MB | yes | 3.45 MB (stage 1) | wip |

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
