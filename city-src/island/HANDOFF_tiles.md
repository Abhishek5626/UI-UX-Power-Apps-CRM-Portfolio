# Paving tiles hand-off (30 Dec)

Element: stone paving on all 4 islands, island/island.py `tile()` + `shell()`.

## What changed
- Flat 1.4 m quads with printed lines -> real slabs: `tile()` = top quad + 2-step quarter-round bevel (5 cm slabs, 3 cm setts) + side wall down 10 cm; AO bake darkens every groove.
- Grid 1.2 m with size mix (about 12% 2x2, 25% 2x1, 18% 1x2, rest 1x1), 6 cm grooves, top jitter +-4 mm.
- Paths (not studio): the flat 2 cm path strip is gone; the loop is laid as 0.6 m setts in path stone (PATHV, +-6%).
- Colour: PAVE = 3 bases x (1.0, 0.93, 1.07, 0.86 accent ~8%); PAVE[0..2] are the old three (bridges/terraces unchanged).
- Joint plane + core top moved TOP-0.02 -> TOP-0.07; JOINT #A3947B -> #8F806A. Walk floor (TOP), outlines, ramps, colliders unchanged.
- Tiles use their own random stream (seeded by island id), so other props did not move.
- Paving tris: 32.1k over all 4 islands (his one island = 48.6k). Scene 129.5k -> 155.3k.
- Backup of pre-tiles source: final/tmp_blender/island_pre_tiles.py.

## Checks
- Pairs: final/parity/raw_bld/t1 (round 1), t2 (round 2); crops pair_d.jpg / pair_m.jpg in each.
- fps probe: island/tools/fpsprobe.sh (headless, muted, port 9468).
- Results: see the bottom of this file.

## Results (07:15)
- Round 1 (t1, 1.1 m grid, 3 cm bevel, +-3% colour, 41.4k tris): auditor 5/10 (his 8). Gaps: grooves thin/faint with no lit edge, colour too uniform, uniform square grid.
- Round 2 (t2) fixed all three: 5 cm bevel, 6 cm grooves 10 cm deep, +-7% + accent slabs, 1x1/2x1/1x2/2x2 mix. Baked, shrunk, shot, cropped (t2/pair_d.jpg, t2/pair_m.jpg). NOT yet audited or looked at (helper hit its context limit).
- fps before: 130/129 desktop, 130/130 phone (headless). After round 2: 1440x900 load fps 129;1440x900 look fps 130;390x844 load fps 129;390x844 look fps 130;

## Next step
1. Fresh auditor on t2/pair_d.jpg + t2/pair_m.jpg (LEFT his, RIGHT ours), same rubric; one look yourself at 0.5.
2. If still short: his slabs read paler/creamier (V~0.95) - that is the palette element (LIVELY_TEARDOWN section 5), not done here.
3. Not checked: walk on path setts in the live page (floor unchanged at TOP, should be fine); big slabs near building holes (5-point hole test).

## Round 3 (30 Dec, t3 + t3b) - size, colour, "clean premium" (user: ours read shabby/dirty)
- Slab tiles now own materials PAVE[3..14] (tile1..3 x 1.0/0.97/1.03/0.95), all soft=True (AO 0.85..1, no grime); PAVE[0..2] unchanged for bridges/terraces.
- Bases #FFE6C6 #F9DEBC #FFEBCE; jitter +-3%, accents 5% and only 5% darker; top jitter +-2 mm. JOINT #8F806A -> #C2B396 (thin clean line).
- tile(): one steep chamfer ring (top inset 4 cm -> z-0.065), 10 tris/slab (was 26); lit chamfer = bright cut edge.
- Grid 1.2 -> 0.85 m, grooves 6 -> 3 cm; orderly mix: 2x2 on a staggered 5-cell lattice, 2x1/1x2 on fixed diagonal rhythms (no random sizes). Path = one 0.85 m sett per cell.
- t3 tried 0.6 m: read ~0.7x his slab and busy grooves -> t3b 0.85 m.
- Paving tris 17.4k over 4 islands (was 32.1k). Pre-round source: final/tmp_blender/island_pre_t3.py.
- Measure script (hero bbox, FFT period, paving mean RGB on the t2 crop boxes): FFT period is noisy (harmonics), use eye/edge counts for size.
- t3b measured (phone, same view): paving mean RGB his 213,186,151 vs ours 214,186,149 (<1%); desktop his shot had the intro card up (zoom click missed), so desktop RGB not comparable. Slab edge / hero height by eye: his ~0.25, ours t2 0.58, t3 0.17, t3b ~0.25.
- Auditor (t3b crops): ours 4/10, his 8.5/10. Gaps: (1) slabs read smaller + brick-like vs his larger near-square slabs (auditor says 2x; my eye says equal - re-check with an edge count next), (2) too many hues (peach/cream/grey-lilac) - collapse to ONE base, +-3% lightness only, (3) joints/bevel too dark and strong - lighter joint, shallower chamfer, no edge highlight.
- Next: one base colour (drop #F9DEBC/#FFEBCE), JOINT nearer slab colour, chamfer drop 0.065 -> 0.03, drop 2x1/1x2 (keep a few 2x2) so it stops reading as brick.

## Round 5 step 1 (30 Dec) - his paving MEASURED from his live scene (TILES_REF.json)
- Method: muted headless Chrome port 9467, `Page.addScriptToEvaluateOnNewDocument` puts an `isScene` setter on Object.prototype -> catches his THREE.Scene -> traverse; positions read with getX (denormalised) x matrixWorld (geometry.applyMatrix4 clips quantised Int16 to +-1: do not use). Scripts were in the helper scratchpad (probe.mjs/dump.js/slabs.py), his geometry dump deleted after.
- Big finding: earlier rounds measured the wrong thing. His paving is NOT the 48.6k bevelled plinth (that top is plain cream #F3EDE3). The slabs are `island-seoul-flat` (17k tris, no vertex colours): plain BOXES, vertical sides, NO bevel, 3 cm thick, tops 1/2/4 cm above the cream ground (74/16/11%).
- Layout: ashlar ROWS (courses) along one axis, ~8 slabs per row, random lengths 0.40-0.91 m (median 0.63), row depths vary per row 0.19-0.57 (median 0.45), joints 4.3 cm, joints never aligned between rows except one 3-row feature band (light/base/light, aligned joints).
- Joints are LIGHTER than the slabs (cream ground #F3EDE3 shows through), no AO. The 3D look = real-time sun shadow from the 1-4 cm raised edges.
- Colours (flat, no jitter): #D3C8B6 58%, #DDD3C4 33%, #B9AD9B 9%.
- Hero 1.443 m (his) vs ours 2.975 m (1.75 x HS 1.7) -> x2.062: slab length 0.82-1.88 m (med 1.30), row depth x2.062 (med 0.93), joint 0.089 m, thickness 0.06, tops +0.02/+0.04/+0.08 above the joint plane.

## Next step (step 2, NOT done): rebuild in island.py
1. `tile()`: plain box: top quad at z + 4 vertical sides down to TOP-0.03 (10 tris), drop the chamfer ring.
2. `shell()`: replace the cell loop with rows: y from -HY, row depth = choice(his row list) x 2.062; in each row x from -HX - random(0, 1.3), length = uniform(0.40, 0.91) x 2.062; call the existing `put()` (keeps holes, outline, path test) with G_ = 0.0445; top z = TOP-0.02 + choice(0.02 74%, 0.04 16%, 0.08 11%) so most tops sit at TOP (walk floor unchanged); one 3-row aligned band in light/base/light every ~10 rows is optional.
3. Materials: slab mats PAVE[3..5] = #D3C8B6 / #DDD3C4 / #B9AD9B picked 58/33/9 (grep PAVE[ first: only PAVE[0..2] are used elsewhere, lines 986 and 1395), soft=True kept; JOINT -> #F3EDE3 and the joints plane + core top from TOP-0.07 to TOP-0.02.
4. Path slabs keep PATHV colour on the same row geometry.
5. Then run.sh -> shrink.sh -> tools/bldpair.sh t5, crops as t4b, PIL table his vs ours, fresh auditor, commit.
