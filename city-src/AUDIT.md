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

## McDonald's, round 1 (26 Dec)

**Closeness: 71.5%. Verdict: close (low end).**

| Area | Weight | Score | Why |
|---|---|---|---|
| Design and charm | 15 | 9.5 | Good fascia and lettering; M is 2.6x too big, on a chimney. |
| Materials and surface texture | 20 | 13 | Paving good; whites flat, wood orange, red coral. |
| Interior glow and glass | 20 | 15.5 | Glow matches user_03; two diners are unpainted cream. |
| Props and vegetation | 15 | 11.5 | Parasol, scooter, planters good; right half empty. |
| Lighting, shadow and grounding | 15 | 10 | Whites lit/shade 1.09; user_10 has 1.35. |
| Edges | 5 | 4 | Clean. |
| Camera, backdrop and grade | 10 | 8 | Backdrop equals user_10; M makes it lopsided. |

**Measured** (colour masks in hand boxes; mean / p90)
- Big M (206,168,54) / (223,183,91); user_03 (225,182,67) / (253,220,62); user_02 (235,191,28). Highlights dull.
- M height / wall height 1.3 (296 / about 225 px); user_03 0.5, user_02 0.4. Leg width 13% of height, same as user_03.
- Red (193,77,49), hue 12; user_03 (176,49,28); user_02 (184,40,35).
- Whites L198 pier, 217 parapet. Charcoal L53 (user_03 44). Wood sat 75-80% (user_02 67, user_10 61).
- Roof 7.7% of image, L203, sat 12; user_03 4.8%, L157.
- Glass p90 231/215/200, clip 0, hue 28-29; user_03 p90 228, hue 30-31. Right bay mean 124 vs 149.
- p5/p95 68/226 (user_10 the same; user_03 42/191). Backdrop shadow L107, sat 12% (user_10 L88, 8%).
- People outside 6, inside 4; user_03 5 sharp plus about 4 blurred, inside about 7.

**Questions**
- (a) No. Narrow parabolas, centre legs fused into one trunk, square section, right outer leg hangs in the air. The pier reads as a chimney. Mount on the roof edge as user_03.
- (b) Yes; the AC units are the same cream. References: darker roof, planters, skylight.
- (c) Two of four are ghosts; the green one reads.
- (d) No. Right half empty; missing menu posters, bollards, 2 walkers. Neither reference has a drive-thru.
- (e) Fine; light (L116), slightly lollipop.
- (f) Right arch leg floats. Arrow sign overlaps lantern and bin. Nothing cut (M 187 px from top, 124 from right).
- (g) By numbers yes (backdrop, p5/p95); house and coffee renders not opened.

**OPEN MISTAKES**
1. TOP M: scale 0.4, delete the pier, stand it on the front-left parapet; equal arches, centre valley down to 35% of height, legs taper to 0.6, depth 0.35 of stroke width.
2. TOP Brand colours: yellow #FFC72C, emission 0.3, p90 blue under 65; red #C8201A, rendered green under 50.
3. TOP Roof: albedo x0.75 (L160); two 1.2 x 0.6 m planters, one skylight.
4. TOP Interior people: hair and shirts (sat 40%+) on the cream two; add 3; right bay emission +15%.
5. Sun +35%, fill -25%: whites 1.3.
6. Wood sat x0.8; left slats value x0.8.
7. Right pavement: 2 walkers, 0.6 x 0.9 m menu poster, 2 bollards; wall M x1.3.
8. Move the arrow sign 0.5 m clear of the lantern.

**Keep:** fascia lettering, glass glow, paving, plinth, parasol set, family with balloon, scooter, planters, backdrop.

**Biggest lever:** the M.

**Lesson:** size a sign as a ratio of wall height measured in the reference (0.4 to 0.5) before modelling it.

Not checked: 3D contact, house and coffee renders; wall height is a by-eye corner estimate.

## McDonald's, round 2 (26 Dec)

**Closeness: 78%. Verdict: close.** (was 71.5)

| Area | Weight | Score | Why |
|---|---|---|---|
| Design and charm | 15 | 11.5 | M right size and shape; signs are blank placeholders. |
| Materials and surface texture | 20 | 14 | Red fixed; yellow still mustard, wood orange, clothes plastic. |
| Interior glow and glass | 20 | 16 | Four painted diners; right bay dimmer, lime tops shout. |
| Props and vegetation | 15 | 12 | Right side filled; roof and front-left now crowded. |
| Lighting, shadow and grounding | 15 | 12 | Whites 1.32; ground shadow still pale. |
| Edges | 5 | 4 | Clean. |
| Camera, backdrop and grade | 10 | 8.5 | Balanced again; busier than user_10. |

**Measured** (masks in hand boxes; mean / p90)
- Roof M (201,157,48) / (220,174,73); user_03 (222,178,70) / (253,220,63); user_02 (234,189,28) / (253,240,23). Darker than round 1.
- M height / wall 0.48 (113 / about 235 px). Stroke 14% of height (user_03 16%): not edge-on. Wall M 47 x 68 px, fine.
- Red (200,31,6) hue 7; user_03 (180,28,16), user_02 (188,36,33).
- Roof L164, sat 17, warm (B-R -28, not blue); user_03 L177. Under L100: 15.6%, cast by hedges (L67) and AC/duct shadows.
- Whites 228 / 172 = 1.32 (user_10 1.44). Charcoal L44. Wood sat 72 (user_10 53).
- Glass p90 226/219/207, clip 0, hue 27-31. Right bay mean 116 vs 137 (was 124).
- p5/p95 56/220. Ground shadow L118, sat 11 (user_10 L97, 9).
- People outside 9, inside 4; user_03 5 sharp, inside about 7.

**Round 1 mistakes:** 1 M fixed. 2 red fixed, yellow worse. 3 roof partly. 4 partly (painted; none added; bay dimmer). 5 fixed. 6 partly. 7 partly. 8 fixed.

**Regressions:** yellow darker; right bay dimmer; roof clutter (8 objects, user_03 has 3); clothes sat 97-99%.

**Questions**
- (a) Shape yes. It faces front-left like the lettering, correct; right leg sits on the very corner. Yellow not acceptable: p90 33 red, 46 green under user_03.
- (b) Tone better, not blue; too busy. Planters are clipped balls; user_03 has loose leafy plants.
- (c) They read. Lime (101,119,17) too loud; a pendant sits on one head; pink diner ghostly.
- (d) Front-left crowded (6 people in 300 px). Back-right in building shade (paving L93); menu stand blank, touches the pier; arrow post 0.3 m from plate edge.
- (e) Tree fine. Parasol: faceted cone, no ribs, merges with parapet cream.
- (f) Getting cluttered; user_10 has one focal tree, no crowd.

**OPEN MISTAKES**
1. TOP Yellow: both Ms #FFC72C, emission 0.35, roughness 0.35; mean above (225,180,50), p90 above (250,215,60). Slide roof M 1.5 m left.
2. TOP Roof: delete duct, vent, one hatch, one AC. Hedges to leafy plants 0.6 m tall, leaf value x1.5. Under-L100 below 8%.
3. TOP Interior: right bay emission +20%; add 3 figures in left bay; tops sat max 60%; pendant 0.4 m off the head.
4. TOP Outside: clothing sat max 65%; menu stand gets red header and 3 burger tiles, 0.3 m off the pier; swap arrow sign for a 0.6 x 0.9 m wall menu poster.
5. Move 2 front-left walkers to the right pavement, 1.5 m apart.
6. Wood sat x0.85; right slats value x1.5.
7. Ground shadow to L97: world fill -15%.
8. Parasol: 8 ribs, pole, smooth shading, L205.

**Keep:** M size and shape, red, parapet contrast, lettering, paving, plinth, family with balloon, scooter, lantern, tree, backdrop.

**Biggest lever:** brand yellow.

**Lesson:** when adding props, count them against the reference; remove one for every one added beyond it.

Not checked: 3D contact, round 1 image; wall height is by eye.

## McDonald's, round 3 (26 Dec)

**Closeness: 80.5%. Verdict: close, small gain.** (was 78)

| Area | Weight | Score | Why |
|---|---|---|---|
| Design and charm | 15 | 12 | Menu boards exist but are three colour bars. |
| Materials and surface texture | 20 | 15 | Yellow mean on target, highlight flat; wood 69; salmon planters. |
| Interior glow and glass | 20 | 16.5 | About 8 read; pale mannequins; right bay dimmer. |
| Props and vegetation | 15 | 12 | Roof calm; lime rosettes; front huddle. |
| Lighting, shadow and grounding | 15 | 12 | Unchanged: whites 1.33, shadow L119. |
| Edges | 5 | 4 | Clean. |
| Camera, backdrop and grade | 10 | 9 | Calmer. |

**Measured** (mean / p90)
- Roof M (214,173,76) / (230,189,108); user_03 (222,178,70) / (253,220,63). Wall M (209,165,55).
- Roof under L100 5.6% (my polygon); 4 objects (user_03 3). Plants (107,133,59), p90 (163,186,114).
- Whites 228 / 172 = 1.33. Red (200,31,5). Wood sat 69 / 65 / 70 (user_10 53); right slats L65.
- Glass p90 222 / 220 / 213, clip 0, hue 26-30; bay mean 135 / 137 / 122.
- People outside 9, inside about 8. Clothing sat not measurable (boxes pick up wood); by eye pastel, loudest mustard (192,131,44).
- p5/p95 60/216. Ground shadow L119, sat 10. Parasol L161, ribs and pole.

**Round 2 mistakes:** 1 partly. 2 fixed (plants partly). 3 partly. 4 partly. 5 worse. 6 partly. 7 not. 8 fixed.

**Regressions:** 6 people within 250 px front-right; rosettes are the lightest green in frame; interior skin ghostly.

**Questions**
- (a) Mean acceptable. Highlights 23 red, 31 green short and greyer (blue 108 vs 63): still gold beside the red.
- (b) Calm enough. Plants read as plants, but spiky plastic agaves. M position good, clear of the corner.
- (c) About 8 read, 3 as pale dummies. No lamp on a head; right pendant close. Colours calm.
- (d) Confirmed: 6 in the huddle plus 1 at the menu; bag-walker overlaps bin and lantern. Left has 2 seated: lopsided. Menu boards read as swatches.
- (e) Yes, calmer; the huddle keeps it toy-like.

**OPEN MISTAKES**
1. MUST Yellow highlight: M front faces #FFCC1A, emission 0.6, roughness 0.3; p90 above (248,212,70), mean above (225,180,60); wall M same.
2. MUST Crowd: blue man 3 m left near the tree; bag-walker 1.5 m right, 0.6 m clear of lantern and bin; max 4 people per 3 m.
3. MUST Shadow: world -15%, sun +10%; ground shadow L97, whites 1.42.
4. Menus: red header 20%, 2 x 3 burger tiles, white price lines.
5. Roof plants: leaf (70,105,45), two leaf sizes, tilt 25 degrees, 0.1 m droop over the rim.
6. Interior: right bay emission +12%; skin value x0.8.
7. Wood sat x0.8; right slats value x1.4; ground planters sat under 35.

**Keep:** M shape and place, M shadow on roof, red, lettering, parasol, roof count, pastel clothes, family with balloon, scooter, tree, backdrop.

**Biggest lever:** yellow highlight.

**Lesson:** match a brand colour's p90, not only its mean.

**Ceiling in two rounds:** 86-88%.

Not checked: 3D contact, clothing saturation, earlier rounds.

## McDonald's, round 4 (26 Dec)

**Closeness: 83%. Verdict: close, small gain.** (was 80.5)

| Area | Weight | Score | Why |
|---|---|---|---|
| Design and charm | 15 | 12.5 | Menus read as dice. |
| Materials and surface texture | 20 | 15.5 | Wood calm; yellow flat. |
| Interior glow and glass | 20 | 17 | Bays even; chalk skin. |
| Props and vegetation | 15 | 13 | Plants leafy; crowd looser. |
| Lighting, shadow and grounding | 15 | 12 | Unchanged. |
| Edges | 5 | 4 | Clean. |
| Camera, backdrop and grade | 10 | 9 | Same. |

**Measured** (mean / p90)
- Roof M (214,173,76) / (230,189,108), unchanged.
- Roof plants (72,102,48) / (145,177,110); lime 17%.
- Wood sat 63 / 55; right slats L93 (was 65). Planter sat: front 25, right 41.
- Glass mean 135 / 133 / 133, p90 221 / 219 / 217, clip 0 / 0 / 0.49%, hue 27-31.
- Whites 228 / 172. p5/p95 60/216.
- People outside 9, inside 6. Skin inside L206-210, outside L181-196.

**Round 3 mistakes:** 1 not (closed). 2 partly. 3 deferred. 4 partly. 5 fixed. 6 partly. 7 fixed.

**Regressions:** right bay clip; parasol table set but empty.

**Questions**
- (a) Better, not even: 4 in 2.5 m at the door; front-left paving empty; back walker 0.4 m from rim.
- (b) Dots on black: beige rings, no red.
- (c) Yes. Slightly lime.
- (d) Six read. Faces blank; mid-bay sitter a bald dummy.
- (e) Menu man crosses the sign; second-table chair touches the planter.
- (f) Nearly. Peg people.

**OPEN MISTAKES**
1. MUST Interior people: skin value x0.8, target L170-185; dark hair on mid-bay sitter; right pendant emission -10%.
2. MUST Crowd: second table and sitter 1.5 m to front-left paving; menu man 0.8 m toward camera, 0.4 m clear of stand; back walker 0.6 m inward; balloon 0.5 m left.
3. MUST Menus: 2 x 2 tiles, each 35% board width: tan bun, dark patty, green line; red header 20%; emission 0.3.
4. Right planter: front planter material, sat under 30.
5. Roof plants: 3 strands droop 0.1 m over the rim; leaf value max 150.

**Keep:** M, red, lettering, glass reflections, bay balance, roof plants, wood, parasol, scooter, lantern, bench man, tree.

**Biggest lever:** figures reading as people.

**Lesson:** skin under warm lamps needs 20% less value than outdoor skin.

Not checked: 3D contact.

## Person (passer-by), round 1 (26 Dec)

**Closeness: 42%. Verdict: far.** Hand-placed boxes, ±10%.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|8/15|Head small, no neck, small hands.|
|Face, hair|6/20|Bead eyes, big dark nose, teeth, purple beard.|
|Hands, feet, shoes|4/10|Hands 0.61 head; grey shoes.|
|Clothing construction|6/20|No collar, placket, cuffs or seams.|
|Materials, finish|6/15|Emission; waffle weave.|
|Pose, props|6/10|Good stride; stiff arm; vague tote.|
|Lighting, polish|6/10|Soft, clean; purple bleed on tee.|

**Measured (ours/reference):** head÷height 0.176/0.19–0.21; shoulders÷head width 2.46/2.0–2.5; leg share 0.50/0.46; hand÷head 0.61/0.8; foot÷head 0.78/0.89; eye÷head width 0.085 black bead/0.11 white disc with pupil; spacing 0.34/0.30. Skin value 62, sat 66/73–82, 55–62 (fine for darker skin). Nose 30% darker than cheek/same as skin. Beard hue 300 (purple)/hair colour. Shirt sat 17; shadow side value 92, lit side 88/shirts sat 55–79. Denim 54,90,144/83,131,194. Shoes value 73, p90÷mean 1.23/92, 1.06–1.11 (duller). Skin p90÷mean 1.19/1.07–1.21: sheen fine. Weave period÷height: shirt 1.7%, tote 2.3%, denim 0.65%/shirts under 0.4%, chunkiest knit 1.4%.

**Answers.** (a) Off. Reference: white eyes with pupils, hairline brows, small skin-colour nose, closed line smile, beard as one hair-coloured mass. (b) Helmet. (c) Confirmed: glows in shadow, scarf-roll collar, fleece. Reference: two pointed collar flaps on a band, buttoned placket strip, chest pocket, cuff bands, straight hem, thin cloth. (d) Width fine; cuff 5.1% of height vs 3.7%; twill too visible; no waistband, fly, pockets. (e) Hands small; shoe shape fine, too grey. (f) No: tee-coloured waffle slab. (g) Lively stride; hanging arm stiff, shoulders level; front foot planted, back foot unclear. (h) At 78 px: lilac top, blue legs, dark head, cup dot survive; face, beard, tote and shoes (plinth-coloured) are lost.

**Open mistakes**
1. MUST Overshirt: emission 0; cloth 2% of head thick; collar flaps 0.35 head; placket 0.12 head, 5 buttons; cuff bands 0.2 head; colour 140,125,215.
2. MUST Face: white eye discs 0.11 head width, pupil 0.05, spacing 0.30; nose 60% size, skin colour; closed smile; beard 74,50,35.
3. MUST Weave: shirt and tote period 0.4% of height, bump 0.1; denim bump halved.
4. MUST Head ×1.12; neck 0.45 head wide, 0.2 tall; hands ×1.3.
5. Jeans: waistband, fly, pockets, stitch lines; cuff 3.7%.
6. Shoes 234,225,216, coloured sole.
7. Hanging arm back 25°, elbow 20°; shoulders counter-rotate 10°.
8. Tote: flat canvas, sat 50, one graphic 40% of its face.

**Keep:** lilac, denim, cream palette; cup; stride; rolled cuffs; laces; soft light.

**Biggest lever:** a thin, tailored, non-glowing shirt.

**Lesson:** never put emission on clothes; reference cloth is thin, saturated, weave under 0.4% of figure height, with crisp collar, placket and seams.

Not checked: 3D foot contact; reference weave (below its resolution).

## Person (passer-by), round 2 (26 Dec)

**Closeness: 47%. Verdict: still far.** Hand boxes, ±10%.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|9/15|Neck fixed; head small; jeans baggy.|
|Face, hair|6/20|Mask line, strap beard, cap hair.|
|Hands, feet, shoes|5/10|Shoes fixed; sausage fist.|
|Clothing construction|10/20|Placket, pocket, fly; hood collar, inked seams.|
|Materials, finish|6/15|Glossier skin; bleached shirt; waffle.|
|Pose, props|5/10|Same-side limbs; floating tote.|
|Lighting, polish|6/10|Lit side washes out.|

**Measured (ours/reference):** head÷height 0.184/0.19–0.21; neck 0.42 head wide (fine); fist÷head width 0.71/0.8; eye disc 0.105 head width/0.09; pupil 0.45 of disc/0.5; brow 0.9 disc above eye centre/1.3. Mask line: yes. Hairline groove value 42 between hair 77 and skin 110. Beard 45 against skin 62, edged by lines 28–38. Hair 125,83,56, skin 160,97,56. Skin p90÷mean 1.25 forehead, 1.64 hand/1.07–1.21. Shirt lit 185,169,221 sat 24, shadow sat 52/55–79. Weave: shirt 1.5%, tee 1.8%, tote 0.6%, denim 0.44%/under 0.4%. Leg 0.92 head width/0.6–0.7.

**Round 1 mistakes:** 1 partly; 2 partly; 3 not; 4 partly; 5 partly; 6 fixed; 7 not; 8 partly. **Regressions:** skin gloss; mask outline; track-stripe seam; same-side limbs.

**Answers.** (a) Confirmed. Reference: lidless white discs, pupil half the disc, arched brows well above, skin-colour nose, mouth one thin curve (red-brown on dark skin, brown on light), plain ear lumps, hairline = edge of a thick mass. Beards: raised hair-colour mass or soft edgeless tint. (b) Still a cap, nearly skin-coloured. (c) Parts exist; hood collar, ink seams; too pale lit. (d) Yes; 40% too wide. (e) Yes. Reference: mitten palm, shallow creases, thumb in front. (f) Yes: rigid tile floating behind. (g) Confirmed. (h) Colours, cup, bean read; head one brown blob.

**Open mistakes**
1. MUST Face: delete rim and grooves. Eyes 0.09, pupil 0.55; arched brows 1.3 discs above; mouth one curve 0.3 head wide; nose skin colour.
2. MUST Hair, beard: separate meshes, 35,28,26, roughness 0.7; hair 8–12% of head proud, 5–7 merged clumps; beard 4% proud, bevelled.
3. MUST Skin roughness 0.6, no clearcoat; fist one rounded block, 3 creases 1% deep, thumb across.
4. MUST Swap leg phase; tote vertical at hip, strap attached, 3% sag, flat print.
5. Shirt: base 120,100,215; sheen 0; weave 0.4%, bump 0.1 (tee too); seams 0.5% ridges; two pointed collar flaps.
6. Jeans: leg ×0.72; one tonal seam.
7. Head ×1.06.
8. Key light −20%.

**Keep:** palette; cup; shoes; neck; denim colour; pocket, placket, buttons.

**Biggest lever:** a clean head: dark sculpted hair and beard, no outlines.

**Lesson:** never outline features with grooves or dark lines; make them separate raised masses in contrasting colour on matte skin.

**Ceiling:** 70–75% in three rounds.

Not checked: reference eye sizes (±30%).

## Person (passer-by), round 3 (26 Dec)

**Closeness: 61%. Verdict: in the family; not there.** Hand boxes, ±10%.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|10/15|Head right; legs now sticks.|
|Face, hair|11/20|Clean and friendly; pin eyes, helmet, block.|
|Hands, feet, shoes|6/10|Free mitten good; cup hand half lost.|
|Clothing construction|12/20|Real parts; cropped hem, corduroy jeans.|
|Materials, finish|9/15|Matte skin; oversaturated shirt, loud twill.|
|Pose, props|6/10|Tote fixed; stiff arm and torso.|
|Lighting, polish|7/10|No bleaching; inky shadows.|

**Measured (ours/reference):** head÷height 0.19/0.19–0.21. Leg÷head width 0.42–0.48/0.6–0.7. Eye disc 0.07/0.09; pupil about 0.4, off-centre; dark rim one side; brow 1.4 discs up, thin. Hair 44,32,23; beard 30,21,19; skin 179,110,66; gap about 90 (good). Hair p90÷mean 1.16/1.46–1.74. Skin cheek 1.05–1.08. Shirt lit 157,145,222 sat 34; mid 103,99,198 hue 243 sat 50; shadow 36,48,144 sat 75. Reference shirts sat 18–33; brand hue 254 sat 30. Weave: shirt 0.38%; tee none; denim 0.41%, contrast 5.1 against shirt 2.0. Shoes 231,219,208, sole 163,139,193. Mouth 0.42 head wide, red 133,66,34, no clear teeth. Forearm value 30.

**Round 2 mistakes:** 1 partly; 2 partly; 3 partly (skin fixed); 4 tote fixed, leg phase unconfirmed; 5 partly; 6 worse (overshot); 7 fixed; 8 fixed. **Regressions:** thin legs; corduroy denim; smaller eyes; ink-blue shirt shadow.

**Answers.** (a) Nearly. Reference: bigger rimless eyes, half-disc pupils, bold brows, one mouth curve on skin. (b) Helmet and block. Reference: 5–7 lit clumps, quiff, jaw-hugging scalloped beard. (c) Fingers read; rest joins a black forearm. Free hand good. (d) Cropped trucker jacket; purple too blue and strong; collar small. (e) Too thin; fly and cuffs good. (f) Good; strap sits, ruler-straight. (g) Nearly; turn is right. (h) Shirt, tote, lid read; head one dark blob; cream shoes vanish.

**Open mistakes**
1. MUST Eyes ×1.3, pupil 0.5 centred, no rim; brows ×1.8 thick; mouth 0.3 wide with teeth strip, 3% skin below.
2. MUST Hair: 5–7 clumps, valleys 3%, quiff 10% above skull, roughness 0.55. Beard 3% proud, tapering at sideburn, three scallops.
3. MUST Legs ×1.3; twill bump ×0.35.
4. Shirt base 150,128,225; fill +30%; hem +6% height; collar ×1.2.
5. Cup hand: four finger ridges in front; forearm value 60.
6. Free elbow 20°, swing 15°; torso lean 4°, shoulder twist 8°.
7. Town copy: head ×1.15, beard trimmed to jaw, soles 110,90,170, cup ×1.2.

**Keep:** skin; hairline; brow height; nose; tote; shoes; cup; pocket, placket; turn.

**Biggest lever:** sculpted hair with bigger eyes.

**Lesson:** after any fix, re-measure against the reference range; legs overshot from 0.92 to 0.45.

**Town standard:** yes after the top 3. Hero needs likeness, fingers, eyelids, cloth folds.

Not checked: leg phase; strap gap (one view).

## Person (passer-by), round 4 (26 Dec)

**Closeness: 65% (+4). Verdict: body nearly town-ready; face went back.** Boxes moved; ±10%.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|11/15|Legs fixed; free arm reaches knee.|
|Face, hair|10/20|Startled eyes, frown, slab moustache; slick dome.|
|Hands, feet, shoes|7/10|Cup fingers read; lilac soles.|
|Clothing construction|14/20|Hem, denim fixed; shoulder pad, ringed sleeve.|
|Materials, finish|10/15|Shirt near brand; glossy hair, cobalt jeans.|
|Pose, props|6/10|Unchanged; dead arm.|
|Lighting, polish|7/10|Forearm still inky.|

**Measured (ours/reference):** head÷height 0.185/0.19–0.21. Shin÷head 0.54; thigh 0.45+ (tote hides)/0.6–0.7. Eye discs 0.089, 0.102 head/0.09; pupil 0.40; far eye dark rim. Brows 0.37–0.61 disc thick, 0.1–0.3 disc above eye (round 3: 1.4); near brow drops 9 px noseward. Hair p90÷mean 1.68 (gloss streak). Shirt lit 177,158,223 hue 257 sat 29; mid 115,110,199 hue 243 sat 45; shadow 51,56,144 hue 237 sat 64; brand hue 254 sat 30. Weave: denim 2.5–3.2, shirt 3.6. Denim shadow sat 89; reference jeans sat 24. Forearm value 28. Moustache 0.38 head wide; brown-red opening below, no teeth. Fingertips at 0.725 height (knee).

**Round 3 mistakes:** 1 worse; 2 partly; 3 fixed; 4 fixed, mids partly; 5 partly; 6 not; 7 partly. **Regressions:** low frowning brows; glossy moustache slab; shoulder pad; sleeve rings.

**Answers.** (a) Confirmed. Reference bearded men: beard and moustache one matte mass in hair colour; mouth a small open smile 0.2 head wide inside the beard, or none; thin arched brows high up; small centred pupils, no rim. (b) Comb grooves; no clumps, no quiff. (c) Yes; too cobalt. (d) Lit matches brand; mids 11° blue; hem, collar fine. (e) Hand fine, forearm not; keep hand, move elbow. (f) None gained. (g) Partly: cup, soles read; head a blob with 3 px face; shoes merge with plinth.

**Open mistakes**
1. MUST Face: delete moustache slab, merge into beard, roughness 0.85. Mouth D 0.2 head wide, 0.06 high, pink 205,120,105, white top strip. Brows 0.25 disc thick, 1.2 long, 0.7 above, inner ends up 8°. Pupils 0.5 centred; discs equal 0.09, unshadowed.
2. MUST Hair: 5 clumps, valleys 3%, quiff 10% over brow; colour 70,50,38; roughness 0.7.
3. MUST Free arm −8% length, elbow 20°, swing 15°; cup elbow out 12°, forearm value 55.
4. Remove shoulder pad; 3 irregular sleeve folds.
5. Denim saturation ×0.6; shirt base hue +8°.
6. Town copy: shoes 12% darker; head ×1.1.

**Keep:** skin; legs; hem; cuffs; shoes; cup hand; tote; shirt colour.

**Biggest lever:** the face.

**Lesson:** one facial feature per round, re-measured; brows swung 1.4 to 0.2 discs.

**Reuse:** ready: body method, shirt, jeans, shoes, cup, tote. Not: face, hair, arm length, shoulder. Expected final: 72–75%.

Not checked: back view; leg phase.

## Person (passer-by), round 5, final (26 Dec)

**Closeness: 69% (+4), under the expected 72–75. Verdict: town-ready with two fixes; not a hero.**

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|11/15|Fingertips still near knee; mitt hand.|
|Face, hair|14/20|Friendly; hard hairline, far brow frowns.|
|Hands, feet, shoes|7/10|Unchanged.|
|Clothing construction|14/20|Folds added; sleeves mismatched; shoulder cap.|
|Materials, finish|10/15|Hair matte; denim grey; shirt lit violet.|
|Pose, props|6/10|Free arm dead behind tote.|
|Lighting, polish|7/10|Cup forearm purple-black.|

**Measured (ours/reference):** head÷height 0.189/0.19–0.21. Brows 0.20–0.37 disc thick, 0.53–0.80 above; far brow drops 9 px noseward. Eye discs 0.089, 0.098 head; pupils 0.51, 0.46, 3 px low; far-eye rim 0. Mouth 0.18 head wide, 0.05 high, 211,124,105, white strip. Hair 88,56,35; p90÷mean 1.51 top, 1.85 front. Fingertips 0.690 (knee 0.713; mid-thigh 0.62). Cup forearm value 39 mean, core 23 hue 294 (builder 44). Shirt lit 165,134,212 hue 264 sat 37; mid hue 253 sat 50; shadow hue 249 sat 68; brand 254/30. Denim lit sat 15, shadow 46–55; reference jeans 22→26 or 53→53. Sleeves: free 0.68 of arm, cup to wrist.

**Round 4 mistakes:** 1 fixed; 2 fixed; 3 partly; 4 partly; 5 partly (denim overshot, shirt mids fixed); 6 not (shoe 232, plinth 225). **Regressions:** grey lit denim; shirt lit +7° violet, darker; mismatched sleeves.

**Answers.** (a) Nearly: far brow, low pupils, blob nose. (b) Yes; hairline a hard step. (c) Arm 5% short of target; sleeves read as error; forearm inky. (d) Lit too grey, shadow too saturated. (e) Purple shirt, dark head, cup arm read; jeans grey; shoes vanish.

**Final open mistakes**
Town size:
1. Shoes: 15% darker or plinth darker.
2. Denim base saturation ×1.4, warm fill to desaturate shadows.
3. Free arm −8%, elbow 20°, hand clear of tote.
Close-up only:
4. Cup forearm: skin emission 0.05 or rim light; value 55.
5. Roll both sleeves to 0.68.
6. Far brow inner end up 10°; pupils centred.
7. Hairline: bevel, 3 irregular notches.
8. Shirt base hue −8°, value +10%; shrink shoulder cap.

**Keep:** face, beard, hair clumps, skin, legs, hem, cuffs, cup hand, tote.

**Reuse:** body method yes; shirt with fix; jeans with fix; shoes with fix; face yes; hair yes; beard yes; hands with fix (smaller); props yes; pose with fix (arm).

**Hero:** needs sculpted likeness, eyelids, ears, real fingers, cloth folds, expression. Script primitives stop near 75%. Free route: sculpt head from client photos over this body (Blender Multires), Rigify pose, cloth simulation.

**Show client:** yes, with caveats: town-size proof only; arm, denim, shoes pending.

**Lesson:** after a saturation fix, re-measure lit and shadow separately; one multiplier overshoots one end.

Not checked: back view.

## Town people set, round 1 (26 Dec)

**Closeness: 55%. Plain dolls with staring eyes.**

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|9/15|Tube bodies; child a shrunk adult.|
|Face, hair|10/20|Eyes stare; B, C blank; helmet bob.|
|Hands, feet, shoes|6/10|Mittens, oversized.|
|Clothing construction|9/20|No collar, belt, print, pocket.|
|Materials, finish|9/15|Flat clay; pale pastels.|
|Pose, props|5/10|F reaches at nothing.|
|Lighting, polish|7/10|Pale faces wash out.|

|Fig|Charm|Worst fault|
|---|---|---|
|A|6|Staring eyes|
|B|4|Cream on cream|
|C|3|Hospital-gown dress|
|D|6|Staring eyes|
|E|3|Adult proportions|
|F|4|Zombie arms|

**Measured (PIL, hand boxes; ±0.01).** Head÷height A 0.20, B 0.22, C 0.23, D 0.20, E 0.25 (reference 0.31). Shoulder÷head (estimate) 1.5–1.8. Hand÷head 0.77, 0.62, 0.63, 0.60, 0.76, 0.58 (reference 0.5). Ground 234,220,207.
Top RGB/sat: A 126,88,181/51; B 214,167,81/**62**; C 160,183,145/**21**; D 220,130,90/59; E 230,201,123/47; F 104,171,154/39. Legs: A 99,127,175/43; B 209,177,134/36; C bare 233,186,157/33; D 83,68,57; E 50,77,122/59; F 102,48,46/55. Dark skins sat 61–76. Shoes: A 167,138,112 (−66 vs ground); others −100 to −187.
Value vs ground, top/legs: A −52/−58; B **−20/−25**; C −51/**−1**; D −13/−150; E **−4**/−112; F −63/−132.
Small render: A 57, B 57, C 59, D 59, E 37, F 49 px. Survive: A purple, blue; B mustard; C green (weak); D rust, bag; E cap, yellow, balloon; F teal, maroon; all hair. Lost: B trousers and face; C legs and face; A shoes; E legs, face.

**Answers.** (a) Family yes; individuals by colour only. (b) No: B, C dot eyes, no brows, tiny mouths; A, D, F stare. (c) Tubes with wigs; trousers fine, dress shapeless. (d) Wrong: head small, limbs thin. (e) Visible at line-up; in town only stripes, belts, big prints show. (f) Stiff except A, D; all mittens. (g) No. (h) D, F, A read; B, C half vanish; E a dot.

**Open mistakes**
1. MUST Town colours: B trousers 52,72,110; C dress 70,150,105 plus leggings 60,60,80; A shoes 60,50,45.
2. MUST Eyes: delete white discs; dark dots 0.05 head; add brows, smile arc 0.25 head.
3. MUST Women: waist ×0.78, hips ×1.05, shoulders ×0.88; C belt, hem flare ×1.25; B tucked top.
4. MUST Child: head ×1.25, limb thickness ×1.3, balloon arm up 60°, cap peak up 15°.
5. F: book on lap, lean back 8°.
6. Details: B 3 stripes, belt; C collar, pocket; D shirt collar, ribbed hem; E star print, striped socks; F stripes.
7. Hands ×0.8; separate thumb, 3 finger grooves.
8. C fringe split; B scrunchie.

**Keep:** A; D strap grip, bag; balloon; ponytail; bun; palette spread.

**Biggest lever:** mistake 1.

**Lesson:** choose people colours against the paving: every block 40+ value away.

**Missing types:** wheelchair user, dog with owner, elderly woman, hi-vis worker.

Not checked: back views, eye spacing.

## Town people set, round 2 (26 Dec)

**Closeness: 66% (was 55%). Friendly; over-saturated, bib collars.**

**Eyes (reference, 34 visible faces, ±3):** disc + pupil 22; dots 0; arcs 6; unreadable 6. Round 1 "delete discs" was wrong. Rule: white disc 0.09 head, pupil half, brows; one in six shut.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|10/15|Child better; adults tubes.|
|Face, hair|13/20|Smiles, brows; no ears.|
|Hands, feet, shoes|7/10|Smaller; B, C mitts.|
|Clothing construction|13/20|Details in; collars huge.|
|Materials, finish|9/15|Flat clay; over-saturated.|
|Pose, props|7/10|Props work; D, E stiff.|
|Lighting, polish|7/10|Unchanged.|

|Fig|Charm|Worst fault|
|---|---|---|
|A|7|Slab cardigan|
|B|6|Flares|
|C|5|Doll dress|
|D|7|Bib collar|
|E|6|Stiff|
|F|6|Blob mouth|

**Measured.** Head÷height A 0.20, B 0.22, C 0.21, D 0.20, E 0.28 (was 0.25; reference 0.29–0.31). Hand÷head 0.59, 0.56, 0.52, 0.43, F 0.55 (±0.08; was 0.58–0.77).
Value vs ground 233,219,207, top/legs/shoes/hair: A −77/−52/−170/−180; B −99/−111/−141/−198; C −75/−197/−177/−141; D **−36**/−153/−154/−84 (beard); E −93/−81/−155/−44 (cap); F −54/−123/−91/−200. Skin: A −51, B **−18**, C **−9**, D −101, E −148, F **−38**. Builder's claim fails (D jumper, F skin); passes by luminance.
Top saturation: A 59, B **99** (135,97,1), C 47, D **83** (197,89,34), E **100** (141,72,0), F 33.
Small render: sizes unchanged (E 37 px). Survive: every block; C collar, belt; D collar, bag; socks; book; cup. Lost: B stripes, B belt, star, balloon string.

**Round 1 mistakes.** Fixed: 1, 2 (discs rightly kept), 5. Partly: 3, 4, 6, 7, 8.
**Regressions:** saturation (was 62/59/47); collars; E's town salute.

**Answers.** (a) Yes; pale faces read. (b) B yes bar flares; C a doll dress, cape collar; F fine. (c) Proportions right; arm salutes in town. (d) Bib yes; too orange yes. (e) Better; A, D fingered. (f) A, B, C alive; D, E, F static. (g) All six distinct.

**Open mistakes**
1. MUST Saturation cap 60: B 200,160,85; D 195,115,80; E 220,165,90.
2. MUST Collars C, D: scale ×0.55, lobe depth 0.12 head.
3. MUST Adults: shoulders ×1.15; women waist ×0.85; C hem ×0.85 plus 6 folds 0.01 m; B trouser hem ×0.75.
4. MUST Town: B 2 stripes 0.10 m; balloon string 0.012 m, 90,90,100, balloon at 1.4× child height; star to camera.
5. Faces: E smile arc 0.25 head; F closed smile 0.18 head; ears 0.14 head on all.
6. B, C hands: thumb, 3 grooves.
7. A 4 buttons 0.012 m; C pocket; fabric bump 0.05.
8. F bench; E feet apart 0.08 m, head up 10°; D head turn 15°.

**Keep:** round 1 list; eyes; brows; cuffed jeans; D beard, glasses; socks; book; C belt.

**Biggest lever:** mistake 1.

**Lesson:** count a feature on the reference before banning it; fix its size, not its type.

**Ready for a building render:** after top 4 fixes.

Not checked: back views.

## Town people set, round 3 (26 Dec)

**Closeness: 71% (was 66%).** Calmer colours; stiff clothes.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|11/15|Shoulders nearer; C a bell.|
|Face, hair|14/20|Arcs, smiles; F glum.|
|Hands, feet, shoes|7/10|D hands vanish.|
|Clothing construction|14/20|Details right; no folds.|
|Materials, finish|10/15|Ribbing in; no sheen.|
|Pose, props|8/10|Bench, balloon good.|
|Lighting, polish|7/10|Pale on pale.|

|Fig|Charm|Worst fault|
|---|---|---|
|A|7|Slab cardigan|
|B|7|Dead hanging arm|
|C|6|Bell dress|
|D|7|Hands melt into jumper|
|E|7|Tee vanishes in town|
|F|5|Glum mouth|

**Measured.** Head÷height A 0.20, B 0.22, C 0.21, D 0.21, E 0.29. Hand÷head A 0.52, B 0.49, C 0.54, F 0.53; D, E unreadable.
Shoulder÷head width, three-quarter view: A 1.6–1.7, B 1.35–1.45, D 1.4–1.5; front-on about 1.9, 1.7, 1.8. Reference front-on: men 1.9–2.4, women 1.4–1.9.
Top saturation, median/lit/shadow: A 58/44/57, B 51/29/–, C 49/39/78, D **64**/50/77, E 46/30/72, F 39/25/47. Builder's claim holds.
Max channel vs ground 233,220,207: E tee −20, lit side **+6**; B top lit **+3**; A tee −18; skin B −13, C −24. Builder's "E only" fails.
Collars: C 0.59 head wide, D 0.88; lobes 0.12.
Small render: survive: stripes, string (faint), cup, belt, collars, bag, cap, socks, bench. Lost: star, book (pale), buttons; E's torso (373 px against about 700).

**Round 2 mistakes.** Fixed: 1, 2. Partly: 3 (no folds), 4 (star), 5 (F), 6, 7, 8.
**Regressions:** E tee melts into ground; D jumper matches his skin; E mouth red; F sullen.

**Answers.** (a) Nearer; men 10% narrow. (b) Arcs charm; wrong at a phone. Reference dress: fitted bodice, skirt 1.15× hips, knee hem, soft pleats, sleeves hugging the arm. (c) Collar yes; colour no, see 4. (d) Smile too red; pose, grip fine; tee too pale. (e) Reads sad; bench natural. (f) See 3. (g) Cloth sheen. (h) A, B, C, D read; F reads, book lost; E fails.

**Open mistakes**
1. MUST Pale tops: lit side 30 under ground. E tee 195,135,78; B 200,160,105; F book 150,60,50.
2. MUST C dress: skirt hem 1.15× hips, at knee, 6 pleats 0.012 m; sleeve cuffs on arm; open eyes at phone.
3. MUST A cardigan: shrinkwrap, offset 0.012 m, front gap 0.08 m, 2 folds 0.008 m; men's shoulders ×1.08.
4. D jumper 105,125,150.
5. Faces: F smile arc 0.18 head, corners up 0.01 m; E mouth 120,45,35.
6. Shader: cloth sheen 0.4, roughness 0.85, bump 0.08; skin subsurface 0.12; shoes roughness 0.45.
7. Star 0.14 m; string 0.016 m, 70,70,80; B arm bend 15°.

**Keep:** round 2 list; collars; stripes; buttons; pocket; bench; balloon; ribbing.

**Biggest lever:** mistake 1.

**Lesson:** check each garment against the ground and the wearer's skin: 30 darker than ground, clearly off skin.

**Expected after two more rounds:** 78–80%.

Not checked: back views.

## McDonald's, round 5, final (26 Dec)

**Closeness: 84.5%. Verdict: close; show with caveats.** (was 83)

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|13|Menus read.|
|Materials and surface texture|20|15.5|Yellow flat.|
|Interior glow and glass|20|17.5|Skin fixed; standers ghostly.|
|Props and vegetation|15|13.5|Real people; roof plants dark.|
|Lighting, shadow and grounding|15|12|Shade figures lose form.|
|Edges|5|4|Clean.|
|Camera, backdrop and grade|10|9|Same.|

**Measured** (mean / p90)
- Roof M (214,173,76)/(230,189,108); red (200,30,5); whites 228/163; wood sat 60/52.
- Glass 131/134/133, p90 224/219/218, clip 0/0/0.47%; p5/p95 57/216; image clip 0.03%.
- Roof plants (57,76,37): 53% under L70, lime 2% (was 17%). Too dark. Strands spill 0.5 m: good.
- People 9 outside, 6 inside. Adult 102-110 px, door 1.27x.
- Face L: inside 128-164; sunlit 79-117; menu man 52, walker 44.
- Planter sat 22/29. Tops muted, sat 45-58 (rough).

**Round 4 mistakes:** 1 partly (pendant not). 2 partly. 3 fixed. 4 fixed. 5 partly (overshot).

**Regressions:** roof plants dark; shade silhouettes; tree table on the pit.

**Questions**
- (a) Yes: stripes, hair, bag, cap read. Fail: hidden sitter, menu man, walker, bunched interior standers, balloon (12 px blob).
- (b) Right: reference door is 1.6x its people. Do not enlarge.
- (c) Five clusters. Front-left paving empty. Nobody strides; reference has four walkers.
- (d) Yes.
- (e) Glow good; sitters read, standers pale.

**FINAL OPEN MISTAKES**
1. Shade figures: skin value x1.5 (face L90-110); tops value 0.6+ (cream, sky 120,170,220); menu man 0.5 m toward camera into sun.
2. Interior standers: keep 2, 0.8 m apart, third to the left-bay counter; top saturation +20%; trousers value 0.25.
3. Roof plants: leaf value x1.3 (about 68,92,44).
4. Poses: walker and bag man stride 0.35 m, arms 20 degrees; one walker on front-left paving.
5. Hidden sitter: to the camera-side chair, head 0.2 m clear of the parasol.
6. Balloon: radius 0.2 m, string 0.9 m, in the child's hand, red 220,40,30.
7. Right pendant emission -10%; tree table 0.4 m off the pit.
8. M: (245,200,40), roughness 0.35, bevel 0.01 m.

**Keep:** M shape, red, lettering, glass, wood, parasol, scooter, lantern, bench man, child, bag man, tree, menus, strands.

**REUSE:** ready: glass and glow recipe, canopy, lettering, slats, paving, plinth, planters, lantern, bench, bin, bollards, table sets, menu boards, sunlit people. Not ready: roof plant value, shade figures, interior standers.

**Client-ready:** with caveats: 1, 2, 3.

**Lesson:** dark skin or dark tops in shade vanish at 100 px: place in sun or dress at value 0.6+.

Not checked: 3D contact; door height (builder's figure).

## Town people set, round 4 (26 Dec)

**Closeness: 74% (was 71%).** Shadow sides went muddy.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|11.5/15|C bell gone; men narrow.|
|Face, hair|14.5/20|E happy; F gapes.|
|Hands, feet, shoes|7.5/10|D hands read.|
|Clothing construction|15/20|Dress, overshirt better; no pleats.|
|Materials, finish|10/15|Sheen in; grey shadows.|
|Pose, props|8/10|String reads; phone waves.|
|Lighting, polish|7.5/10|Dark, dull shadow sides.|

|Fig|Charm|Worst fault|
|---|---|---|
|A|7|Tee reads as bare chest|
|B|6|Top is her skin colour|
|C|7|Phone held like a wave|
|D|7|Jumper grey|
|E|8|Brown tee on brown skin|
|F|6|"O" mouth, stares ahead|

**Measured.** Top saturation lit/shadow: A 42/36, B 50/57, C 36/46, D **20**/31, E 55/54, F 25/**11**. Round 3 shadows: A 57, C 78, D 77, F 47. Lit value 64–80, shadow value 13–45.
Reference, 8 garments: lit value 86–99; shadow saturation 50–70; shadow value 66–80 on light cloth. Ours: darker, duller.
Lit top vs ground, max channel: −39 to −71; A tee −29.
Top to own skin: B 26, A tee 84, E 87, others 121–139.
Skin highlight over median value: light skins 15–30, A 42, D 58, E 104; reference 4–73. E skin median value 33: too dark.
Shoulder÷head: A 1.64–1.82, B 1.34–1.42.
Small render: survive: overshirt, cup, collars, cuffs, belt, bag, balloon, string, cap, book. Lost: star, buttons, glasses, A's tee, E's torso.

**Round 3 mistakes.** Fixed: 1. Partly: 2, 3, 4 (hue right, grey), 5, 6, 7 (star).
**Regressions:** shadow saturation down 20–45; D lit 50→20; A tee; F mouth.

**Answers.** (a) Lit fresher, shadow duller; far duller than the reference. Lit targets: A 150,105,200; A tee 200,195,185; B 198,95,125; C 100,180,95; D 105,140,200; E 203,168,85; F 95,195,170. (b) Bodice, flare, cuffs right; no pleats; eyes open, not on the phone. (c) Follows the body. Tee kills it: reference uses white or dark tees. (d) Hue yes; too grey. (e) Yes; star lost in town. (f) No smile; looks ahead. (g) Skin: improvement. Cloth: grey film. (h) A, C, D, F read; B muddy; E is a cap and a balloon.

**Open mistakes**
1. MUST Shadow side: no shadow desaturation; sheen 0.15, tint = base colour; raise fill until shadow value is 0.5× lit.
2. MUST Lit colours as (a).
3. MUST E: star 40,55,120 at 0.18 m; skin value ×1.4.
4. F: closed smile arc 0.18 head, corners up 0.01 m; head 20° down.
5. C: 6 pleats 0.012 m; phone 0.15 m lower, 0.10 m inward; pupils 0.004 m toward it.
6. A: 2 sleeve folds 0.008 m; shoulders ×1.05.

**Keep:** round 3 list; flare; cuffs; D hands; E eyes; string; skin sheen.

**Biggest lever:** mistake 1.

**Lesson:** measure shadow-side saturation every round; it must not fall below the lit side.

**Expected final:** 77–78%.

Not checked: back views; C's pupils.

## Town people set, round 5, final (26 Dec)

**Closeness: 77% (was 74%).** Lit colours hit; shadow sides now inky.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|12/15|A wider; heads small.|
|Face, hair|15/20|F looks down; B blank.|
|Hands, feet, shoes|7.5/10|Five identical brown shoes.|
|Clothing construction|16/20|Stripes, star, folds; pleats faint.|
|Materials, finish|10.5/15|Lit fresh; shadow channels crushed.|
|Pose, props|8.5/10|C reads her phone.|
|Lighting, polish|7.5/10|Shadows dark, over-saturated.|

|Fig|Charm|Worst fault|
|---|---|---|
|A|8|Tee warm grey, not white|
|B|7|Blank face|
|C|7|Skirt shadow near black-green|
|D|8|Trousers black in shadow|
|E|8|Tee close to skin; shiny skin|
|F|7|Pout, no smile|

**Measured (cloth-only boxes).** Lit RGB, distance to target: A 145,106,199 (5); B 201,94,125 (3); C 100,180,77 (18); D 113,143,199 (8); E 201,162,91 (8); F 115,194,166 (20).
Saturation lit/shadow: A 47/70, B 53/75, C 57/95, D 43/91, E 55/98; reference shadow 50–70. Shadow RGB: C 4,81,10; D 8,40,91; E 93,66,2.
Shadow÷lit value: A 0.56, B 0.37, C 0.45, D 0.46, E 0.46; reference about 0.8. F unmeasurable (dark stripes).
Lit value 71–79; reference 86–99. Lit vs ground: −32 to −53 (was −39 to −71).
Top to skin: B 151 (was 26); E 74, lit-to-lit only 32; others 131–180.
A tee 193,185,170: warm grey.
E skin value 52 (was 33); highlight +90, reference at most 73.
Small render: all tops, props, collars, belt survive. Lost: buttons, glasses, pleats, star shape (blue blotch), F stripes.

**Round 4 mistakes.** 1 partly (overshoots). 2 fixed. 3 fixed. 4 partly. 5 partly. 6 fixed.
**Regressions:** shadow saturation 91–98 with channels under 10.

**Answers.** (a) Lit right; shadow garish and too dark. (b) A, D, E charming; B blank; F sulky. (c) Phone reads; pleats only shallow folds. (d) Hue separates in the middle, merges in highlights; star reads, 0.72 head. (e) All six read.

**Final open mistakes**
Visible at town size:
1. Shadows: fill light at 0.4× key until shadow value is 0.7× lit; remove shadow saturation boost; no channel under 20.
2. Lit value: garment base value ×1.12.
3. E tee: 235,205,95.
4. Shoes: B white trainers, C dark red, F tan.
Line-up only:
5. F: closed smile arc 0.18 head, corners up 0.01 m.
6. B: same smile; brows up 0.005 m.
7. C: pleat depth 0.02 m, scalloped hem; pocket in dress colour.
8. Skin roughness 0.6 on A, D, E.

**Keep:** round 4 list; lit colours; B stripes; star; C phone pose; F head down; A folds.

**Reuse:** yes, with fixes 1 and 2. Variants first: elderly woman, wheelchair user, dog with owner, hi-vis worker, cyclist.
**Show client:** yes, with caveats: shadow sides, six figures only.

**Lesson:** raise shadow value with fill light, never saturation; cap shadow saturation at lit +15.

Not checked: back views; shoulder ratios; C's pupils.

## Nike store, round 1 (26 Dec)

**Closeness: 68%. Verdict: far (near close).** Hand boxes.

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|10|Squat; no steps.|
|Materials and surface texture|20|13.5|Slab swoosh.|
|Interior glow and glass|20|15.5|Yellower.|
|Props and vegetation|15|10|Trees green.|
|Lighting, shadow and grounding|15|10|Shade bright.|
|Edges|5|3|Facets.|
|Camera, backdrop and grade|10|6|Cool backdrop.|

**Measured** (ours / ref)
- Left:right face 1.41 / 1.11; wall height/left width 0.63 / 0.88.
- Swoosh width/roof 0.61 / 0.56; height/width 0.28 / 0.39; length/thickness 3.6 / 2.5; tail at 40% 0.15 / 0.09. Colour (229,218,207) / (242,238,231). Relief 19 px hard / 8-17 px rounded.
- Roof (84,82,76) / (84,89,86).
- Wordmark width/face 0.30 / 0.31; height/wall 0.21 / 0.15 (eye); black share 10% / 3%.
- Wall lit L229 / 229; shade 163 hue 32 / 137 hue 213; ratio 1.40 / 1.67.
- Glazing left 0.33 / 0.27, right 0.35 / 0.16. Glass L169 / 143; p90 215 / 207; clip under 0.8% / 1.5%; hue 28-30 / 19-24.
- Awnings 2 / 2, white; ours flat, slitted; ref ribbed.
- Trees (58,68,32) sat 59 / (74,71,59) sat 22. Boxes 7 tan / 10 greige. Bench 1/1, branded boxes 3/3, steps 0/5.
- Ground lit (228,200,178) / (231,208,191); ref charcoal plinth.
- p5/p95 79/229 vs 48/237; clip 0 / 0.04%.
- People 6 outside / 0.

**Questions**
- (a) No. Match the reference: tall hook, slim tail.
- (b) 1.4x too tall, so it covers the awning top; ref sits on the frieze.
- (c) Mouldings fine. Right face over-glazed.
- (d) Ref shows shoes at glass.
- (e) Yes.
- (f) Shade 19% too bright, warm not cool.
- (g) Keep 3. Bearded man hides the front corner; purple walker overlaps the stack.

**OPEN MISTAKES**
1. MUST Swoosh: redraw from ref; hook rise 0.39 of width, tail 0.09; height x0.75; bevel 0.04 m, 4 segments; resolution 24; (242,238,231).
2. MUST Proportions: long side -20%, walls +15%.
3. MUST SHADE_K x0.84, fill tint (0.85,0.93,1.0); target wall (132,137,143).
4. MUST Plinth charcoal (70,72,75), two tiers, 5 steps 1.6 m wide; paving scale x0.4.
5. Wordmark scale 0.72; base 0.05 m above awning; extrusion x0.5.
6. Awnings: solid, 6 ribs, depth +40%.
7. Glass emission -15%, hue 21; right face 0.5 m stall riser; shoe shelves at the glass.
8. Trees saturation x0.4, value x1.2; boxes (193,168,151), 10; people 3: sitter at bench end, walker front-left, door man 1.2 m out.

**Keep:** roof colour, lit wall, frieze, glow, branded boxes, bench.

**Biggest lever:** swoosh plus cube proportions.

**Lesson:** trace a logo from the client's reference and bevel it; a hard-edged extrusion reads as a slab.

Not checked: plinth RGB; italic angle.

## Nike store, round 2 (26 Dec)

**Closeness: 74% (was 68). Verdict: near close.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|11|Tall cube; no cornice.|
|Materials and surface texture|20|15|Awnings flat.|
|Interior glow and glass|20|16|Right bay hot.|
|Props and vegetation|15|11|Spiky trees.|
|Lighting, shadow and grounding|15|11.5|Shadow heavy.|
|Edges|5|3.5|Fascia seams.|
|Camera, backdrop and grade|10|6|Backdrop cool.|

**Measured** (ours / ref)
- Face ratio 1.13 / 1.11. Wall height/left width 0.92 (1.00 with skirting) / 0.88. Fascia 0.10 / 0.065.
- Swoosh width/roof 0.57 / 0.57; height/width 0.38 / 0.39; tail 0.033 / 0.034. Top (242,235,229) / (249,245,238); side area/top 0.04 / 0.24. Edge smooth.
- Wordmark width/face 0.27 / 0.31; height/wall 0.23 / 0.29; base buried in awning.
- Wall lit (239,228,218) / (235,216,202); shade (131,135,138) / (127,136,144); ratio 1.72 / 1.67. Speckle 6.7 shade, 3.2 lit / 6.2.
- Glazing matches. Glass hue 24, 20 / 24, 18. Near-clip left 7.3% / 7.4%; right 9-16% / 3.2%.
- Awnings solid; 5 seams / 8 ribs; right (164,156,144) / (126,155,171).
- Steps 3 cream / 5-7 greige.
- Trees (79,68,45) sat 32 / (88,78,62) sat 20; purple 2%. Boxes (192,161,140) / (193,168,151).
- Backdrop (191,197,201) / (230,212,199). Cast shadow L97 / 186.
- People 5; door man hides 45% of steps.

**Round 1 list:** 1 fixed. 2 ratio fixed, height over-corrected. 3 fixed. 4 overruled; steps partly. 5 worse. 6 partly. 7 partly (shoes not). 8 trees partly, boxes fixed, people overruled.

**Regressions:** walls tall; wordmark in awning; right bay clip.

**Questions**
- (a) Shape, edge yes. Extrusion thin.
- (b) Tall cube, 8% over. Overhang right; fascia heavy, corner seams open, no white cornice; frieze short.
- (c) 13% small, jammed.
- (d) Colour right. Speckle equals ref.
- (e) Blocks, not shoes. Mannequins read.
- (f) Solid; seams, not ribs.
- (g) Not purple; spiky.
- (h) Move door man off the steps.

**OPEN MISTAKES**
1. MUST Fascia height x0.6; mitre corners; white cornice under, two 0.08 m steps.
2. MUST Wall height x0.92; awnings and window heads 0.10 wall height lower; wordmark x1.15, base 0.05 m above awning.
3. MUST Right bay emission x0.75; 5 white shoes, 0.35 m, on stands 0.3 m behind glass.
4. Steps: 5 risers, width x1.6, (205,183,165); door man 1.2 m left.
5. Awnings: 8 rounded ribs 0.03 m; right tint (0.90,0.96,1.0).
6. Backdrop (230,212,199); shadow L170.
7. Trees: smooth cones, saturation x0.65; swoosh extrusion x1.6.

**Keep:** swoosh outline, face ratio, wall colours, glass hue, boxes, bench, 5 people.

**Biggest lever:** cornice plus height.

**Lesson:** after rescaling a body, re-measure everything hung on it against the reference.

**Ceiling:** 84% in two rounds.

Not checked: italic angle.

## Nike store, round 3 (26 Dec)

**Closeness: 78% (was 74; 2 points from overruled items). Verdict: near.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|12|No cornice.|
|Materials and surface texture|20|15.5|Right awning untinted.|
|Interior glow and glass|20|16.5|No shoes.|
|Props and vegetation|15|10.5|Trees worse.|
|Lighting, shadow and grounding|15|12.5|Flat blacks.|
|Edges|5|4|Swoosh edge sharp.|
|Camera, backdrop and grade|10|7.5|Low contrast.|

**Measured** (ours / ref)
- Wall with skirting/left width 0.895 / 0.88. Fascia 0.069 / 0.065. Seams closed.
- Cornice, lit face L: 119, 210-233, no lines / 236,194,220,190 (two steps).
- Wordmark width/face 0.325 / 0.31; height/wall 0.317 / 0.29; base touches awning / nearly.
- Swoosh side/top 0.06 / 0.24.
- Wall lit (241,230,221) / (235,216,202); ratio 1.72 / 1.67.
- Glass near-clip left 9.3% / 7.4%; right 3.1% / 3.2%.
- Shoe/pane width 0.3 / 0.7.
- Awnings 8 ribs / 8. Right (158,154,145) hue 43 / (126,155,171) hue 202.
- Steps 5 / 5-7; (204,173,146) / (203,181,163).
- Trees lit (156,149,132) L150 sat 15 / (117,105,85) L106 sat 27; shade (77,71,61) / (84,79,65). Texture 13 lit, 5 shade / 18-20.
- p5/p95 70/229 / 48/237.

**Round 2 list:** 1 partly (cornice not). 2 fixed. 3 partly (shoes not). 4 fixed. 5 partly (tint not). 6 overruled. 7 trees worse, swoosh not.

**Regressions:** trees 40 L lighter, stacked blobs; left clip up; wordmark 5-9% over; side mannequin headless; walker covers tree.

**Questions**
- (a) Edge yes. Cornice no.
- (b) Acceptable; slightly large.
- (c) A quarter of ref.
- (d) Wedges, not shoes. Side mannequin legs only. Glow right.
- (e) Confirmed: grey clay pawns. Ref: one cone each, no tiers, rounded tip; height/base 2.4 rear, 1.4 front; (120,108,88) lit, (84,79,65) shade; flocked. My round 2 "smooth" misled.
- (f) Door clear. Walker hides tree base.
- (g) Trees.

**OPEN MISTAKES**
1. MUST Trees: single cones as (e); base colour sRGB (112,100,80); hair 0.03 m, 4000 per tree; texture 18 both sides.
2. MUST Right bay: 2 white sneakers per pane, 0.55 m long, side-on, 0.15 m behind glass; remove shelves; delete in_staff.
3. MUST Cornice: two white steps under fascia, each 0.10 m high, projecting 0.10 and 0.05 m, 0.02 m gaps; fascia (95,100,104).
4. Swoosh extrusion x2.5; bevel 0.03 m.
5. Right awning base (0.62,0.80,0.92); left glass emission x0.9.
6. Roof and fascia value x0.75 (p5 under 55); wordmark x0.93; walker 0.8 m right.

**Keep:** proportions, fascia, swoosh outline, walls, right-bay level, ribs, steps, boxes, clear door.

**Biggest lever:** trees plus sneakers.

**Lesson:** state fixes as the reference's measured RGB and texture number, never a multiplier or adjective.

**Expected:** 82 after one round, 85 after two.

Not checked: italic angle, parapet depth.

## Nike store, round 4 (26 Dec)

**Closeness: 83% (was 78). Verdict: near.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|13|Cornice in.|
|Materials and surface texture|20|15.5|Awning right; roof, fascia worse.|
|Interior glow and glass|20|17.5|Shoes are wedges.|
|Props and vegetation|15|13|Trees right.|
|Lighting, shadow and grounding|15|12|Blacks crushed.|
|Edges|5|4|Swoosh edge 1 px.|
|Camera, backdrop and grade|10|8|p1 low.|

**Measured** (ours / ref)
- Trees lit (109-121,101-112,81-92) / (117-130,105-114,85-97); shade (84,79,65) / same. Fine texture 17 / 18-20. Height/base 2.43, 1.31 / 2.48, 1.51.
- Swoosh side/width 0.057 / 0.057. Side L 18 on roof L 58 / L 45 on roof L 110. Edge 1 px / 3 px roll, L 190-200.
- Roof (62,57,50) / (112,107,99).
- Fascia lit (97,103,108) / (124,120,114); shade (31,39,49) / (70,92,100); rim top (84,94,103) / (128,117,106).
- Awnings: left (245,235,224) / (252,243,228); right (130,157,172) / (128,157,172).
- Walls: lit (241,230,221) / (235,216,202); shade (130,136,142) sat 8 / (123,134,143) sat 14.
- Shoe/pane 0.59 front, 0.36 side / 0.7; 7 shoes / 3.
- Glass near-clip 8.1%, 3.1% / 8.4%, 4.0%; hue 24, 21 / 24, 20.
- p5/p95 56/228 / 48/237; p1 12 / 27.
- Walker-tree gap 10 px.

**Round 3 list:** 1 fixed. 2 partly. 3 fixed. 4 thickness: my error, builder right; bevel not. 5 fixed. 6 worse (my brief was wrong); wordmark fixed; walker partly.

**Regressions:** roof half reference brightness; fascia navy; swoosh side lost.

**Questions**
- (a) Yes.
- (b) Thickness right; keep. Round 3's 0.24 was an area including soft shadow: withdrawn. The gap is contrast and edge.
- (c) Correct: shade colour, matches within 2. Looks too blue because our shade wall is greyer and fascia navy. Targets: left (252,243,228), right (128,157,172).
- (d) Wrong, from my round 3 brief. Reference: one neutral warm grey.
- (e) Glow and clip match. Shoes read as doorstops; too many, too small. Mannequins fine.
- (f) Black roof and navy fascia.

**OPEN MISTAKES**
1. MUST Roof deck rendered (112,107,99).
2. MUST Fascia and rim, same material: lit (124,120,114), shade (70,92,100).
3. MUST Right bay: 3 trainers, one per pane, 0.7 of pane width; white sole band 0.03 m, rounded toe, heel above toe, dark collar opening; no coloured plinths.
4. Swoosh: bevel 0.011 x width; side rendered (39,55,51). Extrusion unchanged.
5. Shade wall (123,134,143); lit wall (235,216,202).
6. Front tree height/base 1.5; walker gap 20 px.

**Keep:** trees, awnings, cornice, swoosh thickness, wordmark, glass, steps, boxes.

**Biggest lever:** one neutral grey for roof, rim and fascia.

**Lesson:** sample the reference surface itself before prescribing its colour; never infer it from a whole-image percentile.

**Expected final:** 87.

Not checked: italic angle, left-bay shoes.

## Nike store, round 5, final (26 Dec)

**Closeness: 85% (was 83; expected 87). Verdict: near.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|13|Green band.|
|Materials and surface texture|20|16.5|Roof, fascia right; side painted.|
|Interior glow and glass|20|18|Shoes read as boots.|
|Props and vegetation|15|13.5|Front tree right.|
|Lighting, shadow and grounding|15|12.5|Blacks low.|
|Edges|5|4|Roll 2 px.|
|Camera, backdrop and grade|10|8|No teal shadows.|

**Measured** (ours / ref)
- Roof (113,108,99) / (115,109,101).
- Fascia lit (124,119,112) / (124,120,114); shade (69,92,98) / (70,92,100). Rim top (114,113,107) / (128,117,106).
- Swoosh side, shade: (27,50,45) hue 167 sat 46 L45, flat / (20,42,39) hue 172 sat 52 L37, falling to (3,22,18).
- Side where lit: (123,145,123) hue 121 / (168,148,132) hue 28. Lit green pixels 838 / 16.
- Other deep shadows (19,27,28) hue 187 / (17,40,40) hue 180.
- Edge roll 2 px, 0.0056 W / 3 px, 0.011 W.
- Trainers 3 per bay / 3. Width/pane 0.76, 0.83, 0.50 (awning-cut) / 0.7.
- Glass near-clip 7.7%, 2.9% / 8.4%, 4.0%; hue matches.
- Walls lit (238,222,211) sat 11 / (235,216,202) sat 14; shade (126,135,142) / (123,134,143). Shade speckle 9.6 / 3.5.
- Trees height/base 2.43, 1.47 / 2.48, 1.51.
- p1 20 / 27; building only 13 / 21.
- Walker to white box 22 px; no overlaps.

**Swoosh side answer:** reference pixels are teal, but as shadow light: every deep shadow there is teal, and its side turns warm grey when lit. Ours is green paint. My round 4 target was wrong.

**Round 4 list:** 1 fixed. 2 fascia fixed, rim partly. 3 partly. 4 bevel partly; side worse. 5 fixed. 6 fixed.

**Regressions:** green swoosh side.

**FINAL OPEN MISTAKES**

Visible at town size:
1. Swoosh side: neutral grey material, R=G=B. Shade (24,32,34) ±6, hue 180-200, sat under 30, L 28-36. Lit end hue 25-40; green pixels 0.
2. Trainers: width 0.7 of pane; toe height under 0.35 of heel; rounded toe; oval collar; sole band 25 L darker; one dark shoe.
3. Blacks: building p1 20 or more; skirting L23 to L30; parapet shadow L25 to L35.
4. Rim top (128,117,106).

Close-up only:
5. Edge roll 4 px (0.011 W).
6. Shade-wall speckle 3.5-5.
7. Lit wall (235,216,202), sat 14.
8. Tree lit side +8 L.

**Keep:** roof, fascia, awnings, cornice, wordmark, glass, trees, steps, boxes, people, swoosh thickness.

**Lesson:** a colour sampled in a reference shadow is light, not paint; prescribe the material, then check the surface where it is lit and against the scene's other shadows.

**Showable parked:** yes with caveats; fix 1 first.

**Past 90%:** fixes 1-3 plus teal-shadow grade.

Not checked: left-bay shoes.

## Town animals (dog and cat), round 1 (26 Dec)

**Closeness: 53%.** Tidy clay animals, but generic cartoon faces, pale coats, real-life scale.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|11/20|Dog waist tucked; cat lean, not pear.|
|Face|8/20|Disc eyes; cat-sit scowls.|
|Paws, legs, tail|6/10|Toes fine; seated dog on stilts.|
|Coat, markings, accessories|7/15|Stuck-on patch, four socks, plain rings.|
|Materials, finish|9/15|Matte right; flank banding, no grain.|
|Pose, character|5/10|Stiff; no joy.|
|Lighting, polish|7/10|Shade 0.6× lit.|

**Measured (hand boxes, PIL row scans; ÷ own height without tail).**
|Ratio|Ref dog|Dog stand/sit|Ref cat|Cat walk/sit|
|---|---|---|---|---|
|Head|0.19|0.20/0.19|0.36|0.34/0.35|
|Leg length|0.38|0.40/0.47|–|0.35/–|
|Leg thickness|0.07|0.11/0.08|0.13|0.15/0.10|
|Neck width|0.15|0.18/0.19|0.36|–/0.23|
|Neck length|0.25|short/0.19|0|short|
|Ear÷head|0.6|0.6|0.22|0.35|
|Eye÷head|0.09|0.18|0.13 arc|0.23/slit|
|Tail thickness|0.04|0.06|0.15|0.11|
Standing body 0.68 long; waist÷chest 0.69; reference torso widens 29→60→84 px, no tuck. Muzzle÷head: reference dog 0.5 dark; ours 0.45 pale.
Coat lit: reference dog 174–211,73–107,32–58 (S72–81); ours 198,136,97 (S51), shade 122,67,29. Reference cat 241,226,213, shade÷lit 0.83; ours 156,150,150, shade 0.58.
Pale against ground 234,220,208: cat paw 221,209,197, bib 202,189,179 (ΔV 5–12).
Scale ÷ adult: reference dog-sit 0.69, cat-sit 0.47; ours 0.50, 0.26. Reference enlarges.
Town size: dogs 45 px read; cats 24–27 px, grey blobs; faces, paws lost.

**Answers.** (a) Half confirmed: waist and stilt forelegs, yes. Legs and neck already thicker than the reference dog, itself lanky; its chunk is neck-into-chest as one cone. (b) Cats no closer: lean bodies, tall ears, generic faces. (c) Reference dog: small lidded eyes under brows; cat: closed happy arcs. (d) Reference dog is solid, dark ears and muzzle; our patch and socks read as stickers. (e) Matte fine; missing flock grain. (f) Dog stand 5, dog sit 5, cat walk 4, cat sit 6.

**OPEN MISTAKES**
MUST:
1. Eyes: dog whites 0.10 head, upper lid over top third, brow ridge. Cats: dark arcs 0.13 head width, ends down; delete slanted brows.
2. Cat build: neck 0.95 head width, forelegs 0.13, ears 0.22 head with rounded tips, sitting body 0.55 wide, upright.
3. Dog body: waist÷chest 0.85+; neck tapering into chest; seated forelegs 0.38.
4. Coat: dog rendered 190,95,45; remove patch and socks; ears, muzzle 95,55,40. Cat paws in coat grey; pale only bib, muzzle, tail tip.
Then:
5. Scale: dog ×1.3, cat ×1.6.
6. Accessories: dog bandana; cat flat collar 0.03 m with bell; saturated.
7. Finish: smooth flank banding; fine grain bump; whiskers.
8. Pose: dog head tilt 10°, open smile; cat-sit chin up.

**Keep:** leg thickness, head ratios, toes, tail curves, pink ears, matte clay, dog ear colour.
**Biggest lever:** faces (fix 1).
**Lesson:** animals: small lidded or closed eyes, one-cone neck-to-chest, saturated solid coat, enlarged 1.3–1.6× beside people.

Not checked: back views; standing reference dog (none); collars at town size (viewed only).

## Town animals (dog and cat), round 2 (26 Dec)

**Closeness: 59%** Dogs scowl; both animals one orange.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|12/20|Seated pears good; standing tube; cat heads shrank.|
|Face|9/20|Cat arcs sweet; dogs scowl; cat snout.|
|Paws, legs, tail|7/10|Seated forelegs, tails fixed.|
|Coat, markings, accessories|9/15|Solid, bandana; same orange; fox tail tip.|
|Materials, finish|9/15|Ribbing, no grain, no whiskers.|
|Pose, character|6/10|Cat chin up; dogs stiff.|
|Lighting, polish|7/10|Shade 0.56–0.70× lit.|

**Measured (÷ own height).**
|Ratio|Ref dog|Dog stand/sit|Ref cat|Cat walk/sit|
|---|---|---|---|---|
|Head|0.19|0.19/0.18|0.36|0.32/0.27|
|Leg length|0.38|0.37/0.39|–|0.34/–|
|Leg thickness|0.07|0.12/–|0.13|0.16/–|
|Neck width|0.15|0.27/0.22|0.36|–/0.33|
|Ear÷head|0.6|0.8|0.22|0.5, pointed|
|Eye÷head|0.09|0.09|0.13|0.12–0.16|
|Tail thickness|0.04|0.05|0.15|0.14|
|Height÷adult|0.69|0.57/0.62|0.47|0.31/0.39|
Standing torso 0.75 long (was 0.68), depth 81–95 px: length÷depth 2.1, waist÷chest 0.85, flat back.
Coat lit: dog 194,120,66 and 169,99,44 (H25, S65–73); cat 216,138,80 (H25, S62). Pale parts clear the ground (ΔV 14–43, S30+).
Town size: dogs 60–65 px, cats 33–41 px; species, bandana, collar read; eyes 1.2 px, lost.

**Round 1 mistakes.** 1 eyes: partly, dog mood worse. 2 cat build: partly. 3 dog body: partly. 4 coat: partly. 5 scale: partly. 6 accessories: fixed. 7 finish: not. 8 pose: partly.
**Regressions:** dog scowl; standing torso longer; cat heads smaller; dog ears longer.

**Answers.** (a) Reference dog: round open whites, no lid, touching (centres 1 diameter apart); pupils half the white, looking up; short arched brows floating 0.7 diameter above, outer ends down; closed mouth; head raised 30°. Ours: lids 4× the white area, slanted 22–25° inward, forehead creases, eyes 4.4 diameters apart. (b) Dog chocolate 135,74,44 with tan 205,140,85 muzzle and brow dots; cat ginger 228,124,50. Value 93 apart. Alternative: dog stays, cat slate 104,124,160. (c) Yes. Length÷shoulder height 0.8 (now 1.05), length÷depth 1.5; back dips 5% behind withers, rump rounded. (d) Yes: pale projecting snout, pointed ears, pale tail tip, small head. (e) Faint: row ripple 0.8–1.0 against 0.5; visible at 3×. (f) Dog stand 4, dog sit 5, cat walk 6, cat sit 6.

**OPEN MISTAKES**
MUST:
1. Dog eyes: delete lids and creases; whites round 0.10 head, 1.2 diameters apart; pupils 0.5 white, up; brows above, outer ends 15° down.
2. Coats: dog 135,74,44; cat 228,124,50.
3. Standing dog: torso 0.55 height, chest depth 0.42, hips 0.36.
Then:
4. Cats: head 0.36; flat coat-coloured muzzle 0.3 head; ears 0.22, round tips; tail rings, no pale tip.
5. Dog ears 0.6 head.
6. Scale: dog ×1.15, cat ×1.3.
7. Finish: remove ribbing; grain; whiskers.

**Keep:** seated pears, forelegs, tails, bandana, collar with tag, cat arcs, dark ears and muzzle, toes.
**Biggest lever:** dog eyes (fix 1).
**Lesson:** friendliness = open round eyes close together, brows lifted above, never lids slanting toward the nose.
**Ceiling in three rounds:** 78%.

Not checked: back views; grain.

## Town animals (dog and cat), round 3 (26 Dec)

**Closeness: 62%** Dog squats; cats blue.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|13/20|Cats right; dog hunched.|
|Face|11/20|Scowl gone; dogs gasp.|
|Paws, legs, tail|6/10|Paws in a row.|
|Coat, markings, accessories|10/15|Distinct; cat blue.|
|Materials, finish|10/15|Ribbing gone.|
|Pose, character|6/10|Dog crouches.|
|Lighting, polish|6/10|Shade 0.42–0.54× lit.|

**Measured (÷ own height).**
|Ratio|Ref dog|Dog stand/sit|Ref cat|Cat walk/sit|
|---|---|---|---|---|
|Head|0.19|0.19/0.18|0.36|0.36/0.36|
|Leg length|0.38|0.26/0.35|–|0.30/–|
|Leg thickness|0.07|0.12/–|0.13|0.16/–|
|Neck width|0.15|0.25/0.23|0.36|–/0.40|
|Ear÷head|0.6|0.80–0.88|0.22|0.33, semicircle|
|Eye÷head|0.09|0.11|0.13|0.14|
|Tail thickness|0.04|0.055|0.15|0.13/0.14|
|Height÷adult|0.69|0.64/0.70|0.47|0.44/0.47|
Dog coat lit 215,152,115 S46; mid 187,114,65; shade 90,42,9 S90. Reference: shade 163,73,39 = 0.77× lit, S72–76. Seated dog median 108,62,32: darker than standing.
Cat mid 97,115,147 (H218, S33); shade 32,45,70 (S54). Reference greys S7–24.
Seated bib 200,195,189 clears ground (ΔV 34); walking bib 132,130,127.
Ripple 0.25–0.84 (reference 0.5).
Town: dogs 67–74 px, cats 46–49 px; species, accessories read; eyes 1.5–3 px.

**Round 2 mistakes.** 1 dog eyes: partly. 2 coats: partly. 3 standing dog: length fixed (0.54), shape worse. 4 cats: partly (ears). 5 dog ears: not. 6 scale: fixed. 7 finish: fixed.
**Regressions:** open mouths; standing leg 0.37→0.26; shade ratio; red nose; walking bib.

**Answers.** (a) Not angry, vacant: whites 0.16 head below the crown; open mouth under a raised muzzle howls. (b) Hip hump equals withers, croup drops 0.13 height in 0.10 run; hind paws reach 0.39 of body length forward, no belly gap. Target: straight back, hip 0.02 below withers, croup rounding in the last 0.08; paws in two pairs under shoulder and hip, gap 0.25 wide, 0.2 tall. (c) Fox gone; semicircle ears read bear. Whiskers twice too thick; nose too red; tail fine. (d) Mid 122,130,146 (H220, S16). (e) Self-fill: emission 0.12× base, or subsurface 0.2; base min channel ≥0.30 of max; halve sheen. (f) Dog stand 4, dog sit 5, cat walk 6, cat sit 7. (g) With fixes 1–3.

**OPEN MISTAKES**
MUST:
1. Standing dog: back and paws as (b); legs 0.38; chest 0.42, loin 0.34.
2. Dog face: mouth closed, corners up; eyes 0.13 head, 0.35 below crown, pupils 0.5 white.
3. Cat coat: lit 150,156,168; mid 122,130,146; shade ≥88,94,106.
Then:
4. Dog shade ≥150,92,55 (0.72× lit, S≤70); lit 210,128,72; both dogs equal.
5. Cat: triangular ears 0.22, round tips; nose 225,150,145; collar 240,120,100; whiskers two a side, 0.3 head, 200,205,215; bib 0.2 wide, 215,212,208 on both.
6. Dog ears 0.6; neck 0.18.
7. Leg thickness: dog 0.09, cat 0.13.

**Keep:** seated pears, cat heads, arcs, w mouth, rings, bandana, heights, toes.
**Biggest lever:** standing dog legs and back (fix 1).
**Lesson:** a standing animal needs paw pairs under shoulder and hip with a clear belly gap; toy grey is S≤20, more reads blue.
**Expected after two rounds:** 72%.

## Town animals (dog and cat), round 4 (26 Dec)

**Closeness: 64%** Cats close; standing dog a table.

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|12/20|Slab dog; thin seated neck.|
|Face|13/20|Mouths closed; dogs stare.|
|Paws, legs, tail|6/10|Pairs fixed; posts, pole tail.|
|Coat, markings, accessories|11/15|Cat lit grey; egg bib.|
|Materials, finish|11/15|Clean clay.|
|Pose, character|6/10|Cats sweet; dog stiff.|
|Lighting, polish|5/10|Dog shade 0.37× lit (worse).|

**Measured (÷ own height).**
|Ratio|Dog stand/sit|Cat walk/sit|
|---|---|---|
|Head|0.19/0.18|0.36/0.36|
|Leg length|0.40/0.35|0.30/–|
|Leg thickness|0.10/–|0.14/–|
|Neck width|0.24/0.18|–/0.41|
|Tail thickness|0.05|0.13/0.15|
|Height÷adult|0.65/0.70|0.43/0.46|
Standing dog: back flat 0.15, belly flat 0.53 (depth 0.39 chest = loin), head 0.13 above back, leg pairs merge into posts 0.20 wide.
Dog lit 211,143,110; mid 182,107,67; shade 79,34,11. Seated dog median 103,56,34.
Cat lit 157,164,179 S12 on BOTH; walking mid 126,133,150 S16; seated mid 68,92,126 S46, shade 44,58,79. Seated blue = shade side only; H220 still reads slate.
Bibs: walking 209,199,191, 0.16×0.18 hanging oval; seated 214,211,209, 0.12×0.21.
Town: dogs 74–79 px, cats 45–49 px; species and collars read; standing dog reads horse; its bandana 1,59,56 vanishes. Ripple not re-measured.

**Answers.** (a) My round 3 ratios were wrong for standing: 0.38 was the SEATED reference dog's foreleg against seated height. Reference toys: big heads, short soft-bent limbs. Build: belly gap 0.22 height; chest depth 0.40, loin 0.30; body length 0.65; head 0.26, neck rising 45°, withers 0.28 below crown; legs 0.13 tapering to 0.09, paws 0.14; forelegs raked 5°, thigh bulge 0.18, hock bend 25°; legs staggered so four read; chest 0.06 ahead of forelegs; tail curved at 45°. Otherwise sitting dog only. (b) Friendlier. Whites 0.15 head, fine; pupils 0.4 of white stare. (c) Yes: 0.18 tube for 0.15 height. Target 0.22 under jaw flaring to 0.32, collar touching jaw. (d) Egg bib; corner ears (hamster); hue. (e) Dog stand 3, dog sit 6, cat walk 7, cat sit 7. (f) Dog stand no; dog sit with fixes 2–3; cat walk with fix 4; cat sit yes.

**OPEN MISTAKES**
MUST:
1. Standing dog: rebuild as (a), or drop it.
2. Dog eyes: pupils 0.7 of white, dark 30,20,15; brows lower, arched.
3. Seated dog neck as (c); head 0.21.
Then:
4. Walking bib: flush patch collar to forelegs, 0.22×0.28; or delete.
5. Cat base neutral: lit 162,164,170, mid 130,132,138 (S≤6).
6. Cat ears upright, 0.25 head tall, 0.25 in from centre, pointed; seated animals turned 35° to key; standing bandana as seated 1,148,133.

**Keep:** cats' faces, arcs, w mouth, rings, coral collars, seated pears, closed dog mouths, toes, heights.
**Lesson:** seated-reference ratios do not transfer to standing; standing toys need short legs (gap ≤0.22), big head, tapered bent limbs.
**Expected final:** 70% with fixes 1–4 (68% sitting dog only).

## Town animals (dog and cat), round 5, final (26 Dec)

**Closeness: 71%** (64 → 71).

|Area|Score|Why|
|---|---|---|
|Proportions, silhouette|15/20|Big head; hind post.|
|Face|14/20|Smile; googly eyes.|
|Paws, legs, tail|7/10|Forelegs split; no hock.|
|Coat, markings, accessories|12/15|Bandana reads; tie bib.|
|Materials, finish|11/15|Cat cheeks faceted.|
|Pose, character|7/10|Stiff stance.|
|Lighting, polish|5/10|Dog shade 0.40× lit.|

**Measured (÷ own height).**
Standing dog: head 0.25, 0.27 above back (was 0.13); body length 0.59; depth 0.37 chest, 0.44 loin (no tuck); belly gap 0.30 (was 0.47); forelegs 0.10 + 0.11 separate, hind pair one post 0.16–0.22; tail 0.48 long, 0.07 thick, curved.
Seated dog: neck 0.24 flaring to 0.31 (was 0.18); head 0.21.
Cats: head 0.35/0.35; ears upright, tips 0.06 wide. Bibs: walking 0.23×0.25, 200,187,177; seated 0.12×0.21.
Dog lit 211,143,111; mid 185,110,70; shade 85,40,16. Seated dog mid 104,57,36.
Walking cat lit 161,162,168, mid 131,132,139 S5, shade 56,59,69. Seated cat lit 155,156,162, mid 72,90,113 S36 (confirmed), shade 47,56,69.
Dog pupils 0.8 of white; 50,35,23 standing, washed 141,111,87 seated. Bandanas 0,115,105 / 0,127,115.
Town: dogs 67/75 px, cats 46/50 px; all four read; eyes 2–3 px.
Height ÷ adult: dogs 0.64/0.71, cats 0.44/0.48.

**Round 4 mistakes.** 1 mostly fixed. 2 partly (white ring, high brows still stare). 3 fixed. 4 partly (still hangs). 5 fixed walking; seated partly. 6 ears, bandana fixed; turn not done.
**Regressions.** Seated dog tongue is a pink bead under mid-jaw. Cat cheeks show facets at 3×.

**Per pose (charm, town-ready).** Dog stand 6, with fixes 1–2. Dog sit 7, yes. Cat walk 7, yes. Cat sit 7, yes.

**FINAL OPEN MISTAKES**
Visible at town size (35 to 80 px):
1. Standing dog: belly gap 0.22, body length 0.65, loin 0.30 against chest 0.40.
2. Hind legs: two legs 0.11 each, staggered 0.08, hock bend 25°.
3. Seated pair turned 35° to key: dog mid ≥150,88,56; cat mid 120,124,134 (S≤10).
4. Seated bib 0.20×0.24 rounded, 214,211,209.
Close-up only:
5. Dog eyes 0.5 head width apart, lid over top 25%, white on one side only, pupil 30,20,15.
6. Seated dog tongue at mouth front, or removed.
7. Cat cheeks smoothed: under 8 RGB step between facets.
8. Walking bib flush, 0.22×0.28, tag off it.

**Keep:** dog heads, necks, tail; cat ears, faces, rings, collars; heights.
**Lesson:** standing quadrupeds: belly gap ≤0.22 and four readable legs first; check MID tone sits in key light.
**Reuse:** approved for the town at 35–80 px. Standing dog mid-distance until fixes 1–2.
**Past 80%:** sculpted heads with eyelids; rig for bent hocks; flocked fur shader; town bounce light.

## Street lamp, round 1 (26 Dec)

**Closeness: 52%. Verdict: far.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and proportion|25|15|Clean; heads small.|
|Materials and colour|20|9|Navy absent from refs.|
|Lamp head and glow|25|9|Darker than paving; flat.|
|Grounding|10|6|Shadow fine; no pool.|
|Edges and bevels|10|7|Collar, base rounded.|
|Readability at town size|10|6|Dark stick, dull dot.|

**References verified**
- user_01: no decorative lamp. One unlit cobra-head arm fixture, grey (95,97,99) sat 4; posts 2-3 px wide, 90-110 px tall (2 storeys), 2.5% of height, pale warm grey (174,154,140) to (217,188,167). No bases.
- user_10: three ground box lanterns, 33x45 px, 0.23 of door (200 px). Panels (246,231,200) hue 41 sat 19; core (254,251,228); one-channel clip 32-41%; frame brown (115,84,56). Gravel pool (234,218,191) vs far (208,193,178): +25.

**Measured (ours)**
- Height 190 px, 1.83 adult. Pole 7-9 px, 4.7% of height: already 2x refs' posts. Collar 16 px; base 27-37 px (0.17 H).
- Pole lit (67,70,81) hue 226 sat 18; shade (16,18,26). Navy.
- Globe 28x23 px (0.15 H): (227,181,133) hue 31 sat 42, L 187, p95 210, clip 0%. Paving L 197.
- Lantern glass 37x28, frame 46x60 (0.32 H): (222,180,138), clip 0%.
- Cast shadow (171,131,97), (149,104,71); contact L 8. Paving under lantern 12 L darker.

**Answers**
(a) Pole is not the problem. Pole 0.06 H (11 px); globe 0.20 H (38 px); cap 0.6 of globe; base 0.18 H.
(b) Warm charcoal: lit (98,96,94), shade (42,42,44), sat under 8. Alternative roof green, lit (62,96,84).
(c) Body (248,232,200) sat under 20, core (255,250,228), rim (240,205,150), one-channel clip 25-40%, 55 L above paving, dark cap.
(d) Lantern: user_10 has box lanterns. Globe as variant.
(e) 2.0 adult (208 px).
(f) Charm: globe 5, lantern 6.

**OPEN MISTAKES**
1. MUST. Head unlit: fix as (c).
2. MUST. Navy metal: fix as (b); shade L 40 or more.
3. MUST. No light pool: paving +15 to +25 L, radius 1.5 head widths, hue 37.
4. Globe small: 0.20 H.
5. Lantern panels: cream paper (246,231,200), frame bars 3 px.
6. Contact black L 8: 25.

**Keep:** height family, taper, collar, base profile, crook curve, lantern roof.

**Lesson:** a lamp reads lit only when its head is the brightest thing nearby: check head L against the ground first, then clip and pool.

Not checked: storey height in our town.

## Street lamp, round 2 (26 Dec)

**Closeness: 74%. Verdict: near; town-ready with fixes.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and proportion|25|19|Lantern roof heavy.|
|Materials and colour|20|14|Roof, cap, arm blue.|
|Lamp head and glow|25|19|Lit; globe flat.|
|Grounding|10|6|Pool small, lemon.|
|Edges and bevels|10|8|Clean.|
|Readability at town size|10|8|Pool a stain.|

**Measured**
- Height 208 px, 2.0 adult; pole 13 px (0.063 H). Globe 46 px (0.22 H).
- Heads: globe body (243,226,195), lantern (246,231,200), user_10's panels. Core (255,244,224); rim (240,208,164) sat 32. One-channel clip 34-36%. Head minus paving +31/+32.
- Target corrected: +30 to +35 (user_10 lanterns sit +12 above lit gravel), not 55.
- Pole lit (85,87,87) sat 4; shade (25,26,28) L 26. Roof (69,80,88) hue 203 sat 21 (shade sat 38); cap, arm same.
- Pool: delta RGB (+12,+20,+14) (green); user_10 (+8,+9,0). Peak +20 globe, +13 lantern; core 45 px; lantern's erased by own shadow.
- Lantern roof 65x27 px, glass 53x40: roof 0.68 of glass height; user_10 lid 0.2. Bars 2-3 px.
- Contact L 82-93 (builder json).
- Unlit: globe (241,228,216) white; lantern glass (178,154,134), dull.

**Round 1 mistakes:** 1 fixed. 2 partly. 3 partly. 4 fixed. 5 fixed. 6 fixed. **Regressions:** lemon pool; roof heavier against glass.

**Answers**
(a) Both lit. Globe a flat gradient; lantern premium.
(b) Ellipse 2.4 m by 1.2 m, under head, peak +18, soft edge, (244,216,180).
(c) Roof tall, glass squat; finial fine.
(d) Pole yes; roof, cap, arm no.
(e) Shapes good, blue.
(f) Globe yes, lantern no. By day: lit, pool +10.
(g) Globe 6.5, lantern 7. With fixes.

**OPEN MISTAKES**
1. MUST. Pool lemon: delta R:G:B 1 : 0.8 : 0.3.
2. MUST. Pool small, cut: size as (b).
3. MUST. Roof, cap, arm blue: lit (98,96,94), shade (42,42,44), sat under 8.
4. Lantern roof: height 0.4 of glass; glass 1.1 tall per wide.
5. Globe flat: core 0.35 of diameter at (255,250,232).
6. Unlit lantern glass: (236,226,208).

**Keep:** height, pole, collar, base, crook, globe size, panel RGB, bars, clip.

**Lesson:** judge a light pool by delta RGB against far paving (R gain at least G, B least), not by its hue.

Expected after round 3: 85%. Fourth round: no.

Not checked: town scale; unlit seen at 600 px only.

## Street lamp, round 3 (26 Dec)

**Closeness: 80%. Near; town-ready with fixes.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and proportion|25|21|Roof low now.|
|Materials and colour|20|17|Neutral, by a hack.|
|Lamp head and glow|25|22|Globe has a core.|
|Grounding|10|5|Worse: orange stains.|
|Edges and bevels|10|8|Clean.|
|Readability at town size|10|7|Stains survive at 300 px.|

**Measured**
- Stains: (202,146,76) sat 62, peak 98; paving sat 23. Same pixels unlit (141,109,82): delta (+60,+36,-5). 0.9 m by 0.25 m each.
- Pool, lit minus unlit: (+16,+16,+13) and (+14,+14,+12), peak +23 to +26; 1.3-1.8 m by 1.0-1.4 m, cut by shadow.
- Metal lit/shade: pole (97,98,98) sat 1 / (42,41,42) sat 3; roof (102,103,103) / (58,62,65) sat 11; cap (93,94,93) / (34,34,35); arm (104,106,108) / (45,45,49) sat 9.
- Lantern roof 21 px, glass 45: 0.47 (was 0.68); glass 1.0 tall per wide.
- Globe body (245,228,199), core (254,239,217), 0.45 diameter. Clip 19%. Head minus paving +29.
- Unlit glass (237,226,208).

**The two tricks**
1. Negative blue: not acceptable. It subtracts blue from the sky-filled shadow: the stains.
2. Hardcoded sun in metal: not acceptable. Breaks when a lamp turns.

Caller's plan is the better choice. user_10 is a bright day with soft warm sun, not dusk. Its lanterns are knee-high; glow reaches one lantern height, +0 L on sunlit gravel, +8 to +13 beside shade, colour (+8,+9,0). A 4 m head is ten times farther from the ground: no visible pool by day. Keep heads lit.

**Round 2 mistakes:** 1 partly. 2 not. 3 fixed, by hack. 4 fixed. 5 fixed. 6 fixed. **Regressions:** orange stains; sun-baked shader.

**Charm:** globe 7.5, lantern 8.

**FINAL-ROUND OPEN MISTAKES**
1. Stains: delete the negative light; shadow beside base renders (141,109,82) within 8, sat under 45.
2. Pool: drop it; lit minus unlit paving 0 to +6 L, ratio 1 : 0.9 : 0.7, never negative.
3. Metal: one neutral base, no sun term; lit (98,98,98), shade (40,41,45), sat under 15; same turned 180 degrees.
4. Lantern roof 0.40 of glass; glass 1.1 tall per wide.

**Keep:** height, pole, collar, base, crook, globe core, panel RGB, bars, low roof, unlit glass.

**Lesson:** light only adds; never bake the sun into a material; by day a tall lamp gets a lit head, no pool.

Expected after one small round: 86%.

Not checked: town scale, rotation.

## Street lamp, round 4, final (26 Dec)

**Closeness: 86%. Town-ready.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and proportion|25|22|Roof near target.|
|Materials and colour|20|18|Hacks gone; tops blue.|
|Lamp head and glow|25|22|Unchanged.|
|Grounding|10|8|Stains gone.|
|Edges and bevels|10|8|Clean.|
|Readability at town size|10|8|Lantern still faint.|

**Measured**
- Stains: gone. Max sat 68 (was 100), densest 9 px cell 13 px (was 67).
- Shadow beside base: mean (178,136,99) sat 44; core (155,113,77) sat 51; paving sat 23.
- Paving near minus far: globe -0.8 L, lantern -3.4 L. No pool.
- Metal lit/shade: pole (99,97,94) sat 5 / (31,31,33) sat 8; roof (107,112,115) / (63,71,77) sat 18; cap (102,105,105) / (25,33,40) sat 39; arm (102,107,109) / (32,36,40) sat 20.
- Lantern roof 22 px, glass 50: 0.44; eave pitch 25 degrees; glass 1.14 tall per top width, bottom 0.55 of top.
- Clip: both 18%.
- 300 px: globe head +33 over paving, lantern +14 to +22; lantern centre pixel is a bar (L190).

**Verdict:** matches the forecast; one clean family.

**Round 3 mistakes:** 1 fixed. 2 fixed. 3 partly (no sun term in lamp.py; tops over sat 15). 4 partly (0.44 not 0.40; 1.14).
**Regressions:** pole shade L31 (was 42), shaft flatter. Lantern paving -3.4.

**Charm:** globe 7.5, lantern 8.5.

**FINAL OPEN MISTAKES**
Visible at town size:
1. Lantern head: panels (250,236,206), bars 0.6 of width; head +25 over paving.
2. Pole shade: (40,41,45).
3. Shadow core, shared rig: (146,116,92), sat under 40.

Close-up only:
4. Cap shade: (32,36,40), sat 20, as arm.
5. Roof 0.40 of glass; glass bottom 0.7 of top.
6. Clip under 10%; core peak 250.

**Keep:** height, pole, collar, base, crook, globe core, bars, finial, low roof, clean shadow.

**Lesson:** check a lit head against the surface behind it at town size, not against the backdrop.

**Reuse:** lantern is the default on streets and squares; globe at corners and parks. Heads lit by day, no pool.

**Past 90%:** brighter lantern panels, fluted base and collar rings, a rotated render.

Not checked: rotation, unlit render (none for round 4), town scene.

## Ground kit, round 1 (26 Dec)

**Closeness: 57%.** Hand boxes; user_01 scale from a door (11.4 px/m, ±25%).

|Area|Weight|Score|Why|
|---|---|---|---|
|Road, markings|20|13|Paint speckled; seam.|
|Pavement|15|7|Narrow, tiled, pink.|
|Kerbs, edges|15|10|Dark joints.|
|Grass|20|9|Tufts on bare mat.|
|Proportions|15|8|Pavement 0.2 of road.|
|Lighting, grounding|5|4|Cooler.|
|Toy finish|10|6|Tiles, not clay.|

**Measured (user_01 / ours)**
- Road lit: (100,104,108) to (105,116,121) / (101,103,106). Grain std at 14 px/m: 2.2 / 0.9.
- Markings: user_01 has NO centre dashes or zebra: pale edge bands on kerbs, one stub (0.25 to 0.45 of road width), a kerbed roundabout island. Ours: line 0.045 of road, dash 1.4 m, gap 1.0 m, bars 0.45 x 2.2 m.
- Paint std: clean / 9.5 (even flecks). Road width: 4.9 to 6.3 m / 5 m. Pavement: 1.8 to 3.5 m / 1.05 m.
- Pavement: lit (189,187,172), tile std 0.4 / slab (206,188,167) std 4.7; herringbone (222,191,167), sat 55, std 8.7.
- Kerb: 0.2 to 0.3 m band, (214,200,183), no joints / 0.30 x 0.16 m, (228,217,205), joint std 20.
- Corners: slab radius 3.5 m / bend 1.5 m, lawn 0.35 m.
- Grass: median (61,76,53), bright (137,149,114), std 8.7 / lit (97,104,63), shade (46,55,32), std 15.8. Tufts: unreadable (under 0.09 m) / 0.12 to 0.2 m.

**Answers**
(a) Reference: smooth flocked carpet, soft mottling, slab rim as edge. Ours: cover over 90%, blades 0.05 to 0.08 m, mat within 10 L of tips, mottle ±12 L over 2 m.
(b) Neither: near-plain warm slab, joints 6 L darker. Herringbone for squares only.
(c) Colour right; grain to std 2; wear at ends; dashes fat.
(d) Size fine; joints dark.
(e) Road 5.5 to 6 m, lane 4 m; pavement 2.5 m; kerb 0.25 x 0.13 m; junction radius 1.5 to 2 m.
(f) Roundabout island, planted verges, forecourt aprons. No drains, bays or bollards.

**OPEN MISTAKES**
1. MUST Grass: std 7 to 10 at 14 px/m; no mat visible.
2. MUST Pavement width 0.45 of road.
3. MUST Slab: lit (200,192,176), sat under 25, tile std under 2.
4. MUST Paint: std under 4; wear under 5%, at ends.
5. Herringbone: (212,198,182), sat under 30.
6. Kerb joints: 8 L under top, not 40.
7. Dashes: width 0.03 of road, dash and gap 1.8 m.
8. Road: hide the seam.

**Keep:** asphalt colour, kerb profile, rounded bend, zebra layout, lawn edging.

**Biggest lever:** dense flocked grass.

**Lesson:** judge ground texture downscaled to the reference's px/m; detail at 72 px/m is speckle at 14.

Not checked: rotation, town scene.

## Ground kit, round 2 (26 Dec)

**Closeness: 71%** (was 57).

|Area|Weight|Score|Why|
|---|---|---|---|
|Road, markings|20|15|Grain right; zebra loud.|
|Pavement|15|9|Wide now; olive; tiles.|
|Kerbs, edges|15|10|Joints fixed; fat band.|
|Grass|20|15|Dense; too yellow.|
|Proportions|15|12|Zebra, band oversized.|
|Lighting, grounding|5|4|Same.|
|Toy finish|10|6|Crisp maquette, not clay.|

**Claims:** all true (grass 98.1%, (98,106,62), std 9.5; slab (201,192,176); paint std 1.0; road 2.2) except slab joints: 11 to 21 L at full size. Kerb joints not measurable.

**Answers**
(a) My round 1 target was wrong. user_01 lit pavement, 5 spots: (158,140,127), (166,150,132), (174,157,137), (194,172,150), (218,183,155): hue 27 to 33, R−G equals G−B. Ours: hue 38, R−G 9, G−B 16; shade (89,91,82), hue 74, green. user_01 pavement is 0.70 to 0.88 of its rim (247,231,207). Target (203,186,167) = 0.83/0.80/0.76 of our plinth (244,231,220).
(b) user_01: ONE pale band, 0.25 to 0.4 m, L 200 to 230, dark line (L 90) at the road. Ours: band L 224 + kerb L 216 = 0.42 m.
(c) Bar 0.45 x 2.2 m = 0.26 x 1.26 body heights; paint L 224, above kerb. Shrink.
(d) Std, mottle (±7 L), edge right. Hue 70, sat 44; user_01 hue about 100, sat 17 to 25.
(e) Neither: L 104.5 / 103.8; R−B −4 / −9 to −20. Keep.
(f) Flag 0.6 x 0.4 m; joints 11 to 21 L. user_01 shows none.
(g) Not yet: sharp grooves, cool pavement.

**Round 1 mistakes:** 1 fixed. 2 fixed. 3 partly (my target). 4 fixed. 5 partly. 6 fixed. 7 unseen (no dashes). 8 fixed.
**Regressions:** edge band fattens kerb; pavement shade green; paint brighter than kerb.

**OPEN MISTAKES**
1. MUST Slab: lit (203,186,167); shade hue under 40.
2. MUST Kerb: drop painted band; pale width under 0.30 m (0.055 of road).
3. MUST Zebra: bar and gap 0.35 m, length 1.6 m; paint (218,208,198), 8 L under kerb top.
4. Grass: lit (90,107,76), sat under 32.
5. Slab joints: under 5 L at full size; flag 0.45 x 0.30 m.
6. Herringbone joints: under 12 L (now 58).
7. Block edge: dark step (L 67 to 85) above the plinth; run paving flush.

**Keep:** asphalt, grass density, kerb profile and joints, pavement width, lawn edging, clean paint.

**Biggest lever:** warm pavement colour.

**Lesson:** sample a reference colour in 4+ lit spots, as a ratio to its own rim.

**Expected after round 3:** 80%.

Not checked: dashes, rotation, town scene.

## Ground kit, round 3 (26 Dec)

**Closeness: 80%** (was 71).

|Area|Weight|Score|Why|
|---|---|---|---|
|Road, markings|20|16|Zebra right; bend dash wrong.|
|Pavement|15|11|Colour right; blank.|
|Kerbs, edges|15|12|Slim band; seam.|
|Grass|20|17|Slightly green.|
|Proportions|15|13|Brick square pale.|
|Lighting, grounding|5|4|Same.|
|Toy finish|10|7|Cast; crisp edges.|

**Claims:** true: slab (203,185,165) hue 31, shade hue 32 to 36; kerb 0.20 to 0.24 m; zebra 0.34/0.33/1.54 m, paint 7 L under kerb; grass (89,106,76), std 9.1, 98.3%; slab joints 5 to 11 L; no dark step. Off: near gutter L 97 to 101; herringbone joints 11 L; far kerb 0.24 to 0.31 m pale plus 0.14 m face at L 115 to 175: 0.42 m, not 0.5.

**Answers**
(a) Too plain. Ours: patch std 0.9; 1 m block means differ 1.3 L. user_01: patch std 3.2, block std 8: soft drift, darker near kerbs, no tiles.
(b) Lit face fine: seam −14 L; face 227 vs top 184 = 0.81. Shade seams −15 and −30 L: too strong.
(c) Remove. Straight dash 0.17 to 0.23 x 1.70 m; user_01 about 0.3 x 2.5 to 3 m, greyer.
(d) Right; 7 bars fine (4.4 m).
(e) Yes: (215,202,186), 17 L above the slab.
(f) No: face is mid-tone.
(g) user_01 lit lawn (79,89,71) to (89,96,76), sat 18 to 20. Ours: G 10 high.
(h) Nearly. Separators: flat pavement; unrounded edges.

**Round 2 mistakes:** all 7 fixed; 5 overshot to blank.
**Regressions:** blank pavement; pale brick; bend dash; shade seam.

**OPEN MISTAKES**
1. MUST Pavement: 2 to 4 m tone drift ±6 L (172 to 196); 8 L darker within 0.3 m of kerbs; patch std 2 to 3.
2. MUST Brick: (192,168,146), 0.94 of slab L; tone steps under ±4 L.
3. MUST Dashes: none on bends; straight 0.22 x 2.2 m; paint (216,208,198).
4. Seam: one, under 8 L both faces; top edge radius 0.06 m.
5. Grass: (90,100,74), sat 26; ±5 L drift.
6. Far kerb height 0.10 m (now 0.14).

**Keep:** asphalt, slab colour, kerb width, zebra, grass density, pores, lawn edging.

**Biggest lever:** pavement tone drift.

**Lesson:** replace a removed detail with the reference's low-frequency variation; blank is also wrong.

**Expected after round 4:** 85%. No 5th round alone; judge in the town scene.

Not checked: rotation, town scene. user_01 dash size: blurry zoom.

## Ground kit, round 4, final (26 Dec)

**Closeness: 86%** (was 80).

|Area|Weight|Score|Why|
|---|---|---|---|
|Road, markings|20|18|Dash right.|
|Pavement|15|12|Weak drift.|
|Kerbs, edges|15|13|Seams gone.|
|Grass|20|18|Colour right.|
|Proportions|15|13|Brick vanishes.|
|Lighting, grounding|5|4|Same.|
|Toy finish|10|8|Crisp edges.|

**Claims:** true: slab (202,184,164); patch std 2.5; kerb side −9 L; brick (191,172,149) = 0.93, joints 10 L; dash 2.1 to 2.2 x 0.23 m, none on bend; rim seamless; grass (88,96,71) sat 25. Drift patch-mean std 3.4 (user_01: 8). Far kerb face 0.08 to 0.10 m, not 0.10 to 0.13. Gutter L 75 to 85 but 0.03 to 0.05 m wide: hairline, keep. Kerb 0.09 m: step 1.2 px at town size; reads by pale band (+36 L slab, +116 road). Never lower.

**Answers**
(a) Worth having, squares 6 m up. Now −13 L, pattern std 1.8: gone. My 0.94 spec was wrong.
(b) Natural; weak.
(c) Fine.
(d) Yes.
(e) Survive: zebra, kerb line, grass, dash. Gone: brick square, joints, pores, drift.

**Round 3 mistakes:** 1 partly; 2 fixed, spec wrong; 3, 5, 6 fixed; 4 fixed, radius partly.
**Regressions:** brick square unreadable. Road blotch −10 L at bend = lamp-head shadow, not kit.

**FINAL OPEN MISTAKES**
Town size:
1. Brick: (182,160,137) = 0.87 of slab; 0.30 m border (215,202,186).
2. Drift: patch means 174 to 194, 3 to 4 m waves.
3. Dashes: runs of 3 up, 2.2 m dash, 3.3 m gap; none on arms under 8 m.
Close-up only:
4. Far kerb joint at bend: 2 px at L 29 to 43; lift to 85.
5. Far grass patch lacks the 0.10 m pale edging.
6. Bricks in rows, not herringbone.

**Keep:** asphalt (101,103,106), paint (217,209,197), zebra, slab colour, kerb top 0.22 m, gutter, grass, rim.

**Lesson:** a tone step under 15 L vanishes at 14 px/m; town-size features need 20 L or a hue shift plus a 0.3 m border.

**Reuse: USE.** Road 5.2 m kerb to kerb; pavement 2.0 to 2.2 m; kerb 0.09 m high; zebra 7 bars; brick for plazas and forecourts; grass as edged verges and lawns.

**Past 90%:** mistakes 1 to 3, edge radius 0.06 m.

Not checked: rotation, town scene.

## Sign pill, round 1 (26 Dec)

**Fit: 53%.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design, proportion|25|9|Billboards.|
|Type|20|12|Clean; slabby.|
|Colour, materials|20|8|Dark, foreign hues.|
|Town legibility|15|13|All five read.|
|Mounting, grounding|10|5|Lollipop; brown.|
|Edges, bevels|10|6|Dark outline.|

**Measured:** pill 2.66 to 4.55 x 0.86 x 0.225 m = 1.5 to 2.6 adults, 0.89 to 1.52 of the 3 m box; top 3.23 m. Cap 0.45 m = 26.7 px, 6.7 at 300. Letter contrast: cream 178, plum 118, teal 96, coral 81. Pill vs paving: cream +16 (vanishes), coral −59, plum −88, teal −95. Coral S 57, chroma 132 > refs' p99 (116 to 123). Teal S 49, plum S 43: under refs' p95 (51 to 55) but V 64; plum hue covers 0.00% of all four refs, teal 0 to 0.2% of user_01/10. Pastel = S under 30, V over 85: all three fail. Padding 0.43 m each end (0.96 cap). Dot 0.34 m = 0.76 cap. Post 0.21 m = 0.24 pill height, 15 px; lamp 14. Rim 0.055 m, −28 to −57 L.

**Answers**
(a) Confirmed. Cap 0.38 m (5.6 px; floor 0.36), pill 0.66, thick 0.10, max 2.6 m. Longer names: two lines, same cap.
(b) Half right: loud by darkness and hue, not saturation alone. Yes, ONE face.
(c) Confirmed: (55,45,37), (51,34,20); extrusion 0.13 cap, stem 0.22.
(d) Confirmed: (57,45,35) S 39; lamp (61,59,57) S 7.
(e) Default: fascia-mounted pill above the door, as user_04/05. No building: low two-leg sign, top 1.5 m.
(f) 0.89 of roof width, +39% height, 0.22 m from edge: billboard. Move to fascia.
(g) Reads as record light or bullet.

**OPEN MISTAKES**
MUST:
1. Size: answer (a); width at most 0.55 of facade.
2. Mount: fascia, 0.05 m stand-off; no 2.8 m post.
3. One face (246,240,232), letters (70,68,72), contrast 172. Theme only in dot and sides: coral (244,196,180), teal (178,216,212), lilac (212,198,232), cream (244,234,218).
4. Letters: semibold (stem 0.17 cap), extrusion 0.05 cap, bevel 0.006 m.
5. Legs: (61,59,57), 0.07 m.
6. Rim: −12 L, not −57.
7. Dot: 0.55 cap, gap 0.45 cap: (205,125,104), (96,160,158), (150,122,184).

**Keep:** stadium shape, auto width, equal padding, no emission, clay finish, cream theme.

**Biggest lever:** put it on the building.

**Lesson:** legible town text needs a 0.36 m cap, so name signs are building signage, never street furniture.

Not checked: optical padding on four signs; bevels under 0.02 m (close view is soft); town scene.

## Sign pill, round 2 (26 Dec)

**Fit: 71%.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design, proportion|25|15|Sized right; boards.|
|Type|20|14|Slimmer; staggered rows.|
|Colour, materials|20|15|Pastel; merges with wall.|
|Town legibility|15|12|Reads; 5.6 px.|
|Mounting, grounding|10|7|Fascia; crowds roof, door.|
|Edges, bevels|10|8|Soft rim.|

**Builder's numbers:** all confirmed. Added: contrast at 300 px 134 to 151; face vs wall (242,227,214) +7 L.

**Answers**
(a) Rule (1). One line always: cap 0.38, pill 0.66 high, at most 3.4 m and 0.57 of the facade, so facades 6 m or more. Names: 9 characters with dot, 11 without. In SF Pro, dot 0.70: My Studio 3.31 m, Say Hello 3.15, Mimi's Poha (no dot) 3.37.
(b) Centred already (540 vs 543 px). Top margin 0.08 m against 0.92 at the sides; the 0.12 m door gap is hidden (depth hides 0.18). Rule: centred over the door; underside 0.30 m above the door head; 0.30 m or more to the roof.
(c) Not enough: dot 5 px at 300; side a 1 px line. Dot 0.70 cap. No underline: only 0.14 m under the baseline.
(d) Yes: +7 L, rim 7 L under the wall; only the shadow separates. Theme edge 0.03 m wide (now 0.012); stand-off 0.08.
(e) Extrusion, bevel, baseline fine; kerning loose (by eye). "My" and "Say" sit 0.19 m right of centre: the dot reads as a badge.
(f) Height, legs fine. But 1.2 m boards on 0.30 m stubs; Mimi's 3.63 m = 2.07 adults: hoarding.
(g) Generic (Windows dialogs). SF Pro Display Semibold is installed: stem 0.174, 4% narrower.

**Round 1 mistakes:** 1 partly (Mimi's 3.63); 2 fixed; 3 partly (teal S 12, lilac S 10: grey); 4 to 7 fixed.
**Regressions:** two-line boards; door overlap; cap 6.7 to 5.6 px.

**OPEN MISTAKES**
MUST:
1. Boards: rule (a).
2. Placement: rule (b).
3. Low sign: one line, top 1.25 m, at most 2.8 m, no dot; longer names need a building.
4. Wall merge: (d).
5. Dot 0.70 cap, gap 0.40.
6. Sides: teal (178,216,208), lilac (208,192,230).
7. Font: SF Pro Display Semibold.

**Keep:** one cream face, letter colour, rim, extrusion, legs, stand-off pins, equal padding.

**Biggest lever:** one line always.

**Lesson:** a pill is one line; a name that wraps gets shortened, never a taller sign.

**Expected after round 3:** 84%.

Not checked: kerning measured; real buildings; SF Pro in Blender.

## Sign pill, round 3 (26 Dec)

**Fit: 79%.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design, proportion|25|20|One line; "y" on border.|
|Type|20|15|Tighter; still Segoe.|
|Colour, materials|20|16|Cream band = paving.|
|Town legibility|15|12|Contrast down.|
|Mounting, grounding|10|8|Legs 1 px.|
|Edges, bevels|10|8|Letters shallow.|

**Builder's numbers:** confirmed by pixels: widths (3.34, 2.71), cap, +5.6 to +7.2 L, band 0.036 m, band colours, dot 0.24 × 0.27, offset 0.00, name limits. JSON only: door, roof, heights.

**Answers**
(a) Neutral, not designed. Figtree 700 (installed, free): stem 0.189 cap, My Studio 3.42 m, Mimi's Poha 3.44.
(b) Yes, thin: stem 0.91 px; fascia contrast 111 to 117 (was 134+). Segoe Bold: 1.25 px, counters 1.84 px, My Studio 3.47 m: no. Figtree 700: 1.07 px.
(c) 3.45 m = 0.575 of 6 m: harmless. Low 3.0 m = 1.7 adults: fine; My Studio 2.95, About Me 2.94.
(d) No. Dot 6 px (3 × 4); edge 40 to 90 px, 1 px wide. A 4% tint moves RGB 1 to 4; 12% coral equals the wall. Colour the whole 0.055 m border.
(e) Close, yes. Legs 0.046 m = 1 px at 300: board floats. Cream face +31 L; its band (229,203,182) is paving (226,196,173).
(f) Lit: band −22 L, shadow −25 to −54 L: enough. Shaded (wall × 0.71): face +4 L, shadow gone; only the band is left.
(g) Letters 0.015 m proud (by eye); user_05 0.3 cap, dark sides.

**Round 2 mistakes:** 1, 2, 3, 5, 6 fixed; 4 partly; 7 not (accepted).
**Regressions:** fascia contrast at 300; "y" descender (0.128 m, room 0.078) crosses the border.

**OPEN MISTAKES**
Town size:
1. Theme: whole border in band colour; cream band (236,198,150).
2. Letters: Figtree 700; 0.04 m proud, sides 25 L darker; colour (48,50,60).
3. Legs 0.07 m.
Close-up:
4. Descender: pill 0.70, text up 0.03 m.
5. Board depth 0.14 m.
6. Coral band hue 15°, wall 27°: (244,180,170).

**Keep:** one line, placement, cap 0.38, dot, sides, face, padding (0.207 both), low height.

**Lesson:** check descender depth against the room under the baseline.

**Expected after round 4:** 86%. No 5th: test on a shaded building.

**Reuse:** fascia on lit walls 6 m or wider now; cream low sign and shaded walls after round 4.

Not checked: Figtree static weight in Blender; shaded wall; letter depth.

## Sign pill, round 4, final (26 Dec)

**Fit: 82%**.

|Area|Weight|Score|Why|
|---|---|---|---|
|Design, proportion|25|21|Descender clear; teal band heavy.|
|Type|20|15|Bolder, but soft and fused.|
|Colour, materials|20|16|Theme reads; teal loud, cream sandy.|
|Town legibility|15|13|Contrast up; "e", "a" fill.|
|Mounting, grounding|10|9|Legs visible.|
|Edges, bevels|10|8|Legs unbevelled.|

**Builder's numbers:** confirmed by pixels: width 3.39 m, ring colours, shaded +14 / −46, legs, ring, contrast (lit 192 to 201, shaded 169). Differs: sides 15 to 36 L darker. JSON only: descender 0.033, proud 0.04.

**Answers**
(a) Heavier, not better. Dark sides fuse with fronts: stroke 0.28 to 0.31 cap (round 3: 0.15; refused Segoe Bold: 0.22). "e", "a" counters closed at 300; "o" open. Grown Light: "e" aperture 0.062 cap (true 700: 0.115), corners rounded 0.05 cap. No halo in the pixels. Final: static Figtree 600 (fontTools 4.69 installed; stem 0.161, aperture 0.128). Fallback: Segoe Semibold with 0.04 m. Never Segoe Bold.
(b) Loud: saturation 54%, other rings 11 to 24%; badge (25,64,68) near black. Coral pale but readable: 134 theme pixels at 300 (was 3).
(c) Passes: face +14, letters 156 to 169.
(d) Fine; crude close.
(e) Still paving: (239,207,161) vs (226,196,173).
(f) Lit coral, lilac: user_05's world. Louder than round 3: ink × 2.9, teal.

**Round 3 mistakes:** 3, 4, 5 fixed; 1, 2, 6 partly.
**Regressions:** stroke weight, closed counters, teal.

**FINAL OPEN MISTAKES**
Town size:
1. Letter sides (104,104,120); stroke 0.22 cap at most.
2. Teal in shade: ring (108,150,143), badge (60,120,120).
3. Cream ring (243,214,140).
4. Font: Figtree 600 static.
Close-up:
5. Legs: bevel 0.1 of width.
6. Coral ring (244,180,170).

**Keep:** pill 0.70, placement, cap 0.38, ring, face, letter colour, depth 0.14, legs 0.07.

**Lesson:** dark extruded sides add to stroke weight in iso: judge front + side at 300 px, and theme colours in shade.

**Reuse:** fascia over the door, top 3.1 m, 3.45 m at most; low sign 3.0 m. One theme per building. Lit walls: coral, lilac now. Shaded walls and teal after fix 2; cream after fix 3.

**Past 90%:** fixes 1 to 4, plus a frosted face.

Not checked: descender by pixels; Figtree 600 in Blender.

## Sign pill, round 5, final (26 Dec)

**Fit: 86%**.

|Area|Weight|Score|Why|
|---|---|---|---|
|Design, proportion|25|22|Teal band calmer.|
|Type|20|17|Real Figtree 600; sides ghost close up.|
|Colour, materials|20|17|Teal calmer; cream near paving.|
|Town legibility|15|13|Counters open; contrast down.|
|Mounting, grounding|10|9|Unchanged.|
|Edges, bevels|10|8|Leg bevel unresolved.|

**Builder's numbers:** confirmed: front stem 0.13 to 0.16 cap (JSON label still says "Figtree Light"), ring, side, teal colours. Contrast, my method (face − p10 ink): lit 147 to 162, shaded 127 (round 4: 184 to 194 / 159). Not rendered: lit teal, shaded coral, shaded lilac.

**Answers**
(a) Yes, best of three. Counter openness at 300: 0.55 to 0.93 (round 4: 0.21 to 0.67). Shaded "Travel": front + side 0.225, reads by eye. Contrast drop fine; floor 120.
(b) No halo: sides 32 to 64 L darker than face; 2 to 6% of border pixels lighter, +5.6 L at most. Close up: grey ghost.
(c) Right rule. Lit teal: S 8, ΔE 12 from face: reads grey-white. Lit lilac: ΔE 17.5, marginal. Shaded coral: S 71, loud.
(d) Partly: ΔE 16.3 from paving (was 11.7; target 25.6).
(e) Calm. Loudest: coral badge, S 58.

**Round 4 mistakes:** 1, 2, 4, 6 fixed; 3, 5 partly.
**Regressions:** contrast; ghost sides close up.

**FINAL OPEN MISTAKES**
Town size:
1. Cream ring (243,214,140).
2. Lit teal ring (170,212,200), or shade only.
3. Coral badge (226,140,120).
Close-up:
4. Lit letter sides (160,158,168).
5. Legs: bevel 0.1 of width.

**Keep:** Figtree 600, tracking 1.0, pill 0.70, cap 0.38, depth 0.14, face, teal shade, coral ring, legs, rounded feet.

**Lesson:** choose a theme by the wall's light: test each ring lit and shaded at 300 px (ΔE from face 15 at least, S 40 at most).

**Reuse:** approved. Limits as round 4; about 9 characters, one line. Sunlit walls: coral, cream, lilac. Shaded walls: teal, lilac.

**Past 90%:** fixes 1 to 4, plus a frosted cool face.

Not checked: lit teal, shaded coral and lilac in a render; leg bevel.

## Map pin, round 1 (26 Dec)

**Fit: 62%**

|Area|Weight|Score|Why|
|---|---|---|---|
|Shape, proportion|25|17|Ratios match; too thick, turned.|
|Materials, colour|25|13|Cream, dirty side, S 50.|
|Town readability|20|12|Lost on lit wall.|
|Floating, grounding|15|8|No shadow below.|
|Edges, sprite|15|12|Clean alpha; shading baked.|

**Measured (ours / reference):** w/h 0.646 / 0.63; disc/head 0.55 / 0.57; width at 25% up 0.48 / 0.48; thickness 0.5 of head / flat; disc centre 0.41 / 0.31 from top. Pin 1.08 adult, 0.59 box; 29 × 19 px at 300, disc 10 px. Sprite: 234 × 362 in 512, padding 139/70/139/80, edge band 2.5 px, no dark fringe, no faceting.

**Builder's notes:** lit body (241,232,225), median (221,211,203); shade is (116,105,101), not (199,186,174), 17 to 20% of width. Against lit wall +3 L, ΔE 4.2 (not +11); sky +34; shaded wall +30 to +52. Turn confirmed: face 0.67 (square 0.82). Shadow 2.1 to 2.5 m off, −37 L, 0 L under the tip; misses the 1.2 m roof. Reference: (233,233,230), sides 13 L darker, tips touch. Shaded butter: not rendered.

**Answers**
(a) Square to camera, own soft light: every reference pin is.
(b) Found at 28 px; 2.4 m (36 px) safer; clamp 36 to 64 px.
(c) No outline. Sims markers: self-lit, saturated, none. Halo (60,50,70) at 20%, blur 0.15 of height.
(d) Opaque cool white (247,248,251): ΔE 11.9 from wall. Translucent would vanish.
(e) Flat; dot is 3 px. White symbol from 64 px. Four pastels; drop charcoal (L 83).
(f) 0.4 of height fine; cap 0.5 (lilac 1.15 detaches). Yes: blob 0.6 × 0.3 m, −20 L, shrinking 15% on the rise.
(g) Alpha ready; content not: sun and turn baked.

**OPEN MISTAKES**
1. MUST dark side: no part under (222,220,224).
2. MUST cream body: (247,248,251), R−B 0 at most.
3. MUST turn, sun, thickness: face 0.82; thickness 0.28 of head.
4. Shadow: contact blob; no sun cast.
5. Discs S 50, L 83 to 190: coral (216,146,130), teal (112,172,170), lilac (160,142,198), butter (214,178,128).
6. Recess crescent L 72: within 15 L of disc.
7. Height 2.4 m.

**Keep:** w/h, disc/head, taper, tip, satin gloss (highlight 0.4%), alpha, hover 0.4.

**Biggest lever:** a UI billboard, not a sunlit object.

**Lesson:** markers are UI: face the camera, light apart from the sun, separate from pale walls by cool hue and a contact blob, never a dark rim.

Not checked: discs in shade, other four sprites, motion.

## Map pin, round 2 (26 Dec)

**Fit: 77%**

|Area|Weight|Score|Why|
|---|---|---|---|
|Shape, proportion|25|22|Head round 1.009.|
|Materials, colour|25|17|No form.|
|Town readability|20|15|Lit wall ΔE 11; butter weak.|
|Floating, grounding|15|10|Blob detached.|
|Edges, sprite|15|13|Clean; wasteful canvas.|

**Builder's numbers:** confirmed, except core shading 5 L; paving −27 unverifiable (brick noise); thickness, ray flags unseen.

**Answers**
(a) Small reference pins are flat too (sides ±1 L). Ours: rim −4 L over 3%, no highlight, disc L 159 to 160 flat. Use: body (244,245,249); highlight oval 0.22 × 0.10 head width at 0.30 across, 0.10 down, peak 255; rim outer 8% falling to (226,229,238) lower right, (236,238,244) upper left; disc well: upper inner crescent 0.06 disc wide, disc × 0.91 (−14 L).
(b) Gap 0.37 of height reads detached. Hover 0.5 m, bob to 0.7 m; blob half-alpha 0.7 × 0.35 m, −18 L on every surface.
(c) No: 1.27 × 1.98 m on screen, behind front signs. Avoid rooftop signs.
(d) Found by the disc (ΔE 35); white edge faint (ΔE 10.7 to 11.1, +16 L).
(e) Calm; butter/coral ΔE 22.6 (others 44 up); butter/paving 15.5.
(f) None: disc 138 × 138.
(g) Pin: pivot at tip (0.5, 0.879) band 1.4 px, no fringe. Blob: peak alpha 102 gives −93 L on roofs (render −19); centroid 5 px high.

**Round 1 mistakes:** 1 fixed; 2 fixed; 3 fixed; 4 partly; 5 fixed; 6 over-corrected (1 L); 7 fixed.
**Regressions:** satin highlight gone; taper 0.456; halo never added.

**OPEN MISTAKES**
1. MUST form: highlight and rim as (a).
2. MUST blob: hover 0.5 m; composite at 0.2 opacity or re-bake; tint (70,58,66); centre it.
3. MUST disc well as (a), baked into the emission.
4. Lit wall: rim gives ΔE 13; add halo (60,50,70) 12%, blur 0.1 height.
5. Butter (224,194,116): coral ΔE 36, paving 28.
6. Taper 0.48; crop canvas to 0.08 height padding.

**Keep:** body hue, round head, disc ratios, alpha, 2.4 m, no sun shadow.

**Biggest lever:** shading painted onto the pin, not from scene lights.

**Lesson:** even lighting must not mean flat: bake a highlight, rim falloff and inner shadow into self-lit markers.

**Expected after round 3:** 87%. A 4th only as an in-page bob test.

Not checked: other three sprites, motion, pins in shade, real buildings.

## Map pin, round 3 (26 Dec)

**Fit: 85%** (round 2: 77%)

|Area|Weight|Score|Why|
|---|---|---|---|
|Shape, proportion|25|23|Head round 0.999; taper 0.481.|
|Materials, colour|25|19|Form present but stripe + arc; core flat.|
|Town readability|20|17|Butter fixed; edge ΔE 13 to 15.|
|Floating, grounding|15|13|Gap 0.21; paving blob faint.|
|Edges, sprite|15|13|Canvas, pivot right; halo composites wrong.|

**Builder's numbers:** confirmed, except upper-left rim is (235,238,244), not (241,242,246); highlight 0.23 × 0.14; paving −17 inside brick noise (sd 15 to 21); tip radius unverified. Close JSON for teal, butter: off-frame junk.

**Answers**
(a) Confirmed. Rim: flat plateau 16 px then 5 px step, 13% of radius, −7 L upper left to −15 lower right. Highlight: centre 0.79 R out, inside the rim, 3:1 arc, 63% clipped at 255 (my round 2 position: too near the edge). Core 245.1 top to tip. Fix as mistakes 3 to 5.
(b) Render: clean, warm (234,216,201), −13.5 L. Sprite in a browser: grey (223,210,201), −21 L, rim ΔE 12.6: dirty, no gain.
(c) Yes: crescent −14.3 L, 0.06 wide, lower lip +4.6.
(d) Grounded; roof −17 to −18; paving faint.
(e) Yes. Butter/coral ΔE 35.9, paving 31.
(f) Ship as marker. Rim is 1.5 px at 300 px. No 4th 3D round.
(g) Ready: pivot (0.499, 0.931), bob px correct, alphas identical. Add town draw scale 0.2945.

**Round 2 mistakes:** 1 partly; 2 fixed; 3 fixed; 4 partly; 5 fixed; 6 fixed.
**Regressions:** highlight clipped; stale pin_sprite_charcoal.png (512 px, not in JSON).

**OPEN MISTAKES**
Town size:
1. Halo: re-bake tint (120,84,60), peak alpha 0.09, giving (234,218,204), ΔE 14.2.
2. Paving blob: alpha × 1.5 (peak 0.18) on textured ground.
Close-up only:
3. Rim: smooth falloff over 35% of radius, no plateau; edge (228,231,240) lower right, (241,243,247) upper left.
4. Highlight: centre 0.50 R, oval 0.30 × 0.20 head width, gaussian, peak (252,253,255), no clipping.
5. Core gradient: (248,249,252) head top to (238,240,246) tip.

**Keep:** shape, disc colours, well, blob, hover, pivot.

**Lesson:** judge sprites composited as the browser does; rims and highlights need gradients, never plateaus.

**Verdict:** park the 3D. Fold 1 to 5 into the bob test as a sprite repaint: 90%.

Not checked: motion, shade, real buildings.

## My Studio, round 1 (26 Dec)

**Closeness: 58%. Verdict: far.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|7|Generic box.|
|Materials|20|11.5|One hue.|
|Interior glow and glass|20|11|Orange.|
|Props and vegetation|15|6.5|Grey cone.|
|Lighting, shadow, grounding|15|11|Hard.|
|Edges|5|3.5|Unmeasured.|
|Camera, backdrop, grade|10|8|Rig.|

**Measured** (ours / user_10)
- Wall lit (239,221,210) R-B 29 / (243,237,229) R-B 14; shade (138,138,137) / (160,164,165); ratio 1.62 / 1.45.
- Roof (216,205,195) sd 1.2 / (230,222,212); 22% of building. Skylight (219,196,171) sd 0.4.
- Wood lit (209,151,111), shade (146,104,73); deck (214,156,117) hue 24 / (201,149,94) hue 30. Slat pitch 4 px, 11 per door width.
- Glass (215,159,119), (202,150,102), hue 26-28 / (232,203,156), hue 34-37 (user_08 29). Near-clip 0%, 1.8% / 0.3%, 14.2%. Door glass (218,159,113) = deck.
- Tree (95,92,76) sat 11; bushes (72,117,54) hue 102 / pine (135,132,91). Lawn (88,96,70) L32; paving (227,197,174).
- p1 object 27 / 18.
- Door 89 px; wall 2.84 doors; person about 112 px (by eye).
- Sign 95% of free wall, touches canopy. Pin x 518; roof centre x 642; door x 490.

**Builder's notes:** confirmed; tree greyer; user_10 glow median 34-37.

**Answers**
(a) Generic. Do: roof terrace (glass balustrade, coral parasol, two chairs); blossom tree at front-right corner, crown 1.6 doors wide; coral door.
(b) Terrace pavers (230,222,212), cap (243,237,229), skylight real glass glowing gold.
(c) (243,237,229), R-B under 15, speckle sd under 2.
(d) Too fine, pink: pitch 8-9 px (0.2 door), grooves 25 L darker, lit (201,149,94).
(e) No. Monitor 1.6x facing glass, moodboard 2x, add desk lamp.
(f) Yes. Sign 0.6 of wall, 22 px above canopy. Pin over roof centre.
(g) Edged lawn (132,152,98), white kerb; stones 1.8x; blossom tree lit (226,180,186).

**OPEN MISTAKES**
1. MUST. Wall, paving, deck, cladding, door, glass all hue 22-28. Wall (243,237,229); paving (226,214,200); wood hue 30; glass hue 34-40.
2. MUST. Roof a plain plane: terrace per (a), (b).
3. MUST. Glass (232,203,156), near-clip 8-14% in side bay; door glass frosted, 40 L above wood.
4. Cone and bushes: blossom tree; bushes (120,135,80).
5. Lawn L32: L50-55, edged, 60% area.
6. Sign and pin per (f).
7. Door 125-130 px (1.15 person); wall then 1.9-2 doors.
8. Deck empty: bench, planter, bike. Slats per (d). Blacks p1 18-22.

**Keep:** bay massing, mullion rhythm, bookshelf, canopy, plinth.

**Biggest lever:** split the palette: white, honey, gold, coral, green, pink.

**Lesson:** when wall, floor, wood and glass share one hue the building reads as one material; separate hues by 8 degrees first.

**Expected after round 2:** 71%.

Not checked: edge roll px, stone skew, person facing.

## My Studio, round 2 (26 Dec)

**Closeness: 70%.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|10|Garden weak.|
|Materials|20|14|Grooves harsh.|
|Interior glow and glass|20|15|Door panel blank.|
|Props and vegetation|15|9|Sapling.|
|Lighting, shadow, grounding|15|11|Stray shadow.|
|Edges|5|3.5|Same.|
|Camera, backdrop, grade|10|8|Rig.|

**Builder's numbers:** confirmed within 4, except person 114 px (not 104); deck (203,141,78) sat 62 / user_10 sat 53; grooves 51 L; p1 18 in building box only.

**Answers**
(a) Crown 92x80 px = 0.74 door, ball; user_10 471x285, about 2.2 doors, flat. Shade (167,117,136) hue 337 / (165,132,131) hue 1. Trunk a straight stick. Use: crown 1.6 doors x 0.95, 5-7 clusters with gaps; lit (236,208,206), shade (172,134,132); trunk 0.9 door to a 3-way fork, 16 px tapering to 9, lean 8 degrees, (96,72,48).
(b) Ring ends x 599; bay cap starts 566. Scale 0.85, centre on door axis (x 466), span 392-545, 22 px above canopy.
(c) Yes: L237 sd 0.5, wall L234. Use (236,220,196), 14 L top-to-bottom gradient, one mid rail.
(d) Slab L224 on paving L212 is a patch; lawn 60 px deep. Garden bed twice as deep: 4 irregular stones 0.35 door, white kerb, the tree at its left third (clear of glass), 2 bushes.
(e) Too much: six objects; parasol and pin are twin discs. Parasol cream (244,236,226), coral trim; bike off-white.
(f) Keep front calm; the grey side wall is the blank one: upper window 0.9x0.45 door glowing (232,203,156).
(g) Chairs (88,56,36) L61: pale oak (226,200,170). Balustrade reads; rail L62 is a wire: (196,200,200).
(h) Partly; screen pale. Screen 1.3x, dark frame, 3 colour blocks.
(i) Fixed: R-B 15.

**Round 1:** 1 fixed; 2 fixed; 3 partly (door); 4 partly; 5 partly; 6 partly; 7 fixed; 8 partly (grooves).

**Regressions:** stray shadow blob at (850,1050), 24 L under floor; black side window (p1); dark chairs.

**OPEN MISTAKES**
1. MUST. Tree per (a).
2. MUST. Garden per (d).
3. MUST. Sign per (b).
4. Coral per (e); chairs per (g).
5. Door panel per (c); side windows per (f).
6. Grooves 25-30 L; deck (201,149,94).
7. Remove stray shadow; rail per (g).

**Keep:** terrace, skylight, herringbone, bay glow, bookshelf, swatch wall, bench, coral door, wall white.

**Biggest lever:** garden corner.

**Lesson:** size props in door heights off the reference first; a crown under 1.5 doors reads as a sapling.

**Expected after round 3:** 78%.

Not checked: edge roll, slat pitch, user_10 door px.

## Main character, round 1 (26 Dec)

**Closeness: 59%. Likeness: 4 of 10.** Gaps: hair ball; black strap beard with open mouth; high arched brows over white-ringed eyes.

Proportions 10/15 (head 0.23 H, sheet 0.18–0.22; shoulders 0.33 H, sheet 0.39–0.43). Face/hair 10/20. Hands/feet 6/10. Clothing 11/20 (notch lapel, ribbing). Materials 10/15. Pose 5/10 (stiff). Lighting 7/10 (forehead 0.57× lit).

**Measured (photo → render).** Hair width ÷ head width 1.08–1.13 → 1.26; side overhang 0.04 → 0.13. Hair above brows ÷ brow-to-chin 0.87 → 1.15. Fringe gap 0.22 → 0.16: fine, but even. Hair RGB 54,40,34 → 60,42,29: good. Beard 64,45,35 → 16,14,13; chin depth 0.33 → 0.12. Brow thickness 0.07 → 0.12; brow-to-eye 0.08 → 0.21; photo flat within 3°. Eyes: whites 0.17 wide; spacing 0.29 vs 0.40: close, not far. Skin 245,174,145 → 231,169,137: good. Shirt 196,180,167 → 214,195,173. Jacket ÷ shirt 0.30 → 0.50; sheet navy suit 0.37. Jacket length 0.32 H; sheet 0.35. Hands 0.11 H long. Watch dial white; photo black, steel. Ankle gap 0.025 H.

**Builder notes.** Height: walk figure 0.99 of townsperson; 1.03 not confirmed. Jacket lit 102–117. Hair excess understated. Rest confirmed.

**Answers.** (b) Yes, closed. (c) Brows thick enough, but high and arched; eyes too big, too close. (d) Lit 86,82,54; shade 58,56,36; darker reads black at 54 px. Trousers match at 0.92×. (e) Peak lapels 0.19 shoulder width, points up 25°; square shoulders 0.40 H; straight smooth sleeves; hem 0.36 H; no ribbing. (f) Full length, one break, no skin; shoes 110,52,24; sole 0.015 H. (g) Not large; flat: palm 1.5× thicker, fingers fused. (h) No: a dark blob among brights. Cue: static accent ground ring, 1.6× shoulders. (i) Yes: blazer open, relaxed, as sheet's navy suit.

**Open mistakes**
1. MUST hair: width 1.10× head, height 0.87, sides flush below temples, uneven fringe curls.
2. MUST beard 62,44,34; chin depth 0.33; closed smile arc 0.18 head.
3. MUST brows flat, 0.08 above eye centres; eyes dark dots 0.07, spacing 0.40.
4. Jacket colour as (d); smooth cloth.
5. Lapels, sleeves, hem as (e).
6. Shoulders 0.40 H; head 0.20 H.
7. Trousers full length.
8. Shirt 226,214,196, V 0.08 H deep; patterned pocket-square puff; black dial.

**Keep:** hair and skin colour, cream shirt, brown strap, wave, walk pose.
**Biggest lever:** hair silhouette.
**Lesson:** likeness lives in silhouette ratios: measure hair width and height against the face before detailing.
**Expected after round 2:** 70%, likeness 6.

Not checked: back view; sheet hand sizes; lapel width (by eye); shoes (not in photos).

## My Studio, round 3 (26 Dec)

**Closeness: 74%.**

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|10.5|Garden.|
|Materials|20|15|Lawn a carpet.|
|Interior glow and glass|20|15.5|Monitor cut.|
|Props and vegetation|15|9.5|Tree same size.|
|Lighting, shadow, grounding|15|12|Stray gone.|
|Edges|5|3.5|Same.|
|Camera, backdrop, grade|10|8|Rig.|

**Builder's numbers:** confirmed within 5, except blossom lit (231,201,192) hue 12, peach (user_10 hue 2); bike (235,223,214); sign left gap 5 px (0.08 m). Crown 92x86 px = 0.74 door; round 2 was 92x80: door-height targets were built as metres.

**Answers**
(a) Door 125 px. Total 118 px = 0.94 door; crown bottom 0.25. user_10: total 2.1 doors, crown 2.2 wide, bottom 0.8. Cap here: total 3.1 m (1.5 doors), crown bottom 1.25 m, crown 2.6 x 1.5 m; base 0.4 m toward the plate's left corner (2.15 m along front edge, 0.9 m in), lean 8 degrees outward. Crown edge x 344; bike starts 352.
(b) Bed over the right 2 m: 3 grass tufts 0.35-0.5 m (148,160,100), 2 boulders 0.45 and 0.3 m (214,204,192), cloud shrub 1.1 m at the end, ground lantern 0.35 m (255,226,170). No lamp.py (crosses glass), no mailbox.
(c) Yes: 0.3 m = 0.15 door, in an arc. 5 slabs 0.6 x 0.4 m, 0.15 m gaps, paving to bench.
(d) Calm (L233); balanced.
(e) Better.
(f) Sticker: 31 px, flat, black frame. 1.5 x 0.6 m, oak frame (150,108,70), 0.08 m reveal, one mullion, 14 L gradient.
(g) Cut, yes. Top 0.12 m below head; add coral (235,150,125) and butter (245,214,140) blocks 0.18 m. At 300 px only glow reads.
(h) 1 tree scale; 2 garden layers plus lantern light; 3 flat lawn and side wall. New: sticker window, peach blossom.

**Round 2:** 1 partly (size no); 2 partly; 3 fixed; 4 fixed; 5 partly; 6 fixed; 7 fixed.

**OPEN MISTAKES**
1. MUST. Tree per (a).
2. MUST. Bed per (b).
3. MUST. Path per (c).
4. Window per (f).
5. Monitor per (g).
6. Blossom lit (236,208,206), shade (172,134,132); lawn two tones 8 L apart; sign 0.12 m right.

**Keep:** round 2 list, door glass, parasol, oak chairs, grooves, landing, kerb, petals.

**Biggest lever:** tree at 1.5 doors.

**Lesson:** convert door-height targets to metres and px before building; compare px with last round.

**Expected after round 4:** 80%. Not the last.

Not checked: sign-canopy gap, fork.

## Main character, round 2 (26 Dec)

**Closeness: 61%. Likeness: 5 of 10.** Gaps: ginger slab beard, no moustache; brows fused to eyes (angry); fringe drips hide forehead.

Proportions 11/15. Face/hair 10/20. Hands/feet 5/10 (worse). Clothing 12/20. Materials 10/15. Pose 6/10. Lighting 7/10.

**Builder numbers.** Confirmed: hair width 1.06; fade 38,27,23; mouth 0.22; jacket lit 75,71,45; shirt 213–224; height 1.03. Wrong: beard lit 135,80,50 = 2.3× hair (59,41,27); hair height ≈1.0; solid chin 0.09; eyes 0.055; trousers 41,40,27; lapel 28,30,24; head 0.22 H; shoulders ≈0.37; V 0.16 H.

**Answers** (W face width, F brow-to-chin). (a) Reference: cheek line straight from ear-lobe top (0.50 F down) to 0.05 W outside mouth corner (0.60 F); sideburn 0.06 W merging into side hair; moustache 0.08 F thick, 0.44 W wide, shallow chevron, tips at mouth-corner level; bare gap 0.10 W to cheek beard; 0.03 W strand joins tip to chin; soul patch 0.15 W × 0.04 F, bare notches beside; chin band 0.16 F, darkest; neckline rounded, 0.03 F under jaw. Colour: chin = hair (62,43,30); moustache 72,47,36; cheeks ≤85,58,42. Shell ≤0.01 W, feathered edge. (b) one hair colour; curls overhang 0.03 to ear-top, scalloped; thin bevelled shell below, no loose balls. (c) Brows 0.07 thick touch eyes. Set 0.05 thick, centre 0.12 F above eye centre (skin gap 0.04), flat; eyes 0.075 W. (d) Yes: ~25 spheres → 8–10 flattened S-lobes; drips reach brows: three rounded curls, lowest ≥0.12, mean 0.20. (e) Nose fine; ears flattened discs. (f) smooth-shade, bevel, lapel ≥60,57,37; V 0.08 H. (g) sink to knuckles, show thumb and watch; hanging hand shade 102,51,19 → ≥140,95,70. (h) 60 px: suit reads; head one dark cap (67,46,30): not him yet.

**Round 1 mistakes.** 1 partly (fringe worse). 2 partly (colour worse). 3 partly. 4, 7 fixed. 5, 6, 8 partly. **Regressions:** ginger beard, lost forehead, bare chest, claw hand, lapel tears.

**Open mistakes**
1. MUST beard as (a).
2. MUST brows, eyes as (c).
3. MUST fringe, curls as (d).
4. Sides, back as (b).
5. Hands as (g).
6. Lapels as (f); pocket square one folded puff.
7. Head 0.20 H; accent ring.

**Keep:** hair width, skin, suit and shirt colour, trousers, low straight cheek line.
**Biggest lever:** beard.
**Lesson:** measure colour on lit pixels; the median hid a beard 2.3× brighter than hair.
**Expected after round 3:** 71%, likeness 7.

Not checked: front-on shoulders, hair height.

## My Studio, round 4 (26 Dec)

**Closeness: 78%**.

|Area|Weight|Score|Why|
|---|---|---|---|
|Design and charm|15|11.5|Tree, path.|
|Materials|20|15|Lawn, gravel.|
|Interior glow and glass|20|16.5|Monitor, window.|
|Props and vegetation|15|11.5|Puffs, stick trunk.|
|Lighting, shadow, grounding|15|12|No lantern pool.|
|Edges|5|3.5|Same.|
|Camera, backdrop, grade|10|8|Rig.|

**Builder's numbers:** confirmed within 6 (crown 168 px wide, blossom, tufts, shrub, lantern, slabs, glow, blocks, sign 3 px), except tree height 195 px = 1.56 doors, not 218; boulders (222,207,192); oak (148,108,69). Blossom hue 356 (user_10 10): lilac.

**Answers**
(a) Confirmed. Six puffs, no branches or gaps. Trunk 10 px = 6% of crown width, unforked (user_10 8%, forked). Crown hides the walker below y 637 (shins): move to the left paving, 1.7 m left of the trunk.
(b) Confirmed. 20% of the garden, boxed by its own kerb; gravel (187,172,152) is 35 L under paving.
(c) Confirmed. One tone, median (120,134,72), fibre contrast 70 L; darkest large area.
(d) Good: 5 slabs 0.58 m, arc to bench; reads at 300 px.
(e) Upper window fixed: oak frame, mullion, 22 L gradient. Wall window is a 6 px sliver with a black edge (51,32,5).
(f) 1 tree structure; 2 ground (user_10: gravel, rocks, light pools); 3 glazing 60% of user_10's facade, here the bay only.
(g) One garden-only round reaches 81-82%; ceiling 83%. Then park.

**Round 3:** 1 partly (size yes, form no); 2 partly; 3 fixed; 4 fixed; 5 fixed; 6 partly (lawn no; sign 0.06 of 0.12 m).

**Regressions:** walker's legs hidden.

**OPEN MISTAKES**
Visible at town size
1. Crown: 3 puffs 0.7x size, 0.15 m gaps, fork trunk at 1.3 m, base 0.2 m wide. Blossom mid (225,190,180).
2. Bed: remove inner kerb, extend to 3.5 m along the front; gravel (226,214,202).
3. Lawn median (146,160,100), shade (112,126,70).
4. Walker per (a).
Close-up only
5. Lantern pool: gravel within 0.4 m to (245,225,195).
6. Wall window edge to oak (148,108,69); petals 0.04 m.

**Keep:** round 3 list, tree size and place, path, upper window, monitor, tufts, boulders.

**Lesson:** scaling a prop up exposes its build: recheck silhouette gaps and trunk ratio, and what it now hides.

**Verdict:** not final; one garden round, then lock.

Not checked: roof, rail, bike.
