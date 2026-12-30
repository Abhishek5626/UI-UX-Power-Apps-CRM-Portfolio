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
