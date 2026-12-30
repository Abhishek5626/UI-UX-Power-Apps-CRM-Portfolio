# Why danielyesung.com looks lively and ours looks dead (30 Dec, measured live in headless Chrome via a three.js devtools hook + his App bundle)

Crops: `final/parity/lively/` (`*_d.jpg` desktop 1440 DPR2 crops, `his_phone.jpg` / `ours_phone.jpg` phone 390 full views). Source shots: `final/parity/raw_bld/r1/`.

## 0. Headline numbers
| | his | ours |
|---|---|---|
| meshes / tris in scene | 178 / 756k (4 islands) | 53 / 183k |
| InstancedMesh / instances | **60 / 1,748** | 2 / 96 |
| materials with emissive | 21 emissiveMap palettes + 18 lantern mats | 4 GlowMaterial + 48 cloud instances |
| moving things (1 s sample) | 46 objects + 14 instanced sets | hero, 3 birds, dog, 2 boats |
| post-processing | **none** (no composer, no bloom, no SSAO) | none |
| tone mapping | Neutral (7), exposure 1.0 | Neutral (7), exposure **1.2** |
| pixels V>0.92 (cream/white) | **7-9%** | **0%** |

Lights are basically the same as ours (we already copied them). The liveliness is NOT from lights or postprocessing. It comes from 5 things: value range (real whites), bevelled jittered tiles with baked AO, lots of instanced life (grass, clouds, smoke, birds), wind shader on all foliage, and small saturated accents (signs, neon, lanterns) on a pale base.

## 1. Lights
- Exact list (his): Hemisphere sky #f8f1e6 / ground #9f907f i1.45; Sun Directional #ffe1bd i2.5 at (-7,26,16) castShadow; fill Directional #b7c6e6 i0.42. No point/spot lights, no env map, no fog, scene.background null (CSS/shader sky).
- Ours: hemi #fbf6ee 1.45, sun #fff0dc **2.7**, fill **0.65**, exposure **1.2** -> flatter, washed midtones and no clean highlights. Copy his exactly: sun 2.5, fill 0.42, exposure 1.0.
- "Lights effect" = **emissive, not lights**: every building glb has an emissiveMap that IS its palette strip (64x4 / 128x4 px, ~6% of swatches lit = window/neon/sign swatches), emissive #ffffff i1.0, so window and sign colours never get shaded and read as glowing in daylight. Neon tubes = `meshBasicMaterial color neonGlow #ff8f72, toneMapped:false`.
- Lanterns/lamps: emissive i = `0.25 + glow*dusk` (bundle: `e.emissiveIntensity=.25+r*lF.dusk`). Clouds: clay #fbf7f0 emissive same colour 0.25 (self-lit, never grey).
- Dusk mode: lerps sun #ffe1bd->#ffbe94, fill ->#9aa2e2, hemi sky ->#f7d6c6, ground ->#8c8296, sky gradient ->#f2cbb0/#a9b6cf; `dusk = smoothstep`. What triggers dusk was NOT checked.

## 2. Lamps (street light)
- Prop list: `lamp` x4 (Seattle sea wall, r 0.07 m collider = a thin post), `seokdeung` stone lantern x4 (Seoul gates/hall, r 0.24), `string-lights` glb (Austin, pole runs), cobra-head lamps x4 (NYC), halal cart + food trailer glows. Each lamp glb 6-17 KB, palette material, head mesh emissive #fff1d6 (`lantern`).
- Light pools: NOT real lights. One InstancedMesh of ground quads, additive (`blending:2`), toneMapped false, depthWrite false, polygonOffset -2, 3.5 cm above ground, map = 64 px canvas radial gradient (stops 1 / 0.6@0.35 / 0.18@0.7 / 0). Per kind `{lamp r0.95 strength0.5 lantern}`, `{seokdeung r0.85 0.42 window #ffcf8a}`, `{cobra reach0.55 r1.2 0.55}`, `{halal r0.55 0.32 windowAmber #ffad6b}`, string-light runs r1 0.22 at each span midpoint. Visible only when `(dusk-0.2)/0.8 > 0.01`.
- Ours: `Lamps()` = instanced spheres r0.24 emissive 0.15+dusk*3, no pools (World.tsx:199-211). Crop `ours_lamp_d.jpg` vs `his_lantern_d.jpg`: his lantern = stacked base / shaft / fire box with openings / wide roof cap / finial, ~1.2x hero height; ours = a plain box post with a flat pyramid cap.
- Build: model 3 lamp types (5-6 parts each, bevels 1-2 cm, AO in COLOR_0, emissive head only), plus the additive pool InstancedMesh above.

## 3. Tiles / paving (biggest "3D look" gap)
- His Seoul island base = ONE glb mesh, 48.6k tris, 13.2 x 13.2 m plinth (2 m model x scale 6.59), palette material + COLOR_0.
- Normals: only **8%** of verts face straight up, **62% slanted** (0.3<|ny|<0.98), 30% vertical -> every tile is a bevelled/rounded slab, the bevel takes most of the geometry.
- Flat-up faces sit at 8 levels (model -0.11..+0.11 = about -0.7..+0.7 m world): these are terraces/steps/kerbs, not per-tile jitter. Per-tile height jitter was not measured; the tile look comes from the bevels + AO below.
- Vertex colour mean 0.75, **std 0.22** -> strong baked AO in every groove (dark grout from AO, not a dark line texture); colour per tile varies through the palette swatch + AO.
- Tile size ~0.9-1.2 m (about 2/3 hero height) in mixed sizes (big slabs + border runs), groove ~3-5 cm (from crop `his_tiles_d.jpg`; not measured in geometry).
- Separate `island-seoul-flat` (17k tris, no vertex colours) = flat cap layer/collider-ish variant.
- Ours (`ours_tiles_d.jpg`): flat quads with thin dark lines, all at one height, no bevel highlight, no AO falloff in the joints -> reads as a printed floor. Our paving source was not read (island.py has 153 pav/tile/bevel hits; not checked).
- Build: in Blender, each tile = box with 2-3 cm bevel (2 segments), random height 0-8 mm, random +-3% value jitter, 3-4 cm gap; bake AO to COLOR_0; join; ~30-50k tris per island is fine.

## 4. Life and motion (his, measured)
- Wind vertex shader on every foliage InstancedMesh + matching customDepthMaterial (shadows sway too): `sw=(sin(ph)*.7+sin(ph*2.31+1.7)*.3)*wh*wh*uWind*gust`, ph = t*1.25 + x*0.71 + z*0.93, gust 0.65+0.35*sin(t*0.37+x*0.2). Trees amount 0.006-0.008 from 0.9-1.1 m up; grass 1.6 from 0.
- Grass tufts: InstancedMesh, density 11 per m2 of lawn, random yaw, scale 0.75-1.35, y-scale x0.8-1.3, instanceColor random from [grass #93a96a, moss #6d8a51, pineLight #6e8c5b, grass], vertexColors, side double, distance fade.
- Clouds: 3 InstancedMesh layers of merged icospheres, drift x at 0.10-0.16 m/s, wrap; emissive clay 0.25.
- Smoke/steam: instanced puffs (max 56), sources: stack rate 4.2 size 0.15 rise 0.42; vents rate 1.1 size 0.1 rise 0.22; jjimjilbang steam 1.6/0.1/0.3; toon shader lit from (-0.4,0.8,0.45).
- Boats: 2 sailboats orbit (ellipse r, x0.6 in z), bob 1 cm at 1.4 Hz, heel 0.12 rad +- 0.04; NYC ferry + Seattle ferry move (0.49 m/s sampled); Space Needle lift moves.
- Animals: tiger, husky, pigeons (flock), magpie, gull, rat, cobra = 7 `animal` slots; 46 group objects moved in 1 s.
- Water sparkles toggle (`sparkles`), foam rim in water shader.
- Ours: tree sway exists (World.tsx:147) but no grass instancing with colour jitter, no smoke/steam, clouds static-ish, 2 boats.

## 5. Colour (PIL, HSV, middle 76% of frame, same view r1 d0/d2/m2)
| | all S/V | greens % S | warm accents % S | pale V>0.7 S<0.18 % | V>0.92 % |
|---|---|---|---|---|---|
| his d2 | 0.33/0.61 | 7% S0.55 | 12% S0.74 | 9% | 8% |
| ours d2 | 0.37/0.58 | 13% S0.36 | **32% S0.51** | **1%** | **0%** |
| his phone | 0.29/0.55 | 9% S0.41 | 5% S0.72 | 4% | 4% |
| ours phone | 0.31/0.53 | 15% S0.31 | 18% S0.52 | 1% | 0% |
Ours lacks: (a) pale cream/white surfaces (his paving + clay walls are V0.95 S0.05), (b) saturated small accents (his S0.72 on 5-12% of pixels; ours spreads a muddy S0.5 terracotta over 18-32%), (c) saturated greens (his 0.41-0.55 vs our 0.31-0.36). Fix the palette: paving #e6dccb-ish lighter, walls clay #fbf7f0, cut terracotta area by half and push accents to S>0.7, greens to his grass/moss/pine values.

## 6. Building detail (his clinic, `his_building_d.jpg`)
- Each building glb 25-60 KB, 5-14k tris (clinic 5.5k, jjimjilbang 6.6k, down-cafe 13.7k, empire 13.2k, hero hall 65.6k).
- Detail list (clinic): rounded corner volume, 3 recessed window bands with frames and mullions, sill/cornice ledges between floors, roof parapet + rooftop box + AC unit, 2 vertical hanging signs + 1 horizontal sign band with real lettering, cross sign, door with glass + canopy, potted plants at the door, drainpipe. Signs = emissive palette swatches (glow).
- Ours (`ours_building_d.jpg`): box + flat windows with grey awnings, one balcony rail, no signs, no roof clutter, no sill ledges.

## 7. Street light design
See section 2. His: base plinth, tapered shaft, lantern box with cut openings, overhanging cap, finial; stone/dark metal colour + cream emissive core; ~1.1-1.3x hero height; collider r 0.07-0.24 m. Ours: box + pyramid cap. Crops `his_lantern_d.jpg`, `ours_lamp_d.jpg`.

## 8. Grass
His (`his_grass_d.jpg`): lawn strips edged by a raised stone kerb, filled with instanced 3-5-blade tufts (density 11/m2, 4 tints, scale jitter) swaying in the wind shader, plus a few flowers (`flowers` param). Ours (`ours_grass_d.jpg`): a few large tuft clumps in planters, single tint, no field of small tufts.

## 9. Bridge
His `bridges.glb`: 26.7k tris for all bridges, 34.5 m total length, 1.55 m tall, 62% slanted normals (fully bevelled), COLOR_0 std 0.22 AO. Stone arch deck with balustrade: posts every ~0.6-0.8 m with caps, top rail, plank/stone deck pattern, kerb stones at the ends (`his_bridge_d.jpg`). Ours (`ours_bridge_d.jpg`): arched deck of plain blocks, sparse bollards, no balustrade.

## 10. Place-name banner (SEOUL sign)
`sign-seoul.glb` 26 KB, 6.2k tris, **geometry lettering** (no texture: palette material + COLOR_0), size ~4.8 m wide x 1.7 m tall x 0.5 m deep (model 2 x 0.72 x 0.21 x scale 2.42), placed at x -17.4 on the island edge facing the camera, collider. Look: dark brown board, red posts with small roof caps, raised cream/gold letters "SEOUL" + Korean, small subline "WHERE I STARTED 1997-2006" (`his_banner_d.jpg`). Each city has one (sign-seattle 6.5k, sign-austin 9.3k, sign-nyc 7.7k tris). We have none.

## What to build first (ranked by visual impact per hour)
1. **Palette + exposure** (1 h, big): exposure 1.0, sun 2.5, fill 0.42; cream paving / white walls (get 5-9% of pixels to V>0.92); fewer, more saturated accents; greener greens.
2. **Bevelled jittered tiles with baked AO** (half day, big): see section 3 recipe.
3. **Emissive palette swatches** for windows/signs/neon (2 h, big "lights" read in daylight): emissiveMap = palette texture with only glow swatches lit.
4. **Instanced grass field + wind shader with customDepthMaterial** (half day, big "alive").
5. **Lamps (3 designs) + additive ground light pools** at dusk (half day, medium-big).
6. **Place-name banner per island** with geometry letters (2-3 h, medium).
7. **Building detail pass**: sign bands, rooftop AC/boxes, ledges, recessed frames, door plants (1 day, medium-big).
8. **Motion extras**: drifting instanced clouds, chimney/stall steam puffs, sailboat orbit with heel, more animals (half day, medium).
9. Bridge balustrade with posts every 0.7 m (2 h, medium).

## Not done / not checked
- What triggers his dusk (time, scroll or island) not found.
- Our paving source in island.py not read; tile size and gap are read from crops, not geometry.
- Phone crops are full views only (`*_phone.jpg`), not per element; other islands (Seattle/Austin/NYC) not shot.
- Per-building detail counted from one crop (clinic) only.
