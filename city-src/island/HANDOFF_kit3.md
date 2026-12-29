# Kit r7 hand-off (29 Dec ~22:40)
Done + baked (119.1k tris: studio 29.5k / work 28.9k / travel 38.1k / brands 22.6k; island.glb 2.10 MB; no Traceback) + shot (shoot.sh r7):
- hall front: new lift_alb() keeps hue when lifting (plain clip turned the lattice lemon-grey); front_lift k 1.5. Live crop: ours front median (129,81,15) vs ref palace (145,97,0); r6 was ~(100,70,9). Reads golden yellow in sheet_kit_m_r7.jpg. Still ~10% darker than ref.
- lanterns: stone_lantern k 1.3 -> 0.85. Ref lantern = ~0.68 hero height; r6 ours was ~1.15 hero (too big relative to the 2.45 m hero), r7 ~0.7 by eye in d_r7 look.
- Starbucks/Nike: side_lift() lifts albedo 1.4x on faces with |nx|>0.7 (side walls) in kit_shop. NOT SEEN: d_r7 isl3 shot missing, m_r7 isl3 framed a bridge (camera code being changed by another helper).
- paving: 1.4 m slabs (was 1.8), straight grid (was running bond), joints 3 cm (was 5) and #D3C2A4 (was #B9A385). Ref joint/slab luminance ~0.72; r6 ours 0.47. r7 joints NOT measured (my crop hit water).
- colliders walked live (__rt.G.path straight at the collider centre, 5 s): tree (-11.6,3), lantern (-0.6,-4.4), jars (2.2,-7.8) all BLOCKED, hero never inside a box (closest 0.6 m past the box edge). Two south starts did not move at all (start likely off-floor); not re-tried. Script: scratchpad walk.js (copy in this note: teleport, set G.path to the centre, read G.hero).
Sheet: final/parity/sheet_kit_m_r7.jpg (d look, ref hero_close2, m welcome, m isl3, ref phone welcome).
Next: shoot the brands island framed on Starbucks/Nike once the camera helper lands; measure joint colour in a plaza crop; if the hall is still darker, soften AO more (0.85+0.15*ao) rather than a bigger k.
