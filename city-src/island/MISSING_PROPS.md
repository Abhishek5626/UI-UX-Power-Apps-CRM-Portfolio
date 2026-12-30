# Missing props: danielyesung.com vs our island (30 Dec, PARTIAL)

Measured live: muted headless Chrome (port 9461), his scene via the `isScene` hook, AnimationClips via a `blendMode` setter hook, ours via `window.__rt.scene`.
Re-run: `node probe/inventory/probe2.mjs 9461 https://danielyesung.com/ his2.json 25000 1` and `... http://127.0.0.1:5207/city-src/island/index.html ours2.json 15000`. probe2 = dump2.js (dump.js + instance positions, material names) + snap.js twice 3 s apart -> `moved`. Raw: `probe/inventory/his2.json` (197 meshes, 41 moved, 16 clips), `ours2.json` (57 meshes, 10 moved), readable `his2.txt`.

Scale: his hero 1.443 m (DETAIL_INVENTORY), ours 1.7 m (brief) -> **ours = his x 1.178**. All sizes below are already in OUR metres, W x H x L (x, y, z of one instance, axis-aligned). NOT checked: our hero skinned bbox reads 3.23 m tall (bind pose); confirm 1.7 m before building.
His islands (centre x): Seoul -17.5, Seattle 0, Austin 14.5, NYC 31. His tech: every prop is an InstancedMesh with white MeshStandard + vertex colour (colour + AO baked); lit parts are a separate tiny InstancedMesh named `lantern` (emissive cream #FFF0D4) placed on the prop.

Status key: MISSING = nothing like it in ours; WEAKER = we have a stand-in; MATCHED.

| # | Object (his) | Count | Size ours (m) | Main colours by part | Tris | Where | Moves | Ours |
|---|---|---|---|---|---|---|---|---|
| 1 | Taxi (NYC yellow cab) | 3 | 0.62 x 0.60 x 1.37 body; lit glass/lamp part 0.49 x 0.41 x 0.72 | body #F4B41C 55% top / darker #C89414; windows #607478; tyres/bumper #2C2420; lamps #FFF0D4 emissive | 2688 + 244 lit | NYC, on the street at z -1..-5.5 between the two lamp rows | YES, drives (instance matrices change) | MISSING. Indian version: black-yellow Premier Padmini taxi or auto-rickshaw, same chunky 1:0.45 proportions |
| 2 | Signs / big letter boards (one per island) | 4 | 4.9-5.7 x 1.8-2.1 x 0.3-0.7 | Seoul teal #308C74 / gold #D8A848 / brown post #5C3C2C / grey cap #7C7C80; NYC black #2C2420 + cream #FCF8F0 letters; Austin cream + blue #80B8D4; Seattle dark green #3C5848 + wood #B8885C | 6.2-9.3k | front edge of each island, facing camera | no | MISSING (ours has no island name board) |
| 3 | Street lamps, NYC (cobra-head) | 4 | 0.13 x 2.37 x 0.83, head 0.09 x 0.03 x 0.19 at 2.24 | pole #484844 / #40403C, cap #A8ACA8, head #FFF0D4 lit | 424 + 80 | NYC, both sides of the taxi street (z -0.2 and -1.8) | no | WEAKER: ours = 9 red 1.1 m balls on poles |
| 4 | Street lamps, Seattle (black post + lantern) | 4 | 0.19 x 1.61 x 0.17, lantern 0.19 x 0.22 x 0.20 at 1.41 | post #24201C/#2C2420, lantern #FFF0D4 lit; light pool decal 2.24 disc under each lamp (17 pools total) | 508 + 224 | Seattle, path edges at +-1 m off the walk line | no | WEAKER (see 3) |
| 5 | Stone lanterns, Seoul | 4 | 0.57 x 1.20 x 0.57, fire box 0.15 x 0.21 at 0.71 | stone #C4BCA8 / #D4C8B8 / #B4AC9C, box #E0D4BC lit | 2840 + 44 | Seoul, in pairs flanking the hall approach | no | WEAKER (red balls) |
| 6 | Ferries | 2 | Seattle 3.78 x 1.16 x 0.74; NYC 1.34 x 1.40 x 4.50 | hull cream #FCF8F0 + teal #308C74 (Seattle) or blue #4064A4 (NYC); windows #64787C; trim #2C2420; all lit-mapped | 1924 / 936 | water beside Seattle and NYC docks | YES, sails a route | WEAKER: ours boat + skiff 4.8 x 0.6 x 2 (only 1 moves). With floating islands: turn into sky boats / air ferries |
| 7 | Food cart (NYC hot-dog style) | 1 | 1.24 x 1.67 x 1.08; lit menu panel 0.54 x 0.24 | body silver #A8ACA8 / #D0D4D4, red #B84430, umbrella yellow #D4A844, wheels #282420 | 1260 + 12 | NYC street corner (25.3, -2.3), next to the road | no | MISSING. Indian: vada-pav / chai thela with striped umbrella |
| 8 | Airstream food trailer (Austin) | 1 | 1.69 x 1.10 x 0.92; lit hatch 0.61 x 0.26 | shell #D0D4D4 / #CCD0D4, top #DCD4C4, wheels #24201C | 1492 + 12 | Austin, lawn edge (13.9, 1.4) | no | MISSING. Indian: chai truck / tempo |
| 9 | Pergola + string lights (Austin beer garden) | 1 | 4.82 x 2.51 x 3.72; light strings 4.52 x 0.28 x 3.56 at 2.12 | frame #885844 / #2C2420, bulbs #FCECD4 lit | 1992 + 2340 | Austin centre (16.3, 0.1) | no | MISSING. Indian: shamiana with toran + bulb strings |
| 10 | Benches | 4 (Seoul 1, Seattle 2, NYC 1) | Seoul 0.94 x 0.61 x 0.71; Seattle 1.18 x 0.44 x 0.42; NYC 1.18 x 0.81 x 0.59 | stone #D4C8B8 + wood #5C3C2C (Seoul); wood #B88458 + stone #D0C8B4 (Seattle); slats #B8885C + iron #2C2420 (NYC) | 1884 / 308 / 14128 | path edges, back to the plaza, never on the walk line | no | MISSING |
| 11 | Fountain (Seattle) | 1 | 2.20 x 0.21 x 2.17 basin; water disc 1.41; spout 0.07 x 0.21; 90 drops | water #6C98A0, rim #D4C8B8, moss #6C8850, drops #F8F4E8 | 4356 + 40 + 32 + 90x36 | Seattle plaza (-0.3, 3) | YES (drops) | MISSING |
| 12 | Landmark tower with moving lift (Space Needle) | 1 + lift | 2.02 x 8.02 x 2.02; lift 0.29 x 0.18 x 0.22 | cream #FCF8F0, grey #64787C, gold #D8A848; lift gold #D8A848 + #64787C | 12406 + 176 | Seattle back-left | lift YES (rides up/down) | MISSING. Indian: temple shikhara or clock tower with a lift / bell |
| 13 | Sailboats | 2 | 0.22 x 1.24 x 0.76 | sail cream #FCF8F0 / #F4ECE4, hull + stripe blue #4064A4 | 276 | water north of Seattle/Austin | YES | MISSING (in the sky: kites or small airships instead) |
| 14 | Ferry docks | 2 | 1.39 x 1.34 x 1.24 | deck tops #B8885C / #B49C7C, posts #8C5844, rope #2C2420 | 1708 | island edge at Seoul and NYC | no | MISSING |
| 15 | Subway entrance (NYC) | 1 | 1.07 x 2.06 x 1.70 | stone #D4C8B8 / #B8AC9C, green rail #305C44, globe lamps lit | 7076 | NYC sidewalk (31.3, 1.6) | no | MISSING. Indian: metro stair / BEST bus stop |
| 16 | Billboard on posts (Pepsi) | 1 | 2.82 x 2.68 x 0.35 | board #2C2420 71%, red #E44430, posts #D4C8B8 | 5958 | NYC rooftop edge | no | MISSING. Indian: hand-painted hoarding |
| 17 | Fire hydrant (NYC) | 2 | 0.25 x 0.37 x 0.22 | red #B84430, caps silver #D0D4D4 | 556 | NYC kerb, by the road (27.8, 0.2) / (34.2, -2) | no | MISSING |
| 18 | Litter bin, green (NYC) | 2 | 0.32 x 0.43 x 0.31 | #244834 / #305C44, rim #2C2420 | 676 | NYC kerb, opposite side to the hydrants | no | MISSING |
| 19 | Parked bike / scooter (Seattle) | 1 | 0.24 x 0.58 x 1.02 | frame red #B84430, tyres #2C2420, metal #D0D4D4 | 812 | Seattle plaza edge (-3.9, 3.4) | no | WEAKER: ours has a ride scooter rig (2928 tris) at the origin; no parked ones |
| 20 | Potted bushes (Seoul) | 4 | 0.32 x 0.46 x 0.31 | leaf #6C8850, pot #5C3C2C / #4C3024, soil #8C7460 | 830 | Seoul, at building doors | no | MISSING |
| 21 | Hanging eave bells (Seoul hall) | 8 | 0.08 x 0.07 x 0.08 + 0.01 x 0.09 string + 0.06 x 0.08 gold clapper | teal #205C5C, gold #D4A844 | 8 + 16 + 6 | hall eave corners, y 3.1 and 4.8 | YES (swing) | MISSING. Indian: temple ghanta |
| 22 | Grass tufts | 675 (369 / 155 / 128 / 23) | 0.13-0.15 x 0.21-0.27 | vertex grey #D0D0D0 x vc 0.62 (tinted green in shader) | 6 | lawn edges, every island | no (wind not caught in 3 s) | MISSING |
| 23 | Flowers | 60 (34 / 12 / 10 / 4) | 0.08-0.10 x 0.17-0.22 | stem #B4CCA0 + white head | 6 | lawn edges near lamps | no | MISSING |
| 24 | Falling leaves / petals | 86 (46 Seoul, 30 Seattle, 10 NYC) | 0.08-0.10 x 0.06 flat | white x tint per island | 5 | under feature trees | YES | MISSING |
| 25 | Steam puffs (NYC street) | 56 | 0.48 x 0.41 x 0.48 | white #FFFFFF | 180 | NYC street (28.9, -0.3), rising 1.2-1.8 | YES | MISSING. Indian: chai-cart steam |
| 26 | Water foam rings | 15 + 4 (4 move with boats) | 1.53 / 2.83 discs | #F8F4E8 | 2 | round rocks, docks, boat wakes | 4 YES | n/a once islands float (swap for cloud wisps) |
| 27 | Skateboard (hero ride) | 2 | 0.77 x 0.10 x 0.19 | deck red #A84430 + grip #2C2420, trucks #B8AC9C, wheels #FCF8F0 | ~1.9k in 13 parts | under hero + a parked one at (0, 0) Seattle | with hero | MATCHED in idea (our scooter) |
| 28 | Throw ball | 1 | 0.18 sphere | red #B84430 | 468 | Seattle plaza (1.8, 3); hero has a `throw` clip | no | MISSING |
| 29 | Animals: fox/cat (Seoul) 1, dog (Seattle) 1, magpies 2, seagulls 3, pigeons 6, long low skinned animal (NYC dock, unidentified) 1 | 14 | fox 0.47 x 0.94 x 2.02 (with tail); dog 0.28 x 0.73 x 1.03; magpie 0.20 x 0.32 x 0.58; gull 0.23 x 0.38 x 0.52; pigeon 0.20 x 0.31 x 0.43; NYC animal 0.22 x 0.20 x 1.12 | fox #D8883C / #FCF8F0 / #5C3C2C; dog #FCF8F0 / #7C7C78; magpie #2C2420 / #245C5C / #4064A4 / cream; gull #E8ECF0 / #D0D4D4 / beak pink #ECA4B8; pigeon #90909C / #B4B8C0 / #7C7C7C | 29078 / 20228 / 4024 / 4488 / 2594 / 5170 | on plazas, roofs (gulls at y 2.1-2.9), pigeons clustered on NYC plaza (31-33, 1-4) | all YES (skinned) | WEAKER: ours dog 1 + pigeon 3 + myna 2 + crow 1; NOT checked: our pigeon bbox reads 1.7 x 2.9 x 3.9 (bind pose?), verify real size |
| 30 | Clouds | 4 + 4 + 4 | 2.53 x 0.90 x 1.19 / 3.06 x 1.04 x 1.24 / 4.74 x 1.61 x 1.76 | #FCF8F0 | 900 / 900 / 1260 | around and below the islands (y -0.6..0) | no | WEAKER: ours 136 x 80-tri puffs |

Not seen in his scene at all: cars other than taxis, buses, mailboxes, bollards, flags, banners, people/NPCs (only the hero). His hero clips (16): crouch, fold_arms, idle, jog, jump_air/land/start, kneel, nod, scatter, sit, sit_down, stand_up, throw, throw_upper, walk.

## Most visible missing, build order
1 taxi (moving, on a street), 2 island name boards, 3-5 real lamps (3 styles + light pools), 6 sky ferries, 7-9 food cart / trailer / pergola with string lights, 10 benches, 11 fountain, 12 landmark with moving lift, 17-18 hydrant + bin pairs on kerbs, 22-23 grass + flowers.

## Clear walkways (step 4): NOT DONE
Only an observation from the positions above: his kerb props (hydrants, bins, lamps, benches, carts) sit at the edge of a road or path, in pairs on opposite sides (NYC lamps at z -0.2 and -1.8, leaving the 1.6 his-m = ~1.9 m ours taxi street clear; Seattle lamps at +-1 off the walk line, ~2.4 m ours clear). Not measured: a footprint grid / distance transform per island. Next helper: dump per-instance world XZ boxes of all props (skip island*, *-flat, water, clouds, white MeshBasic proxies), rasterise 0.1 m, report the median clear width of the free corridors, same for ours.

## Crops (step 5): NOT DONE
`final/parity/missing/` taxi + vehicles crops at 390x844 and 1440x900 not made. Taxis are at his world (24-34, 0, -1..-5.5), NYC island; frame the camera there.
