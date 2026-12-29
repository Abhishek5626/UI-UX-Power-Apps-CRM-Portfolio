# Kit r5 hand-off (29 Dec ~22:05)
Done + baked + shot (120.9k tris: studio 28.8k / work 31.1k / travel 39.2k / brands 21.9k; shipped isl_*.glb 2.13 MB, island.glb 2.12 MB):
- RIDGE mat #8A8E94; kit hall ridge 0.55 x 0.18 m (was 1.7 x 0.34), ridge ends smaller
- dog_spot: kennel gone, mat + water bowl only, no collider
- matkas: POT #7A4A32 / neck #5E3826, radii 0.46/0.36 (was 0.34/0.26), wider collider
- studio_hall_kit: WALL ochre #EAB83E + frames #B88A36; pillars own PILL recol #8E2F26, scale 1.5 (was 2.6, ochre/red shared)
- big trees: kit_tree(2.9, 8.2) yellow s5.2, (-11.0, 8.4) green s4.6
- tools/shoot.sh: after Look around, glides the camera to each island (G.view='world' so it doesn't snap back to the hero) -> raw_kit/<d|m>_R/isl0..3.jpg + pairs look_kit_<d|m>_R_isl<n>.jpg (ref side = ref 02_lookaround; the ref has no per-island stills)
Pairs: final/parity/look_kit_{d,m}_r5.jpg, look_kit_{d,m}_r5_isl0..3.jpg; sheets sheet_kit_d_r5.jpg, sheet_kit_m_r5.jpg. r4 = intermediate (islands 1/3 mis-framed).
PARITY.md Look rows updated: no row is a match.
Facing check (from the r5 island shots, by eye at sheet size): McDonald's front faces camera; Say Hello hut door side faces camera-left; Starbucks/Nike show a sign face but their darker sides dominate -> NOT confirmed, check at full size.
Gaps: hall front wall in shade reads brown, not the ref's bright yellow lattice (try lighter ochre on the shaded front or a lattice-window kit piece on every front bay); green tree behind hall hidden (move to x -12, y 2..4 west side); welcome camera closer than ref (ref shows whole island, palace upper-left); work + travel islands over-treed vs ref (cut ~half the kit/blob trees there); lanterns still small at default zoom.
Not done / not checked: colliders of new trees and bigger jars not walked in the page; 4 MB total not re-measured with chars (glbs alone 2.13 MB).
Next: thin the trees on work/travel, move the green tree, brighten the hall front, re-bake (GATE=3 bash island/run.sh; bash island/shrink.sh), bash island/tools/shoot.sh r6.
