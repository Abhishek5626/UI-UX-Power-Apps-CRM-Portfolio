# Detail inventory: his first island (Seoul) vs ours (studio zone) - 30 Dec, PART 1 of 2

Measured live, not eyeballed: muted headless Chrome (port 9461), his scene caught by the `isScene` setter hook, ours from `window.__rt.scene`. Every mesh: tris, instances, world size, materials, and an area-weighted colour histogram split by face direction (UP = treads/tops/roofs, SIDE = risers/walls, DOWN = soffits). Colour = palette texel x material colour (his) or vertex colour x material colour (ours), sRGB, rounded to 4.
Re-run: `node probe/inventory/probe.mjs 9461 https://danielyesung.com/ his.json 25000 1` (hook on) and `... http://127.0.0.1:5207/city-src/island/index.html ours.json 15000` (Chrome must be started muted first). Raw numbers: `probe/inventory/his.json`, `ours.json` (197 / 53 meshes).
Scale: his hero 1.443 m, ours 2.975 m, **ours = his x 2.062**. All "ours" dims below are already converted.

## How his is built (tech)
- Each building / sign / plinth = ONE glb mesh with `PaletteMaterial001` (MeshStandard, map = tiny palette strip 32x4, 64x4 or 128x4 px) + COLOR_0 baked AO. Colour regions come from UVs pointing at palette swatches, NOT from separate materials. Buildings also carry `emissiveMap` = the same strip (lit swatches = windows/signs).
- Props (trees, lamps, bushes, bench, grass, flowers) = InstancedMesh with plain white MeshStandard + vertex colours (colour AND AO in COLOR_0).
- Each building has a white MeshBasic proxy twin (1-9k tris) - see-through/occlusion helper, not drawn as colour.
- Ours: whole zone merged into one vertex-coloured mesh per zone (`static_studio` 37.4k tris, vc mean 0.29 vs his plinth 0.78), trees merged per zone (3.1k), lamps = 9 x (520-tri red sphere + 168-tri white core + 32-tri cap).

## The "divided into two" rule (measured on every his element)
Every his element uses **3-7 swatches**, and the split follows the face direction: tops one swatch LIGHTER than sides. Plinth: UP #F4ECE4 53% / #DCD4C4 28% / #D4C8B8 14% / #B8AC9C 4%; SIDE #D4C8B8 38% / #DCD4C4 28% / #F4ECE4 20% / #B8AC9C 11%. So stair treads, kerb tops and terrace tops read cream, risers/cheeks/kerb faces read one step darker stone, then AO darkens the inner corners. Ours: one muddy brown family per surface (UP #D8D4C8 16% then #84745C / #786854 / #7C705C; SIDE #6C5C48 / #948074), so treads and risers look like one texture.

## Element table (his Seoul island | ours | gap | build note in OUR units)
| # | Element | His (parts, colours, size in his m) | Ours | Gap | Build note (ours) |
|---|---|---|---|---|---|
| 1 | Plinth top + rim | `island-seoul` 48.6k tris, 13.18 x 1.75 x 13.19, 4 stone swatches (see rule above), AO vc mean 0.78 (sides/steps only, top vc 1.0) | merged in static_studio, browns #84745C-#6C5C48 dominate | his top is near-white cream, ours mid-brown; no tread/riser split | Top #F4ECE4, kerb/rim tops #DCD4C4, all vertical faces #D4C8B8, deepest course #B8AC9C. AO only on vertical faces + inner corners |
| 2 | Paving slabs | `island-seoul-flat` 17.1k, slabs 3 cm boxes, UP #D4C8B8 44% #DCD4C4 15% (+#B8AC9C), SIDE #D4C8B8 59% | see TILES_REF / HANDOFF_tiles Round 5 | already specced | Follow HANDOFF_tiles step 2 (sizes x2.062, joint 0.089, thickness 0.06) |
| 3 | Lawn patches | same flat mesh: TWO greens, #6C8C50 20% + #94A86C 18% (dark + light blobs) | trees only, no lawn | no two-tone lawn | Lawn blobs 0.6-2 m thick 0.04 on paving, dark #6C8C50 base + light #94A86C inner blob offset |
| 4 | Grass tufts | InstancedMesh **369** x 6 tris (crossed quads) 0.13 x 0.22 -> ours 0.26 x 0.45; vc, mean 0.62 | none | missing | 1 InstancedMesh, ~370 on island 1, along lawn edges + tile joints, wind shader |
| 5 | Flowers | InstancedMesh 34 x 6 tris, 0.07 x 0.145 -> 0.14 x 0.30, #B4CCA0 stem + white head | none | missing | 1 InstancedMesh ~35, near lamps + lawn |
| 6 | Hall (main building) | `seoul-hall` 65.6k tris, 6.59 x 5.13 x 4.49 (3.6 hero tall). ROOF up grey #7C7C80 48%; base terrace #D4C8B8 32%; SIDES red columns #A84430 33%, gold #D8A848 13%, ochre #A47830 13%, teal #308C74 12%, dark teal #24605C 7%, cream #FCF8F0 7%; SOFFIT #24605C 46% (eaves painted dark teal). 7 colours. Plus 8 teal #225E5C + 8 gold #D6A746 hanging bell pieces (InstancedMesh) | our studio building in the merged mesh, 2-3 colours | his has 7 swatches split by part (roof / soffit / columns / brackets / base) | Ours 13.6 x 10.6 x 9.3. Roof grey #7C7C80, eave soffit #24605C, columns #A84430, bracket bands teal #308C74 + gold #D8A848, stone base #D4C8B8 with #F4ECE4 tread tops; 8 tiny bells at eave corners |
| 7 | Small building A (jjimjilbang) | 6.6k, 2.71 x 3.55 x 2.36: walls brick #8C4434 29%, stone trim #D4C8B8 24%, cream #F4ECE4 10%, glass #D0D4D8 10%, window frame #64787C 5%; roof #DCD4C4 + grey #A8ACAC | merged block | no wall / trim / frame / glass split | Ours 5.6 x 7.3 x 4.9. Wall #8C4434, base course + cornice #D4C8B8, sills cream #F4ECE4, frames #64787C, glass #D0D4D8 emissive via lit swatch |
| 8 | Small building B (clinic) | 5.5k, 2.56 x 2.60 x 1.99: pink wall #D8C0B4 69%, frame #64787C 9%, glass #D0D4D8 8%, cream trim 4%; roof #DCD4C4 / #A8ACAC | merged block | same | Ours 5.3 x 5.4 x 4.1. One pastel wall + 4 accent swatches; roof cap 2 tones (light top #DCD4C4, grey lip #A8ACAC) |
| 9 | Gate / tower (beacon) | 5.2k, 3.1 x 5.84 x 2.92, all emissive-mapped; sides cream #FCF8F0 62%, stone #D4C8B8 14%, dark teal #24605C 10%, #B8AC9C 10%; tops green #94A86C / #6C8C50 | n/a | landmark missing on island 1 | Ours 6.4 x 12.0 x 6.0, cream body, teal trims, planted top 2 greens |
| 10 | Sign / banner | `sign-seoul` 6.2k, 4.83 x 1.75 x 0.5: grey cap #7C7C80, faces teal #308C74 31%, gold #D8A848 29%, brown #5C3C2C 26%, red #A84430 | none comparable | missing | Ours 10.0 x 3.6 x 1.0. 3D letters/board: brown post #5C3C2C, board teal, gold lettering, grey cap |
| 11 | Trees (common) | InstancedMesh 5 x 3.1k tris, 2.06 x 2.38 x 1.53: leaf dark #4C6C48 + light #708C5C (2 greens), trunk #885844, strong vc AO | merged 3.1k per zone, greens #386034/#547C3C + trunk #8C6014 | his canopy has light top / dark under split; ours darker and one blob | Ours 4.2 x 4.9 x 3.2. Light #708C5C on UP faces, #4C6C48 SIDE, trunk #885844 (less orange than our #8C6014) |
| 12 | Feature trees | ginkgo 1 x 2.8k, 1.82 x 3.27: #E8B83C / #D4A844 + trunk #8C7460; maple 1 x 1.7k, 1.18 x 1.87: #D05830 / #DC6C34 | pink #D890A8 + orange #D49024 in merged trees | ok idea, ours lower count of tones | Keep 1 yellow + 1 red per island, 3 tones each (light top, mid, dark under) |
| 13 | Stone lantern (seokdeung) | InstancedMesh 4 x 2.84k tris, 0.48 x 1.02 x 0.48 (0.71 hero); 6+ stone tones #C4BCA8 #D4C8B8 #B4AC9C #948C80; head 44 tris lantern #FFF1D6 emissive #AAA08E i0.256 | 9 x red sphere 1.1 m + white core + cap | ours = ball, his = stacked stone with lit box | Ours 1.0 x 2.1 x 1.0: base / shaft / fire box (lit #FFF1D6) / wide cap / finial, stone tones as listed. See LIVELY_TEARDOWN s2 for light pools |
| 14 | Bench | 1 x 1.88k, 0.8 x 0.52 x 0.6: stone legs/top #D4C8B8 72% up, wood #5C3C2C slats | none | missing | Ours 1.65 x 1.07 x 1.24 |
| 15 | Potted bushes | InstancedMesh 4 x 830 tris, 0.27 x 0.39 x 0.26: green #6C8850 + pot #5C3C2C / #4C3024 + soil #8C7460 | none | missing | Ours 0.56 x 0.80 x 0.54, 3 parts |
| 16 | Ferry dock | 1.7k, 1.18 x 1.14 x 1.05: deck tops #B8885C 53% / #B49C7C, posts + sides #8C5844 44%, rope dark #2C2420, blue #4064A4 accent | boats only | missing | Ours 2.4 x 2.4 x 2.2, plank tops lighter than posts |
| 17 | Animals | skinned cat/fox 29k tris 0.4 x 0.8 x 1.72 (#D8883C + cream + brown); magpies 4k tris x3 (#2C2420, #245C5C, cream, #4064A4) | dog 4.1k, 3 birds 2.3-2.4k | his use 3-4 colour regions incl. a blue/teal accent | Add teal #245C5C + blue #4064A4 accent to our bird palettes |
| 18 | Clouds | InstancedMesh 4 x 1.26k, 4.0 x 1.36 x 1.49, #FBF7F0 emissive same 0.25 | 48 x 80 tris, #FFFFFF emissive #EFE8DC 0.45 | ours brighter + low-poly | 1.26k-tri lumpy clouds, colour #FBF7F0, emissive 0.25 |
| 19 | Water | plane 260 x 260, #6B97A1 | plane 700, #FFFFFF (shader/other colour not read) | check | not checked: our water colour path |

## PART 2 (30 Dec): per-triangle pass on his `island-seoul` (48.6k tris)
Method: `probe/inventory/p2/tri.js` (every triangle: centroid, normal, area, palette colour, vc) -> `p2/his_tri.json`; `p2/vtx.js` (full vertices inside `window.__BOX`) for one post (`p2/v_post.json`) and one rim stretch (`p2/v_rim.json`); analysers `p2/an1.py` (UP levels), `an2.py` (level clusters), `an3.py` (faces by height + direction), `an4.py` (per-tri boxes). His island centre x -17.5, z 0, top y 0. Ours = his x 2.062 (ours in brackets).

| # | Element | His (measured, his m) | Build note (ours) |
|---|---|---|---|
| 20 | Stairs (hall approach, east side) | Block steps, NOT one sloped texture. Flight 1: tread y 0.135, depth 0.50, width 1.44, riser 0.135, then 0.115 riser onto lower terrace (y 0.25). Flight 2 the same onto upper terrace (tread 0.41, top 0.53). Tread top #D4C8B8 vc 1.0 (no AO), riser #D4C8B8 vc 0.78, landing/terrace top #DCD4C4, ground #F4ECE4. Cheek walls: thin strip, top #DCD4C4 at z +-0.75. No nosing overhang; edges chamfered ~0.01 | Tread depth 1.03, riser 0.28 / 0.24, width 2.97. Tread one swatch darker than landing (#D4C8B8 vs #DCD4C4), riser same swatch but AO 0.78, so the split reads by light. Cheek top #DCD4C4 at +-1.55 from centre, chamfer 0.02 |
| 21 | Two-tier terraces | Lower terrace top y 0.25 (~6.5 m square, area 42.4), upper y 0.53 (~5.1 m, area 25.8), both #DCD4C4 vc 1.0; terrace side wall #DCD4C4 vc 0.9 | Tiers 0.52 and 1.09 high, 13.4 and 10.5 square |
| 22 | Terrace edge coping | Base kerb blocks 0.48 long x 0.11 deep x 0.13 tall #D4C8B8 (vc 0.4-0.9, darker low); wall-top coping stones 0.96 long x 0.12 deep, 0.02 proud lip, #B8AC9C | Kerb blocks 0.99 x 0.23 x 0.27; coping 1.98 long x 0.25 deep, 0.04 proud, #B8AC9C |
| 23 | Balustrade (both terraces) | Korean stone rail, posts + 3 rails, no balusters. Base rail #B8AC9C 0.06 tall x 0.12 deep (top +0.09 above terrace). Posts #D4C8B8 0.07 square, chamfered (octagon), y +0.06..+0.41, domed cap; spacing 1.94 (x -22.91 / -20.97 / -19.03 / -17.09). Mid rail #D4C8B8 0.03 x 0.04 at +0.17..+0.20. Top rail #D4C8B8 0.04 x 0.06 at +0.30..+0.34. Rails run the full side (5.82) | Base rail 0.12 x 0.25 #B8AC9C; posts 0.14 sq octagon, 0.72 tall + dome, every 4.0; mid rail 0.06 x 0.08 at 0.35-0.41; top rail 0.08 x 0.12 at 0.62-0.70; all #D4C8B8 except base rail. Gap at stair openings |
| 24 | Plinth rim / kerb stones | Wall = separate chamfered blocks in courses. Cap course 0.10 tall, 0.30 deep, chamfer 0.02, mostly #D4C8B8 85% / #DCD4C4 14%. Body courses 0.17 tall (y -0.10..-0.27, -0.28..-0.44, -0.44..-0.62), blocks 0.64-0.75 long, joints 0.04-0.05 recessed 0.02, running bond (next course offset 0.1-0.4), each block a random swatch (#DCD4C4 / #D4C8B8 / #B8AC9C, plus #F4ECE4 faces), moss #6C8C50 ~8% on course 3. Face vc 0.75-0.80; ledge under the cap vc 0.22 | Cap 0.21 tall, 0.62 deep, chamfer 0.04; 3 body courses 0.35 tall, blocks 1.3-1.55 long, joints 0.09 recessed 0.04, running bond, per-block random swatch, moss blobs #6C8C50 on the middle course, dark AO line under the cap. Total wall 1.28 |
| 25 | Ours (static_studio = mesh `acf`, 37.2k tris) | Dumped to `p2/ours_tri.json` (bb x -57.9..-26.2, y -1.1..11.6, z -21.4..5.8) but NOT analysed yet | next helper: run `python p2/an1.py p2/ours_tri.json` and an2/an3 on our stair + rim spots |

## Ranked build order (one builder pass each, most visible first)
1. Plinth rim as real block courses (row 24) + two-tone top (row 1): cap course, 3 running-bond courses, per-block swatch, recessed joints, moss, AO under cap.
2. Stairs as block steps with tread/landing split + cheek walls (row 20), terraces two tiers (row 21).
3. Terrace coping + balustrade posts/3 rails (rows 22-23).
4. Paving rows per HANDOFF_tiles step 2 (row 2).
5. Hall: roof / soffit / columns / bracket bands / stone base swatches (row 6).
6. Small buildings: wall / base course / cornice / sill / frame / glass, glass lit (rows 7-8).
7. Lawn two-tone blobs + 370 grass tufts + 35 flowers, wind shader (rows 3-5).
8. Trees: light-top / dark-side canopy, trunk #885844 (rows 11-12).
9. Stone lanterns x4 replacing red balls + pools (row 13).
10. Sign / banner (row 10); then bench, bushes, dock (14-16); clouds + bird accents (17-18).

## NOT done (next helper)
- Our per-triangle analysis (row 25): data saved, analysis not run.
- The 12 side-by-side crops `final/parity/detail/<element>.jpg` (phone 390x844 + desktop 1440x900): NOT made. Use `tools/bldpair.sh <tag>`, then crop; to frame a spot set our `__rt.G.hero.x/y`.
- Hall stone base / wall copings of buildings (`seoul-hall` data is in his_tri.json, levels printed by an1.py: base #D4C8B8 at y 0.64, gold #D8A848 sill at 0.94) not written up as rows.
- Water colour on ours.
