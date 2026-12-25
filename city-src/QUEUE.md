# City element queue (26 Dec)

Rule: one element at a time. Each gets its own script (elements/<name>.py), a close-up studio render, and audit rounds logged in AUDIT.md until the verdict is "matches". Each element gets 4 to 5 audit rounds, then moves on carrying its closeness % (vs real reference photos) and its open-mistakes list below. The town is assembled from these elements; open mistakes are picked up again at assembly. town.py is the layout sketch, not the final.

| # | Element | Status | Closeness | Open mistakes |
|---|---|---|---|---|
| 1 | Tree (flocked, green; then pink blossom variant) | parked after 5 audits (file elements/tree_r5.png) | 63% (r1~25, r2~41, r3~49, r4 58) | 1 base floats, no contact shadow (must fix before town); 2 trunk too thin, needs flared roots (must fix); 3 trunk is a regular helix; 4 shadow pale; 5 crown too sparse (must fix); 6 leaves uniform, no fibre net; 7 bare lower limbs with knob ends |
| 2 | House in the user's isometric diorama style (elements/diorama_house.py, final elements/dh_r5.png) | parked after 5 audits | 77% (48, 57, 65, 73) | Visible small: 1 tree crown dark crescent; 2 tree too close to the eave; 3 side slider glow weak, upper side windows too hot; 4 door/shutters too saturated; 5 shaded wall tan. Close-up only: 6 trunk a smooth cone, no limbs; 7 deck too orange; 8 topiary/ivy pale tips, ivy strip; 9 lit plaster slightly sterile |
| 3 | People and animals in the user's reference style (ref/user_12_people.jpg). Passer-by (elements/person.py, person_r5.png) parked 69% after 5 audits (town: shoes, grey denim, dead arm; close-up: inky forearm, sleeves, far brow, hairline, violet shirt). Town people set (elements/people.py, people_lineup.png): six variants A to F. Then the user as hero (needs his look; sculpted head), a dog and a cat, and missing types: wheelchair user, dog with owner, elderly woman, hi-vis worker | people set: audit 3 of 5 done; round 4 waits for the McDonald's final render (it imports people.py) | set 71% (55, 66); expected 78 to 80% | MUST: 1 pale tops melt into paving (E tee, B top lit side), book lost; 2 C bell dress, arcs at a phone; 3 A slab cardigan, men's shoulders 8% narrow. Then: 4 D jumper matches his skin; 5 F glum, E mouth too red; 6 no cloth sheen; 7 star lost, string faint, B dead arm |
| 4 | Street lamp | - |
| 5 | Ground: paving, road, kerb, grass lot | - |
| 6 | Sign pill | - |
| 7 | Passer-by, car, bench (street life) | - |
| 8 | Landmark: My Studio | - |
| 9 | Landmark: Travel (plane, runway, tower) | - |
| 10 | Landmark: Mimi's Poha (bowl on a striped stall) | - |
| 11 | Landmark: Arcade | - |
| 12 | Landmark: Say Hello (envelope, postbox) | - |
| 13 | Landmark: My Work (gallery) | - |
| 14 | Landmark: How I Work (workshop) | - |
| 15 | Landmark: Home (cottage) | - |
| 16 | Coast: sea, pier, lighthouse | - |
| 17 | Assembly, light, camera, final render settings | - |
| 18 | Places I love. Starbucks (elements/diorama_shop.py, final elements/shop_r5b.png): parked after 5 audits, 82.5% (70, 75, 78, 80). McDonald's (elements/diorama_mcd.py, final elements/mcd_r5.png): parked after 5 audits, 84.5% (71.5, 78, 80.5, 83); showable with caveats; open for assembly: 1 figures in shade lose form (menu man, walker); 2 interior standers bunched and pale; 3 roof plants too dark; 4 nobody strides, front-left paving empty; 5 a sitter hidden by the parasol; 6 balloon a 12 px blob; 7 right pendant clips, tree table on the tree pit; 8 yellow flat (rig limit); deferred: ground shadow depth. Nike (user_05): not started | see left | Starbucks 82.5% | Starbucks, visible small: 1 wood too much (64% vs 30%) and orange; 2 emblem crude (tails blocky, too much cream); 3 fascia green pale; 4 backdrop shadow blue; 5 parasol dark side. Close-up: 6 sign board grooves, edge emblem, thin neck; 7 streaks, pane 2/5, glow hue; 8 stiff arms, canopy balls |
