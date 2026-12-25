## City, round 1 (26 Dec)

Render judged: t2.png

**Verdict.** Look: far (clean and soft, but a low-poly city kit, not a Little Creations diorama). Layout: close (dense and edge to edge on three sides, but the top quarter is empty sea).

**Signs.** All 8 are readable. Without signs, only HOME (cottage, garden, fence) passes. Fails:
- MY STUDIO: generic office tower.
- MY WORK: purple barrel roof, 80% hidden behind the studio.
- HOW I WORK: warehouse with a purple chimney, reads as a factory.
- TRAVEL: flat shed, no plane, runway or tower.
- MIMI'S POHA: lilac saucer, reads as a UFO or planetarium.
- ARCADE: domed rotunda, reads as an observatory or temple.
- SAY HELLO: columns read as a bank; the mailbox is tiny.

**Character.** Borderline, 3–4 seconds. He is about 40 px tall (under 4% of frame height), purple against a purple canopy, and only the white ring saves him.

**Composition.** The eye lands on the sign pile at upper centre: MY WORK, MY STUDIO and MIMI'S POHA sit stacked within about 200 px. The sea band is dead. The lower left and whole right side are the same two houses repeated. Five of eight landmarks are crammed into the top-centre third.

**Lighting and materials.** Pleasantly soft, but flat and plastic. Grey roads plus beige walls make about 60% of the frame concrete. Terracotta roofs are the loudest colour and beat the brand purple, which is a saturated periwinkle, not soft. Windows are harsh black squares. No tilt-shift.

**Generic or cheap.** Identical cubes, grey slab signs with grey text, flat untextured water, no props or street life.

**Top 8 fixes.**
1. Give each landmark one giant icon prop, 1.5× house height: plane and runway, steaming poha bowl on a striped stall, joystick and neon marquee, big envelope and red postbox, pencil or monitor on the studio.
2. Spread landmarks across the frame. Move MY WORK left to clear ground and TRAVEL to the bottom-left park with a 400 px runway.
3. Raise the camera or crop so sea is at most 8% of the frame, or fill it with a pier and lighthouse.
4. Make the character 2.5× bigger, give him a warm yellow top, a clear 120 px plaza and a floating marker.
5. Mute roofs to dusty peach, sage and cream; keep purple only for landmarks, softened to about #B9A8F0.
6. Make signs white rounded pills with dark text and a per-landmark colour dot, staggered so none overlap.
7. Replace grey ground with warm cream paving and 30% more green lots; make windows warm-lit glass.
8. Add 5–6 house variants and height variety, tilt-shift blur on the top and bottom 15%, and a warmer, lower sun.

**Centrepiece yet?** No. The single biggest move is fix 1: oversized iconic landmark buildings that read without signs.


## Tree, round 1 (26 Dec)

**Verdict: far.** It reads as a clean CG broccoli tree, not a photographed handmade model. Not calibrated against web references (no search run); judged from knowledge of Woodland Scenics-style trees.

- **Silhouette:** trunk too thick (about 7% of tree height; real armatures are 2–3%) and only 5–6 stubby limbs. No fine twigs. Canopy is 9–10 smooth balloons with closed outlines and almost no see-through gaps.
- **Flock:** granules are about 1% of tree height, three times too big, hard-edged and convex, so they read as gravel glued to spheres. Colour is nearly one green (mean #49553A); only a few lime specks. No fuzz or fibres.
- **Trunk:** even rope twist, uniform tan plastic, no paint, grain or wire feel. Root flare is the best part.
- **Lighting:** soft key from upper left, flat. Cast shadow is barely visible, contact shadow weak. No clipping (0% white, 0.03% black). Backdrop 201–225, foliage median 70, so canopy is about 1 stop under and muddy. Neutral-cool, no warmth.
- **Camera:** centred, fine. No visible depth of field, so no miniature scale cue. Noise clean (0.6), flock slightly denoise-soft.
- **Backdrop:** flat grey-white, no gradient or horizon; acceptable but lifeless.

**Top 8 fixes**
1. Rebuild armature: trunk base 2.5% of height tapering to 0.3%; 3 branching levels, 40–60 twig tips (Sapling Tree Gen or skin modifier), irregular twist of 5–7 wires.
2. Drop the blob meshes. Scatter flock on the twig tips as 25–35 irregular clumps (displaced icospheres, noise strength 0.4), with 20–30% open gaps showing twigs.
3. Granules 0.25–0.35% of tree height, 150–250k instances, 4–5 torn-sponge shapes (not spheres), random scale 0.5–1.5, full random rotation.
4. Colour per instance via Object Info Random into a ramp: #2F4A22, #4F6B2E, #6E8A3A, #93A651, 5% ochre #A89A4A. Darker inside clumps (AO multiply 0.6).
5. Flock shader: roughness 0.9, specular 0.2, subsurface 0.15 with radius tint #7FA040, plus a sparse fuzz hair system (0.05% length).
6. Trunk: matte grey-brown paint #6B5A4A, roughness 0.75, fine bump (noise scale 400, 0.1), dry-brush highlights #9A8A78 via Pointiness, glue blobs at joints.
7. Light: key area 1.2 m at 45° left and high, 600 W, 4500 K; fill 80 W, 6500 K; rim 250 W behind right. HDRI 0.3. AgX, Medium High Contrast, exposure +0.5.
8. Camera 85 mm, f/2.8 focused on the front canopy, slightly low angle; backdrop warm #EDE8E1 with vertical gradient; 512 samples, denoise with albedo and normal passes.

**Move to next element? No.** Redo trunk and flock (fixes 1–4) first.

## Tree, round 2 (26 Dec)

**Verdict: close, not matching.** Big step up from round 1, but it still reads as CG: bead flock, ribbon trunk, no shadow.

Calibrated against 3 real photos, seen small in the browser: Woodland Scenics TR1112 kit (Rails of Sheffield: clump foliage plus bare armatures), WS tree armatures pack (Blick), WS Fine-Leaf Foliage F1134 pack (Scale Model Scenery). Real foliage is ragged, lacy, dark blue-green mat with torn edges; armatures are dark grey with 10–20 forked tips each. No macro close-up was seen.

**Round 1 findings**
- Trunk thickness: fixed (about 2.5% of height).
- Twigs: partly (about 8 limbs, no fine tips).
- Balloon canopy: fixed (12+ clumps, real gaps).
- Granule size: partly (about 0.45%, target 0.3%). Shape: not fixed, still round beads.
- Colour mix: partly (hue only 69–82°, sat 0.45; no dark blue-green).
- Trunk material: not fixed.
- Dark canopy: partly (median 70 → 95; backdrop 229–244).
- Warmth and backdrop: fixed (#E9E4DF top to #F3F1EE floor, 0% clipped).
- Depth of field: added but misplaced.
- Shadow: not fixed.

**Detail**
- Silhouette: good, asymmetric, airy. Best part.
- Flock: spherical beads, yellow-green, uniform. Stray dots form a spray halo round every clump; real flock sheds far less. Fallen specks on the floor are a nice touch.
- Trunk: smooth tan plastic ribbons (#AE927B), flat strips, no wire roundness, paint or grain.
- Shadow: floor under trunk 236 vs 240 at 200 px away, under 2% darker. The tree floats.
- Focus: front centre clump sharpness 254 vs top clump 2184 and left 1534. The nearest clump is the blurriest; focus sits behind it.

**Top 6 fixes**
1. Shadow: key area size 0.4 m (not 1.2), world strength 0.2 or less, floor not a shadow-catcher washout. Target floor 200–210 beside trunk, 240 away.
2. Focus: focus empty on nearest clump, f/5.6, 85 mm. Whole canopy sharp, only backdrop soft.
3. Flock shape: 5 torn-foam chunks (icosphere subdiv 1, displace 0.5, per-axis scale 0.4–1.6), size 0.3% of height.
4. Halo: strays under 3% of instances, at most 1 granule off the clump surface.
5. Colour: 30% #2F4A22, 40% #4F6B2E, 20% #6E8A3A, 10% #93A651; saturation 0.35; AO multiply 0.6 inside clumps.
6. Trunk: 5–7 round wire strands (bevel depth 0.15% of height), paint #6B5A4A, roughness 0.75, noise bump scale 400 strength 0.1, Pointiness dry-brush #9A8A78; add 30+ twig tips.

**Move to next element? No.** One more round: fixes 1–3 and 6.

## Tree, round 3 (26 Dec)

**Verdict: close (upper end), not matching.** Grounding, focus and flock are now right; the rope trunk and fused canopy still say CG.

Calibrated against 2 real sets (Michael's Model Railways blog, about 420 px each): Woodland Scenics armatures, near-black grey-brown, matt, 10–20 forked tips; a medium close-up of a finished foliage tree, lacy, torn, sky through about a third of the crown, trunk almost black. Not a true macro: RMweb's close-up was blocked, so granule shape is judged at medium size only.

**Round 2 fixes**
- Shadow and grounding: fixed. Floor 190 right of the trunk vs 237 away (20% darker).
- Focus: fixed. Sharpness 1216–1589 across top, left, front, right.
- Flock shape: partly. No longer beads, but uniform small flakes, not torn chunks.
- Halo: partly. Strays 3.9% (target under 3%).
- Colour: partly. Dark greens are in, but saturation 0.27 (target 0.35), hue median 88°.
- Trunk and twigs: partly. Round strands now, but about 5 tips (target 30+).

**Regressions**
- Denser canopy: confirmed. Open gaps 9% of the outline (7–12% by method); real is 25–35%.
- Shadow: confirmed. Flat 189–196 with no dapple, no darker contact at the base, runs x 388→1199 and is cut by the right edge (14 px).

**Trunk:** reads as rope, a regular 2–3 strand helix. Colour #7E654F is mid brown and twice too light. No dry-brush visible. Width 2.0% of height is right.

**Dark or cool?** Not too dark (median 91, as round 2). Slightly grey and cool against the warm backdrop.

**Composition:** move the light, do not pull back (texture would shrink).

**Top 5 fixes**
1. Canopy: remove 25% of clumps, clump radius ×0.8; target 20–25% gaps, 10+ branch segments showing through.
2. Trunk: base #3E3833, roughness 0.85; 7–9 strands, twist pitch varying 1.5–4× trunk diameter; noise bump scale 250, strength 0.25; Pointiness dry-brush #8A7F72 at 0.35.
3. Light: key elevation 55–60°, rotated so the shadow falls about 35° back-right and ends 60+ px inside the frame; floor at the base 150–170.
4. Colour: saturation ×1.3, hue to 80°, 10% of granules #93A651. Value unchanged.
5. Twig tips 30+, 0.3% of height thick, poking 1–3% beyond clumps; strays under 3%.

**Do not change:** silhouette, backdrop, focus and f-stop, granule size, floor specks, shadow density, trunk thickness.

**Move to next element? No.** One short round away: trunk, gaps and shadow framing.

## Tree, round 4 (26 Dec)

**Verdict: close, not matching. Closeness 58%.**

Calibrated on 2 real photos: Michael's Model Railways finished foliage tree (504×800) and World of Railways wire-armature tree (900×521). Real foliage is a wispy fibre mat draped along branches; real wire trunks are coated until the twist disappears. RMweb blocked by a bot check (not bypassed); no true macro seen.

| Sub-score | Wt | /100 | Why |
|---|---|---|---|
| Silhouette, structure | 15 | 72 | Asymmetric and airy; limbs are bare sticks with end clumps |
| Canopy airiness, clump form | 15 | 55 | Gaps fine, but 10 separate balls |
| Flock granule, texture | 20 | 50 | Uniform leaf flakes, no fibre net, no torn chunks |
| Foliage colour | 10 | 72 | Hue right, under-saturated vs real |
| Trunk, twigs | 20 | 45 | Regular cable helix; twigs are straight pins |
| Lighting, grounding | 15 | 62 | Grounded and framed; flat shadow, smudge at base |
| Camera, focus, backdrop | 5 | 75 | Sharp, clean; too noiseless (sd 0.45) |
| **Total** | | **58** | |

Estimated from text: round 1 ≈ 25%, round 2 ≈ 41%, round 3 ≈ 49%.

**Round 3 fixes**
- Canopy gaps: fixed by number, 17–25% by method (was 9%); gaps sit between clumps, not inside them.
- Trunk: partly. #4E443D (was #7E654F, target #3E3833); still a regular 4-strand helix.
- Light and framing: partly. Shadow ends 64 px inside frame; floor beside base 193 (target 150–170).
- Colour: fixed. Hue 80°, saturation 0.36.
- Twig tips: partly. About 25, strays 0.9%, but straight needles.

**Builder's doubts**
- Twisted cable: confirmed.
- Pom-poms: confirmed.
- Uniform crumbs: confirmed (flakes, not beads).
- Contact smudge: confirmed (97 under base vs 193 beside).
- Weak dapple: confirmed (shadow interior sd 3.3).
- Cool green: rejected; it is under-saturated (real about 0.5).

**Open mistakes**
1. Cable trunk. Voxel-remesh the strand bundle (0.15% of height), smooth 0.5, so twists become shallow ridges; pitch random 2–6× diameter; base #3E3833.
2. Pin twigs. Replace with curved tips forking 2–3 times, 2–4% long, poking 1.5% at most.
3. Pom-pom clumps. Scatter on flattened meshes (Z 0.45, displace 0.5) bridging branches; 5–6 masses with holes inside.
4. No fibre net. Add 3–5k kinked hair curves, 1–2% long, 0.03% thick, #5A5A32; 30–60 protruding past edges.
5. Uniform granules. Scale 0.4–2.0; 15% fused in clusters of 3–5.
6. Contact smudge. Delete the dark disc; target 150–170 fading over 15 px.
7. Flat shadow. Key size 0.4 → 0.15 m; interior sd 10+.
8. Colour. Saturation 0.42; 8% #A3A852; translucency 0.1.
9. Too clean. Film grain to sd 1.2.

**One more round? Yes.** Fixes 1–4 could reach about 70%. Past 80% needs a true macro reference and fibre-mat foliage.

## Tree, round 5, final (26 Dec)

**Verdict: close, not matching. Closeness 63% (round 4: 58%).**

Calibrated on 2 real photos from agentlemanlysport.com "Miniature wire trees": finished wire tree (2207×1662) and its raw wire bundle (2000×1506). Real trunk is coated until no twist shows, 4–6% of height wide, with a flared root foot. No new flocked macro found; foliage standard carried from round 4.

| Sub-score | Wt | /100 | Why |
|---|---|---|---|
| Silhouette, structure | 15 | 74 | Leaning and asymmetric; trunk a long thin pole |
| Canopy airiness, clump form | 15 | 68 | Balls merged into draped masses; hull 49% open, 30% inside masses |
| Flock granule, texture | 20 | 52 | Uniform leaf cards, no fibre net |
| Foliage colour | 10 | 80 | Hue 83°, saturation 0.42, yellow flecks |
| Trunk, twigs | 20 | 50 | #3D3731 on target, twigs curved; helix regular (40 px period), wire roots |
| Lighting, grounding | 15 | 58 | Dapple sd 10.2, shadow in frame; pale and no contact |
| Camera, focus, backdrop | 5 | 82 | Noise sd 1.3, clean |
| **Total** | | **63** | |

**Round 4 mistakes**
1. Cable trunk: partly (colour only).
2. Pin twigs: fixed.
3. Pom-poms: fixed.
4. Fibre net: not.
5. Uniform granules: not.
6. Contact smudge: worse; now no contact at all.
7. Flat shadow: partly; dappled but pale.
8. Colour: fixed.
9. Too clean: fixed.

**Regressions**
- Base floats: confirmed (233 under, 236 beside, 237 far; target 150–170).
- Two wire roots: confirmed.
- Pale shadow: confirmed (207 vs 237, 13% darker; real 25–35%).
- Fibres barely visible: confirmed, none read.
- Regular spiral: confirmed.
- Foliage reads as small real leaves on a real sapling, not flock. Better from far (finer, natural). Worse close up: real leaves on a wire-cable trunk is a mixed identity. Keep the leaves, fix the trunk.

**Final open mistakes (carry to assembly)**
1. Floating base. Sink trunk 0.5% of height into the floor; halve world/fill strength until floor at the base is 150–170, fading over 15 px.
2. Trunk too thin (22 px, 2.2% of height). Radius ×2 with taper; 4–5 roots flaring to 2.5× trunk width, spread 3% of height.
3. Regular helix. Voxel-remesh the bundle, smooth 0.5, random pitch 2–6× diameter, noise displace for bark.
4. Pale shadow. Key size 0.15 m, fill down until the shadow is 170–185.
5. Sparse crown (49% open). Density +30%, darker inner mass.
6. Uniform leaves. Scale 0.4–2.0, 15% fused clusters; 3–5k kinked hair fibres.
7. Bare lower limbs with knob ends. Add tip clumps or delete.

**Good enough for a town seen from far? Yes**, once 1, 2 and 5 are fixed: at 60–120 px the trunk is 1–3 px and breaks up, the missing contact makes trees look pasted on, and the crown thins to a haze; 3, 6 and 7 will not show.

## House, round 1 (26 Dec)

**Closeness: 42%. Verdict: far.** Reads as a clean CG toy house, not a photographed card model.

**Calibration (thin):** two web searches returned text only. One real photo viewed: built Metcalfe card cottage (World of Railways), 900×675. It shows white card core at every corner, visible butt joints, dead-matt paper, a tight dark contact line. Wikimedia search gave nothing; the rest is from prior knowledge.

| Area | Score | Why |
|---|---|---|
| Form, proportions /15 | 9 | Believable but bare: no door frame, lintels, gutters |
| Walls, edges /20 | 6 | Local SD 1.5 vs floor 1.3: no texture at all |
| Roof, tiles /15 | 9 | Real tiles, good colour spread (SD 22); too regular, flat ridge |
| Windows, door /15 | 6 | No glazing read; one pane hollow; door is a flat sticker |
| Imperfections /10 | 2 | None: no core, glue, gaps, warp |
| Lighting, grounding /20 | 7 | Flat, object floats |
| Camera, backdrop /5 | 3 | Good angle and sweep; no depth of field |

**Measured:** floor beside plate 238 vs far floor 239 (zero contact darkening). Cast shadow 191–200 (16–20% down). Clipped 0%. Lit wall 210 vs gable 190 = 1.11:1. Door (202,193,212) vs #B9A8F0 (185,168,240): chroma 19 vs 72. Windows 117, 126, 135, 109, 130; upper-left top-right pane 224, brighter than the wall.

**Builder's doubts:** all eight confirmed. Tiles: colour is fine, shape and placement are too uniform.

**Open mistakes**
1. Flat light, floating. Key size ×0.4, energy ×1.6; fill and world ×0.45. Targets: wall ratio 1.5–1.7, shadow core 150–165, floor within 10 px of plate 205–215. Check plate touches floor and floor is not a shadow catcher.
2. Plastic walls. Fibre noise bump scale ~500, strength 0.12; roughness 0.88 ±0.05; ±3% low-frequency value drift. Target local SD 3–4.
3. Hollow pane. Close the interior with dark card #6B5A4C; acetate on every pane (roughness 0.05, 0.2 mm warp) with one soft highlight.
4. Door washed out. Base colour ~#A48EE8 so it renders #B9A8F0; recess 0.8 mm, frame 0.6 mm proud, panels scored 0.15 mm.
5. Perfect edges. Bevel 0.05–0.08 mm; white core strip #F4F1EA 1–1.5 mm at corners and reveals; 0.1–0.2 mm joint gaps; 0.2 mm panel bow.
6. Tiles. Rotation ±2.5°, lift ±0.15 mm, row wave ±0.3 mm, 3% chipped; folded ridge strip replacing the flat squares.
7. No making marks. Glue bead at wall foot (0.3 mm, roughness 0.2, 30% of length); greyboard texture and layered edge on the plate.
8. Camera. f/8, focus on the door, slight softness at the rear.

**Already right, keep:** individual tiles with thickness and colour spread; eave shadow on the front wall; zero clipping; cream, terracotta, taupe palette; backdrop tone; camera angle; sills and step.

**Design:** pleasant but generic, a Monopoly house; it needs one signature detail (bay window, lilac shutters, house number, planter) to feel charming and premium.

Not checked: house.py light values (fixes are relative); only one real reference photo.


## Diorama house, round 1 (26 Dec)

**Closeness: 48% — FAR.** Cute and clean, but it reads as a tidy CG toy, not a premium miniature.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 9.5 | Good proportions and roof; plate is three flat quadrants, one empty |
| Materials | 20 | 9 | Wall texture SD 1.2 vs 4–13 in refs; tiles and gravel good |
| Glow, glass | 20 | 8 | Windows L171–204 vs walls 172 = ratio 1.0–1.18 (user_11: 1.7–1.9) |
| Props, vegetation | 15 | 6.5 | 7 props; faceted leaves, octagon stones |
| Light, shadow | 15 | 8 | Both walls equal (171 vs 174), so no form; contact line weak |
| Edges | 5 | 2.5 | Plate bevel fine, house corners razor sharp |
| Camera, backdrop, grade | 10 | 4.5 | Muddy grey-taupe 125→161 vs user_10 195→201; p5/p95 96/182 vs 64/223 |

Other numbers: clipping 0.05% (fine). Floor shadow 97 vs floor 158 (0.62; user_10 0.49). Contact line 0.62–0.78 of floor (user_10 0.35). Roof sat 49%, L126 (user_06 58%, L165). Door renders #B8ADE2; shutters #A99BB0 (12% sat, grey).

**Builder's doubts:** windows no brighter than walls CONFIRMED; little warm spill CONFIRMED (user_10 floor spill is 18% sat vs 3% base); smooth plaster/plate/pavers CONFIRMED; flat-triangle leaves, low-poly topiary CONFIRMED; no glass reflection CONFIRMED; too few props, empty corner CONFIRMED; sharp silhouette CONFIRMED for house, REJECTED for plate; door off purple REJECTED (close), but shutters are clearly off.

**Open mistakes**
1. Flat, dim lighting. Sun ×1.5 at 5200 K, rotated ~35° so the right wall falls in shade; world/fill ×0.5. Target lit wall L 210–220, shaded wall 145–155.
2. Glow does not win. Interior emission ×3 at 2700 K (#FFB46B); target window/shaded-wall ratio ≥1.35, window sat ≥45%. Add 2 warm area lights just outside the sliders (≈15% of interior power) for spill on deck and lawn; lanterns ×2.
3. Backdrop muddy. Pale cool #C9CDD2, lit floor L 200–210, gradient under 10 levels; AgX Medium High Contrast to reach p5 ≈65, p95 ≈220.
4. CG-smooth surfaces. Plaster: noise bump scale 350, strength 0.15, roughness 0.85 ±0.06, 3% value drift (target SD 4–6). Plate: concrete bump 0.2 plus pores. Pavers: 1.5 mm bevel, dark joints #8E8478, ±4% value per slab.
5. Vegetation. Curved alpha-card leaves, 400–600 per shrub, 1,500+ on the topiary, hue ±8%, translucency 0.3. Stones: 24+ sides, displaced 0.1, bevelled.
6. Dead glass. IOR 1.45, roughness 0.02; one large softbox to give a single diagonal highlight on each slider; upper rooms need a curtain, shelf, lamp.
7. Sparse props. Add 8–10: tree on the empty corner (one hero, user_10 style), wall vine, bicycle or mailbox, 3 pots, house number, rocks, hose, doormat.
8. Edges and grounding. Bevel 1–1.5 mm on walls, sills, chimney; AO distance 0.2 or a tighter key to get the plate contact line to ≤0.45 of floor.
9. Brand colour. Shutters to the door's material; base ~#A994F0 so both render #B9A8F0. Roof brighter: #D9825C.

**Keep, do not change:** roof tile build and colour variation, house proportions, awning and door, gravel, grass, deck, lanterns, plate bevel, camera angle, zero clipping.

**Biggest single lever:** fix 1+2 together — one lit wall, one shaded wall, and windows clearly brighter and warmer than the shade.

Not checked: scene file light values (fixes are relative); region boxes hand-placed, ±5 levels.

## Diorama house, round 2 (26 Dec)

**Closeness: 57% — still FAR (+9).** Form and backdrop fixed, but three fixes overshot: speckled plaster, candy deck, a tree parked on the facade.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 10 | Plate full; hero tree hides the right wall |
| Materials | 20 | 10 | Plaster high-pass SD 12–16 (target 4–6); deck sat 78–86% |
| Glow, glass | 20 | 10 | Window/shaded wall 1.10–1.16 (target 1.35); slider highlight added |
| Props, vegetation | 15 | 8 | Count fine; tree and topiary read as toys |
| Light, shadow | 15 | 9.5 | Walls 190 vs 157; contact 0.33; shadow hard, blue |
| Edges | 5 | 3 | No visible change |
| Camera, backdrop, grade | 10 | 6.5 | Backdrop L203 on target but dead flat; p5/p95 79/211 (user_10 69/226) |

**Round 1 mistakes:** 1 partly (lit 190, want 215). 2 partly (sat 41–57% ok; ratio, spill not). 3 fixed. 4 worse (smooth → speckle). 5, 6 partly. 7 fixed in count. 8 contact fixed, bevels unverified. 9 fixed (door, shutters both #B8AEFB).

**New doubts**
- (a) CONFIRMED: crown covers the right wall's upper windows and slider top; one confetti ball on a pole.
- (b) PARTLY: bluer (sat 26% vs user_10 18%). Darkness REJECTED: 0.43 of floor vs user_10 0.45, whose shadow also leaves the frame. Real fault: hard edge (24 px) and tree silhouette.
- (c) CONFIRMED: grain survives 4× downsampling (SD 10–16).
- (d) Deck CONFIRMED (user_10 50%, L152 vs 122). Roof REJECTED (50% vs user_06 57%). Grass REJECTED (26–39%); it is too pale (L186 vs user_11 105). Shutters REJECTED by number; loud because flat.
- (e) CONFIRMED: hue 23–27° vs 29–38°; floor spill 0 (user_10 9% sat vs 4%).
- (f) CONFIRMED: crisp shadows, flat neutral backdrop, no warm bounce.

**Open mistakes**
1. Hard cool key. Sun angle 8–10°, 4300 K, lit wall L215; world fill +30%, #D8DADF; shadow 0.55–0.6 of floor, sat ≤12%.
2. Glow. Emission #FFB45E ×1.6; GF windows L≥215; warm area lights outside sliders until deck/gravel gain 10 sat points.
3. Tree. Move to back-right gravel corner, no window overlap; curved trunk, 3–4 limbs; 3–4 crown clusters; petals ⅓ size, ×3 count, sat 20%.
4. Plaster. Noise scale ×4, bump ÷3, value drift ≤3%.
5. Deck base #B98A5E; render sat ≤52%, L≈150.
6. Grass L130–140, sat 45%; remove brown blotch; lanterns ÷2 at 2700 K (pool is yellow-green).
7. Topiary (L50, sat 94%) → #5E8A3A, leaf cards.
8. Backdrop gradient 195→210 plus warm spill.
9. Shutters: slat shading, ±5% value.

**Keep:** roof, proportions, camera, backdrop value, contact slot, door/shutter hue, gravel, bench, planters, lantern design, clipping (0.05%).

**Biggest single lever:** a large, soft, warm sun, so shadows go pale and golden windows can win.

**Lesson:** change a measured parameter at most 2–3× per round and re-measure the patch before the full render; no hero prop may overlap a window from camera.

Not checked: scene file values; boxes hand-placed, ±5 levels.

## Diorama house, round 3 (26 Dec)

**Closeness: 65% — still FAR (+8).** Light, plaster, deck and grass are fixed; the picture has turned into a milky beige wash with toy vegetation.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 11 | Right wall readable again; tree small, paved corner blank |
| Materials | 20 | 13 | Plaster high-pass SD 4.4–6.0 (4× SD 2.7–3.4); deck #C78F5C sat 53%; paving has hard dark grout |
| Glow, glass | 20 | 12.5 | Hue 32–34°, sat 40%; mean ratio 1.12–1.19 (p90 1.43); upper-right window L129 |
| Props, vegetation | 15 | 9 | Topiary L60 sat 92%, hedges sat 81%; blossom is pink fuzz |
| Light, shadow | 15 | 11.5 | Walls 209 vs 162; shadow 0.59 of floor, sat 10%, edge ~90 px (was 24) |
| Edges | 5 | 3 | Not verifiable at this size |
| Camera, backdrop, grade | 10 | 5.5 | WORSE: backdrop flat (SD 0.5); lit wall 209 = backdrop 203; p5/p95 97/214 (user_10 68/226) |

**Round 2 mistakes:** 1 fixed. 2 partly. 3 partly. 4 fixed. 5 fixed. 6 fixed (L135, sat 49%). 7 not. 8 worse. 9 partly (slats, SD 10–12).

**Questions**
- (a) Well placed, no window overlap, curved trunk. Too small (crown ~250 px; user_10 ~500), fuzzy with no branches showing, squeezed onto the bench and over the plate edge; its shadow is a pink smear.
- (b) Right. Fine plaster, not pepper. Colour too beige (sat 19%; user_10 2–7%).
- (c) Barely: deck within 40 px of the slider is +10% L, sat +2 points. Lantern pools read; slider spill does not.
- (d) Yes, about 12% of the plate is bare grid.
- (e) No longer flat; still pasted, no cast shadow or gap.
- (f) Softer and warmer, not premium. Biggest gap: no tonal or colour contrast. Wall, plate, paving, gravel, backdrop all hue 24–30°.
- Backdrop: beige #D2C9C3 is a tie with cool #C9CDD2 against user_10, which runs #BCC3C9 top to #D2CDCC bottom. The fault is flatness.

**Open mistakes**
1. Beige wash. Backdrop gradient #BCC3C9 → #D4CECA; wall base #E6DED4 (sat ≤10%); contrast look until p5 ≈ 70, p95 ≈ 225.
2. Toy greens. Topiary, hedges, ivy → #5E8A3A (sat ≤60%, L110–125), translucency 0.3, ±8% leaf value, leaves ½ size.
3. Tree. Scale ×1.5, 0.3 m in from the edge, 5–6 clusters with branch tips visible, 2–3 px petals, thinner rim.
4. Glow. Emission ×1.3 (ground-floor glass mean L ≥210); upper-right interior to L170; 3000 K area light outside each slider until deck +20% L.
5. Paved corner. Move bench plus a table or two pots there; grout half width, 10% darker than tile; ±3% tile value.
6. Shutters, door. 1.5 cm offset and hinge gap for a contact shadow; sat 22%; shutters 5% darker than door.
7. Roof hue 16° → 20° (#E8956A).
8. Edges. 1.5% bevels on plate, planks, frames; check in a 2× crop.

**Keep:** sun softness and shadow depth, plaster grain, deck, grass, window hue, interiors, roof form, camera, lanterns, gravel, clipping (0.22%).

**Biggest single lever:** cool-to-warm backdrop gradient plus near-neutral walls and a contrast grade.

**Lesson:** when warming the light, hold backdrop and wall saturation; check p5/p95 and wall-versus-backdrop value before rendering.

**Ceiling in two rounds:** 74–76%. Past 80% needs asset-quality vegetation (real branches and leaves), micro-detail on wood, tile and pebbles, and a 2× render for edges.

Not checked: scene file values; boxes hand-placed, ±5 levels; bevels.

## Diorama house, round 4 (26 Dec)

**Closeness: 73% (+8).** Grade, backdrop and shadow now match user_10; tree, roof and three overshoots hold it back.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 12 | Corner composed; tree thin; roof dominates |
| Materials | 20 | 13 | Shaded plaster SD 7.3 (4x 3.3), lit 4.2; deck bleached |
| Glow, glass | 20 | 14.5 | Sliders L195-203 (p90 237-246) vs shaded wall 166 = 1.22 (p90 1.48); hue 32-37; sat 30-35%; upper-right L177 |
| Props, vegetation | 15 | 9 | Greens pale olive; tree spiky |
| Light, shadow | 15 | 13 | Walls 228 vs 166 (sat 8-15%); floor shadow 98/206 = 0.48, hue 212, sat 28% (user_10: 0.48, 212, 20%) |
| Edges | 5 | 3.5 | Plate bevel reads |
| Camera, backdrop, grade | 10 | 8 | Backdrop #BDC4CA to #D5CFCA (user_10 #BCC3C9 to #CAC8C9); lit wall +25 over backdrop; p5/p95 81/227 (68/226) |

**Builder claims:** shadow 0.48, blue: confirmed, equals user_10, not a fault. Clip 1.14% confirmed: 1.03% glass, roof 0.01%. Plaster 7.3 confirmed.

**Round 3 mistakes:** 1 fixed. 2 partly (overshot). 3 partly. 4 partly (clips). 5 fixed. 6 not (sat 29-32%). 7 not (hue 18, sat 62%, L141; user_06 22, 57%, L166). 8 partly.

**Regressions:** plaster pepper 6.0 to 7.3; clipping 0.22 to 1.14%; deck near slider L199 vs far L133 (bleached); grass hue 61, sat 33%.

**Questions**
- (a) No. Crown 242 px = 0.23 of plate width, 0.36 of house height (user_10 0.41, ~0.75). Spiky tips; trunk L59 sat 21% (user_10 L78, 46%); leans out.
- (b) Crisp, not over-contrasty. Harshness is local: pepper, glass clip.
- (c) Composed; props slightly small.
- (d) Nothing floating seen. Ivy still a pasted strip.

**Open mistakes** (MUST = final round)
1. MUST Tree: crown x1.7 (420 px or more), 8-10 overlapping clusters, tips 5% past petals at most, trunk #6B5238, lean 8 degrees at most, 0.4 m inward.
2. MUST Roof: hue 22, sat 50%, L165 (#E8A07A), 6% per-tile value variation.
3. MUST Shaded plaster: bump and colour noise x0.6 until high-pass SD is 5 or less.
4. Glass: slider emission x0.85, colour #FFC98A; clip under 0.3%.
5. Greens: topiary and hedges #5E8A3A, leaf value +-8% (no white tips); grass hue 80, sat 45%, L135.
6. Deck spill: slider area light x0.6.
7. Door and shutters sat 22%; ivy edge width +-40%.

**Keep:** backdrop, grade, sun, shadow, upper windows, lanterns, bench corner, roof form, camera, plate.

**Biggest single lever:** the tree.

**Lesson:** when correcting a measured fault, move half the gap and re-measure; greens, glass and deck spill all overshot.

**Reuse as-is:** plate yes. Plaster no (after fix 3). Roof tiles: form yes, colour no. Glass and glow rig no (after fix 4). Lights yes. Backdrop yes. Camera yes.

Not checked: scene values, bevels, shutter contact.

## Diorama house, round 5, final (26 Dec)

**Closeness: 77% (+4).** House, roof and plaster now sit in the reference family; the tree is big enough but badly shaded and too close.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 12.5 | Tree balances roof; crown hides eave corner |
| Materials | 20 | 15 | Roof hue 21, sat 53%, L166 (user_06 21, 59%, 168); shaded plaster SD 4.3 (4x 2.3), lit 2.6 (4x 1.7; user_10 3.7/3.5, slightly sterile); deck sat 60-100% |
| Glow, glass | 20 | 15 | Sliders L178/156 (p90 231/224) vs shaded wall 159 = 1.12/0.98 (r4 1.22); hue 32-36; upper side windows p90 250-253 |
| Props, vegetation | 15 | 10 | Grass hue 80, sat 50%, L136; hedges #64873E; tree two-tone, cone trunk |
| Light, shadow | 15 | 13 | Walls 231 vs 159; floor shadow 0.45, hue 212, sat 28%; shaded wall warm tan (sat 17%; user_10 4%) |
| Edges | 5 | 3.5 | Unchanged |
| Camera, backdrop, grade | 10 | 8 | #BDC5CA to #D4CECA; p5/p95 83/226 (69/226) |

**Measures:** Clip: luminance 245+ 0.18% (upper side windows, lantern cores); any channel 252+ 0.98% (glass, shutter blue); builder's 0.5% sits between. Blossom, strict pink mask: L122, sat 28% (user_10 L151, 17%), 41% of pixels under L120 (19%); broad mask L168 vs 167. Crescent cells L74-97 vs top 135-149, mauve #9A7477. Trunk #66462B. Crown 505 px = 0.49 plate width, 0.75 house height. Deck near slider 117, far 127 (+51% not reproduced); under tree L50-65, sat 80%. Topiary pale pixels 17% (hedge 9%), ivy 53%.

**Round 4 mistakes:** 1 partly. 2 fixed (tile variation unverified). 3 fixed. 4 partly. 5 partly (topiary, ivy). 6 fixed, but orange. 7 not (door sat 32%, shutters 27%; ivy strip).

**Regressions:** glow ratio 1.22 to 1.12/0.98; dark crescent; eave corner hidden; deck saturation.

**Questions**
- (a) No glass covered, but the left lobe covers the eave corner and rings the upper-right window on three sides. Size right, too close.
- (b) A tree at thumbnail; close up, a pink cloud on a smooth cone, no limbs.
- (c) Partly.
- (d) None seen. Crown overhangs plate 75 px (fine).

**Final open mistakes** (S = visible at 250 px, C = close-up only)
1. S Crown shading: petals Translucent mix 0.4, #F4D3D6; tree-only fill from right at 0.25 sun; crescent L120+.
2. S Placement: tree 0.4 m outward; 0.15 m clear of eave.
3. S Glow: side slider emission x1.25 (target 1.25x wall); upper side windows x0.85.
4. S Door, shutters #B9B2DC (sat 22%).
5. S Shaded wall: cool fill +20% until sat under 8%.
6. C Trunk: 3-4 limbs 0.06-0.1 m into crown, bark bump 0.3, halve base flare.
7. C Deck sat x0.7 (#A26A40); deck shadow L90+.
8. C Topiary, ivy: ramp top stop #8FB05A; ivy edge +-40%.
9. C Lit plaster: 0.8 m noise, +-2% value.

**Reuse:** plate yes. Plaster yes. Roof tiles: form yes, colour yes. Glass and glow rig yes (check each window's p90). Lights yes. Backdrop yes. Camera and grade yes. Planters/hedges yes. Grass yes. Gravel yes. Deck wood no. Lanterns yes. Bench yes. Blossom tree no.

**Lesson:** size and placement are separate fixes: after scaling any prop, check its clearance from the final camera and measure it with two masks.

**Show the client:** yes, as proof of the house, light and grade, with the tree named as unfinished.

Not checked: tile variation, 3D contact, scene values.

## Starbucks shop, round 1 (26 Dec)

**Closeness: 70%** (house 77%). Verdict: **close**, lower end.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 10.5 | user_04 massing right; emblem a blob |
| Materials | 20 | 12 | roof flat green, wood washed |
| Glow, glass | 20 | 16 | matches user_03; best part |
| Props, vegetation | 15 | 9 | lollipop tree, peg people |
| Light, grounding | 15 | 10.5 | shaded faces crush; shadow heavy, blue |
| Edges | 5 | 4 | clean |
| Camera, grade | 10 | 7.5 | house rig, darker toe |

**Measured** (L mean/p90)
- Wood lit 170/183, shaded 61/66: ratio 2.8. Roof lit 88/108, green wall 26/30: 3.4. user_04's wall is also 25, but in a dark image (p95 154); here it is a hole.
- Roof L88, sat 31%, hue 139 vs user_04 L129, 7%, 170. Share 12.0% vs 7.9%.
- Glass p90 222/215 (user_03 230/224), hue 33/31 (31/32), clipped 16%/4% (27%/13%).
- Paving 195,171,150, sat 11-23%; user_04 92,87,84 grey; user_03 201,159,122, sat 39%.
- Wood sat 38% vs user_04 63-73%, user_10 50%.
- p5/p95 48/211 vs user_10 68/226. Backdrop shadow 208 to 98 (2.1), sat 29% blue.
- Backdrop 195 top, 208 bottom (user_10 194/201). Parasol 187,177,248 vs 185,168,240; blue clips.

**Questions**
- (a) Emblem crude, not a siren. Lettering legible only at full size, white on glowing glass.
- (b) Counter, lamps, tables read. Barista not confirmed. People are dark pegs.
- (c) Yes: 1.5x user_04's share, 4.5x its saturation.
- (d) Lollipop.
- (e) Below user_03 (2 people vs 9). Standing person seems to meet the ramp rail; nothing cut off.
- (f) Same plate, backdrop, light; contrast harsher.

**Open mistakes** (first 4 = next round)
1. Emblem: real-logo image decal on a 0.9 m disc, emission 0.3.
2. Roof: #6F8478 (sat 12%), roughness 0.45, ribs 0.03 m, noise +-4% value.
3. Shade fill: cool area light from right at 0.3 sun; green wall L55+, shaded wood L90, p5 65.
4. Tree: final-tree crown, 5-7 clumps, trunk 0.12 m.
5. People: 4-5 at 1.7 m with heads, arms, light clothes; one barista.
6. Lettering: on a dark green fascia 0.45 m high, letters 0.3 m, emission 1.5.
7. Wood: saturation x1.4 (#B9713F), grain bump 0.2.
8. Shadow: sun size 6 to 10 degrees, L130+, sat under 15%; parasol 16 segments.

**Keep:** glass and glow rig, interior, plate, paving, planters, lantern, bench, A-board, backdrop, camera.

**Biggest lever:** shade fill (3).

**Lesson:** dark brand colours need their own fill; a rig tuned on white plaster crushes them.

Not checked: barista, 3D contact, close-up texture (no zoom).

## Starbucks shop, round 2 (26 Dec)

**Closeness: 75%** (round 1: 70%; house 77%). Verdict: **close**.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 11.5 | fascia lettering, pylon good; emblem not the siren |
| Materials | 20 | 13.5 | roof right; wood washed or candy |
| Glow, glass | 20 | 15.5 | hue right; clips more, opaque streaks |
| Props, vegetation | 15 | 11 | people read; topiary tree |
| Light, grounding | 15 | 11.5 | shade readable; pylon shadow smears roof |
| Edges | 5 | 4 | clean |
| Camera, grade | 10 | 8 | toe fixed; all peach |

**Measured** (L mean/p90)
- Green wall 68/83, shaded wood 99/108.
- Roof lit L137-141, sat 11-14%, hue 139; user_04 L138, 13%, hue 160-168. Share 8.6% vs 7.2%.
- Pylon shadow on roof: 70/103, sat 27% teal; 18% of roof under L97.
- Glass p90 left to right 164, 234, 219, 239, 218; side 210, 231. Hue 29-33. Clip 0/11/20/46/27% (user_03 28/15%).
- p5/p95 65/212 (user_10 69/226). Backdrop shadow 208 to 102, sat 15%; ends 195/210.
- Wood sat: lit 43%, shaded 53%, by door 78%; user_04 64-71%.
- Paving 225,193,174. Tree 78,117,68, sat 47% (user_10 35%). Parasol clips 54%.

**Round 1 mistakes:** emblem partly; roof fixed; shade fill fixed; tree partly; people partly; lettering fixed; wood not (door side worse); shadow partly (depth and parasol not).

**Regressions:** roof shadow band; pane clip 46%; candy wood.

**Questions**
- (a) Neat, but at 80 px a striped jellyfish with a crown. Side emblem mush.
- (b) Yes: 3 outside, barista + 1 customer inside (user_03: 9). Inside tables empty.
- (c) Topiary: 5 equal balls. Trunk width fine; pale.
- (d) Reads; seems to drift from band top (S) to bottom (EE).
- (e) Right; slightly yellow. (f) Readable, single-lit, slightly flat. (g) None seen.

**Open mistakes** (first 4 = next round)
1. Emblem: logo decal, or rebuild: 0.20 m face with eyes, nose, mouth; 3-point crown, 0.07 m star; two thick wavy locks per side; two tails raised at 10 and 2 o'clock, fins outward. Roughness 0.6. Side disc 0.75 m.
2. Roof shadow: rotate sun azimuth 20-30 degrees; under 6% of roof below L100.
3. Wood, interior: base #B06A3A, lit sat 55-60%, L155; interior light #FFD9B0, -20%; door-side sat under 60%, pane clip under 28%.
4. Tree: 7 uneven clumps 0.5-1.1 m in one 2.8 m canopy, 5 m tall; bent trunk #6B5446; leaves 95,125,70.
5. Glass streaks: opacity 15%.
6. Parasol: 24 segments, smooth, #B7ABE6.
7. Lettering: parallel to fascia, 60% of band, emission 1.0.
8. Backdrop shadow L130+ (sun angle 14 degrees); 3 more people, 2 seated inside.

**Keep:** round 1 list plus roof, shade fill, green wall, barista, tree pit, pylon.

**Biggest lever:** emblem (1).

**Lesson:** judge a brand mark at render size; if the 80 px silhouette is not the logo, use a decal.

Not checked: round 1 image, 3D contact.

## Starbucks shop, round 3 (26 Dec)

**Closeness: 78%** (round 2: 75%; house 77%). Verdict: **close**; gains are materials, not design.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 11.5 | emblem still not the siren; sign left the building |
| Materials | 20 | 15 | wood and roof now right |
| Glow, glass | 20 | 16 | clip down; streaks opaque, pane 1 dim |
| Props, vegetation | 15 | 12 | 7 people read; tree a bonsai |
| Light, grounding | 15 | 12 | roof clean; backdrop shadow bluer |
| Edges | 5 | 4 | gutter rib pierces pier top |
| Camera, grade | 10 | 8 | unchanged, peach |

**Measured** (L mean/p90)
- Roof 144/153, sat 9%, hue 128 (user_04 130/161, 8%, hue 170). Under L100: 0.0%. Share 7.1%.
- Lit wood 147/165, sat 60%, hue 24 (user_04 121/131, 64%, hue 22). Pier by door 141/152, sat 57%.
- Glass p90: 173, 241, 208, 236, 208; side 199, 229. Clip 2/16/4/27/13%.
- Glow hue 28, sat 35% (same mask: user_03 35, 45%; user_10 36, 41%): pinker and paler, not too orange.
- Green wall 53/59. p5/p95 64/211 (user_10 68/226).
- Backdrop shadow 208 to 97 (2.1), sat 28% blue (was 15%). Ends 195/209.
- Tree 106,134,86, sat 36% (user_10 35%). Trunk 155,131,108, pale. Parasol clips 45%.

**Round 2 mistakes:** 1 emblem partly; 2 roof shadow fixed; 3 wood fixed; 4 tree partly; 5 streaks not; 6 parasol partly (smooth, still clips); 7 lettering fixed; 8 partly (people yes, shadow worse).

**Regressions:** blue backdrop shadow; pylon crowds the plate corner; pier stub; pane 1 at 173 beside 241.

**Questions**
- (a) No. A crowned smiley over four equal worms; no twin tails, no hair masses. Simplified is enough (user_04's 140 px sign reads by crown, face, two tails), but this one dropped the tails.
- (b) Worse. user_04's signature is the sign through the roof. On the plate, about 0.1 m from both rims. Pier reads as a stub: ends 0.3 m above the eave, carries nothing.
- (c) No. Good leaves, but three balls on a Y stick, shorter than the eave.
- (d) Yes: barista, standing customer, one seated. 7 people vs 9; right half of paving empty.
- (e) Gutter rib intersects pier top; standing customer ghosted by a streak. Nothing floating or cut off.

**Open mistakes** (1-3 MUST)
1. MUST Emblem: 1024 px decal, white on #00704A: plain oval face (eyes, nose, no smile), 3-point crown + star, two hair masses 0.18 d wide, two tails raised to 10 and 2 o'clock touching the rim. Check at 95 px.
2. MUST Sign back on the left pier: pier 6.5 m, head 1.6 x 1.6 x 0.35 m, disc 1.3 m; rotate sun 20-30 degrees until under 6% of roof is below L100.
3. MUST Backdrop shadow: L130+, sat under 12% (sun angle 14 degrees, neutral world +30%).
4. Tree: 5 m, 6-7 uneven clumps 0.5-1.1 m, trunk 0.14 m, one bend, #6B5446.
5. Streaks: opacity 15%, two only; pane 1 p90 200; pane 4 clip under 20%.
6. Parasol #B7ABE6, value -8%.
7. Two walkers by the side window; interior light #FFDDA8.

**Keep:** round 2 list plus wood, slats, lettering, interior people, leaf texture and colour.

**Biggest lever:** emblem (1).

**Lesson:** fix a bad shadow by moving the light, never by moving the reference's signature element.

**Ceiling:** 84-85% in two rounds.

Not checked: 3D contact, earlier rounds.

## Starbucks shop, round 4 (26 Dec)

**Closeness: 80%** (round 3: 78%). Verdict: **close**; glass and street life gained, the building's identity lost.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 11 | sign half size at the far corner; facade is a plain sage box |
| Materials | 20 | 15 | wood, roof, paving good; wall flat pale paint |
| Glow, glass | 20 | 17 | clip gone, panes even; streaks still opaque |
| Props, vegetation | 15 | 12.5 | 9 people; tree better, still clumps on a Y |
| Light, grounding | 15 | 12.5 | backdrop shadow lighter, still blue |
| Edges | 5 | 4 | rib clash gone; sign head hangs off the corner |
| Camera, grade | 10 | 8 | unchanged |

**Measured** (L mean/p90)
- Roof 142/151, sat 10%, hue 124. Clean.
- Lit wood: fascia 140/177, sign board 137/161, sat 63-67%, hue 24-27; post 95/109. Below the fascia: none.
- Green wall lit 125/128, sat 23%, sage (110,136,104); shaded 55/60. user_04 wall L19, pier 102/134. Exterior facade: user_04 32% wood, 53% dark green; r4 about 0% wood (mask's 22% is fascia edge and frame leak), 64% green at L88 vs 36.
- Glass p90: 193, 234, 210, 236, 186; side 201, 231. Clip 0-1%. Pane 5 mean 114.
- Glow hue 27, sat 42% (refs 35-36).
- p5/p95 75/211 confirmed.
- Backdrop 196 to 114 (darkest 5%: 91), sat 20% blue: confirmed.
- Tree 95,125,72, sat 46%; trunk 154,128,105; 280 px = 1.25x eave.
- Parasol mean #927CC4, L139/173; #AE99DA is only its lit side. Yes, dark and heavy.
- Sign disc 81 px = 0.40 wall height; user_04 177 px = 0.84.

**Round 3 mistakes:** 1 emblem not (redraw pending); 2 sign worse; 3 shadow partly; 4 tree partly; 5 streaks partly (9% of glass at L240); 6 parasol overshot; 7 partly (walker yes, glow hue not).

**Regressions:** facade wood gone, wall sage not deep green; sign shrunk; parasol dark; pane 5 dim.

**Questions**
- (a) Yes, both. Any sign left of the roof shadows the roof under this sun, so stay at the right corner, but make it a pylon through the roof corner.
- (b) Yes, plain. Return a left-corner pier under the fascia, a door surround and a slatted screen; none cast on the roof.
- (c) Nearer. Leaves good; four balls, symmetric Y, pale trunk.
- (d) Door customer stiff, arms pinned. Back-right walker is one stride from the rim, facing off the plate. None floating.
- (e) Nothing intersecting or cut off at 2x; sign post stands beside the fascia.

**Open mistakes** (1-3 MUST)
1. MUST Sign: head x1.9 (disc 155 px), pier 0.55 m square through the roof corner, 2.1x wall height, head bottom 0.5 m above the eave.
2. MUST Facade: wall #23483A (lit L under 75); pier 0.5 m wide; door surround 0.12 m; slats 60 mm at 120 mm centres on the blank left panel.
3. MUST Streaks: two, opacity 15%, under L215; pane 5 mean 150.
4. Backdrop shadow L130+, sat under 12%: neutral world +25%.
5. Parasol #B9A8F0, value +20%, sat 28%.
6. Walker 1.2 m inward, turned along the facade; customer's arm bent 40 degrees with a cup; trunk #6B5446, two extra clumps 0.5-0.8 m.

**Keep:** round 3 list plus clip-free glass, 9 people, paving, planters, lantern, bench.

**Biggest lever:** sign (1).

**Lesson:** measure the signature element against the reference every round (disc / wall height); shrinking it to dodge a problem is a regression.

Not checked: 3D contact, earlier rounds, slats' round 3 state.

## Starbucks shop, round 5, final (26 Dec)

**Closeness: 82.5%** (round 4: 80%). Verdict: **close, not matched**; the sign and facade identity are back, the wood overshot and the emblem is crude.

| Area | Wt | Score | Why |
|---|---|---|---|
| Design, charm | 15 | 12.5 | sign full size on a corner pylon; emblem blobby; facade wood-heavy |
| Materials | 20 | 15.5 | wood orange and over-saturated; fascia green still pale |
| Glow, glass | 20 | 17 | streaks fewer, one pane clips, one dim, hue unchanged |
| Props, vegetation | 15 | 13 | trunk and parasol fixed; two stiff figures; canopy still balls |
| Light, grounding | 15 | 12.5 | backdrop shadow untouched, blue |
| Edges | 5 | 4 | clean; lettering tight to both ends |
| Camera, grade | 10 | 8 | unchanged |

**Measured** (L mean/p90)
- Sign disc 122 x 156 px = 0.77 wall height (user_04 0.84; round 4 0.40).
- Green: fascia lit 90/113, sat 33% (69,99,68); right wall 49/61 (27,56,42); user_04 wall 19.
- Non-glass facade: wood 64%, green 20% (user_04 30% / 37%). Wood sat 76-81%, sign board (211,129,70) vs user_04 (141,84,50).
- Roof 145/153, sat 10%, 0% under L100.
- Glass p90: 172, 223, 203, 219, 208; side 195, 199. Clip 0-1.1% (pane 2). Pane 5 mean 129. Streaks 2.3% of glass at L230.
- Glow hue 28, sat 42%.
- p5/p95 69/211.
- Backdrop shadow 124, darkest 5% L89, sat 29% blue.
- Parasol mean (161,148,228), lit (188,173,237), dark third (126,114,215).
- Tree (50,81,40), L72, p10 35; trunk (120,92,70).

**Round 4 mistakes:** 1 sign fixed; 2 facade partly (overshot wood, fascia L90 not under 75); 3 streaks partly; 4 shadow not; 5 parasol partly; 6 partly (walker and trunk yes; customer and clumps not).

**Regressions:** wood dominates and is orange; canopy darker; grooved sign board plus a second mini emblem on its edge.

**Questions**
- (a) Nearly on the sign: star, crown and face read, tails are stepped blocks, cream fills 42% of the disc. No on the wall (a squiggle). Not neat.
- (b) Yes, it reads as a pylon behind the right corner; head overhangs right of a thinner neck. Size right, a touch small.
- (c) No, wood-heavy. Fussy: slat screen beside a pier, nine board grooves, edge emblem.
- (d) Door customer and bench sitter stiff, arms straight down. None floating or off the plate. Tree acceptable small.
- (e) Nothing intersecting. "S" and final "E" sit about 10 px from the fascia ends.

**FINAL OPEN MISTAKES**
1. S Wood: saturation x0.7, value x0.75 (toward #8D5432); remove the left pier, keep the screen; target 35% wood.
2. S Emblem: tails as two 3-stripe curves, cream under 30% of the disc; wall emblem x1.3.
3. S Fascia green #1F4636, lit L under 75.
4. S Backdrop shadow: neutral world fill +25%, L130+, sat under 12%.
5. S Parasol: dark side sat 30% (sun-side fill +0.3).
6. C Sign: grooves from 9 to 4 at 3 mm; delete the edge emblem; neck as wide as the pier.
7. C Glass: streak opacity 15%; pane 2 emission -15%, pane 5 +20%; glow hue 34.
8. C People: customer and sitter forearms bent 40 degrees; canopy two extra 0.5 m clumps, value +15%.

**REUSE:** paving yes; people yes (bend the arms); emblem-on-disc method yes, this drawing no; pylon yes; fascia lettering yes; slat screen yes, half width; shopfront and interior rig yes; parasol and furniture yes, new colour per shop; street tree yes; shade fill yes.

**Lesson:** when restoring a material the reference has, measure its share against the reference (wood 30%), or the fix overshoots.

Good enough to show the client as proof of the shop look: yes, with the emblem named as unfinished.

Not checked: 3D contact, earlier rounds, the 250 px view itself (S/C are estimates from scale 0.36).
