# Kit r6 hand-off (29 Dec ~22:20)
Done + baked + shot (116.4k tris: studio 28.8k / work 28.3k / travel 37.4k / brands 21.9k; shipped isl_*.glb 2.08 MB, island.glb 2.07 MB; no Traceback):
- trees: more_trees work 3 / travel 2 (was 9 each); work lawn trees 1, dropped kit tree (-4.2,1.6); travel lawn trees 2, dropped kit trees (10.9,8.5) + (1.0,8.6)
- green kit tree moved to (-11.6, 3.0) west of the hall (was -11.0, 8.4, hidden) - now visible upper-left of the hall
- hall front lattice: front_lift() lifts albedo 1.3x on the south wall ring + upper band, tags alb alpha 0.5; bake uses AO 0.75+0.25*ao on tagged faces (lights untouched)
- stone_lantern(k=1.3): all sizes/heights + collider x1.3
- place(..., rz=) added; Say Hello rz=0.6 rad, door now turned toward the camera
Pairs: final/parity/look_kit_{d,m}_r6*.jpg (welcome, look, isl0..3); sheets final/parity/sheet_kit_d_r6.jpg (5 ours + ref look), sheet_kit_m_r6.jpg (welcome, isl0, isl2, ref phone welcome).
Seen in the desktop sheet: work + travel clearly calmer; green tree visible; Say Hello sign/door face the camera; Starbucks + Nike sign faces on the visible south side (looked at isl3 full size in r5 and r6 sheet: signs show, darker sides dominate).
Gaps: hall main front still reads brown-ish in shade vs ref bright yellow (upper band better) -> try k 1.5 or recolour WALL frames #B88A36 lighter on the front only; lanterns still small next to the ref; welcome camera closer than ref; phone sheet built but NOT looked at.
NOT done: colliders of moved tree / bigger lanterns / jars NOT walked in the page; PARITY Look rows updated by text only (no new match); 4 MB total with chars not re-measured.
Next: look at sheet_kit_m_r6.jpg once, walk colliders (hero into the green tree at studio (-11.6,3), a lantern, a jar group), then front k 1.5 + re-bake r7.
