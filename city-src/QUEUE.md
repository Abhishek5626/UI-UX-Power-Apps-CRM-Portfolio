# City element queue (26 Dec)

Rule: one element at a time. Each gets its own script (elements/<name>.py), a close-up studio render, and audit rounds logged in AUDIT.md until the verdict is "matches". Each element gets 4 to 5 audit rounds, then moves on carrying its closeness % (vs real reference photos) and its open-mistakes list below. The town is assembled from these elements; open mistakes are picked up again at assembly. town.py is the layout sketch, not the final.

| # | Element | Status | Closeness | Open mistakes |
|---|---|---|---|---|
| 1 | Tree (flocked, green; then pink blossom variant) | parked after 5 audits (file elements/tree_r5.png) | 63% (r1~25, r2~41, r3~49, r4 58) | 1 base floats, no contact shadow (must fix before town); 2 trunk too thin, needs flared roots (must fix); 3 trunk is a regular helix; 4 shadow pale; 5 crown too sparse (must fix); 6 leaves uniform, no fibre net; 7 bare lower limbs with knob ends |
| 2 | House in the user's isometric diorama style (elements/diorama_house.py, final elements/dh_r5.png) | parked after 5 audits | 77% (48, 57, 65, 73) | Visible small: 1 tree crown dark crescent; 2 tree too close to the eave; 3 side slider glow weak, upper side windows too hot; 4 door/shutters too saturated; 5 shaded wall tan. Close-up only: 6 trunk a smooth cone, no limbs; 7 deck too orange; 8 topiary/ivy pale tips, ivy strip; 9 lit plaster slightly sterile |
| 3 | People and animals in the user's reference style (ref/user_12_people.jpg). Passer-by (elements/person.py, person_r5.png) parked 69%. Town people set (elements/people.py, people_r5_lineup.png; make_person('A'..'F')) parked after 5 audits. NEXT here: the user as hero (needs his look; sculpted head), a dog and a cat, then variants: elderly woman, wheelchair user, dog with owner, hi-vis worker, cyclist | people set parked; ready as town standard with fixes 1, 2 | set 77% (55, 66, 71, 74) | Town size: 1 shadow sides of cloth inky and over-saturated (goes to the town-wide light test); 2 lit value low (base x1.12); 3 E tee close to skin; 4 five identical brown shoes. Line-up: 5 F pout; 6 B blank face; 7 C pleats faint; 8 skin shiny on A, D, E Animals (elements/animals.py, final elements/animals_r5.png): parked after 5 audits, 71% (53, 59, 62, 64); approved for the town at 35-80 px, standing dog mid-distance only; open, town size: 1 standing dog belly gap 0.30 vs 0.22, no loin tuck; 2 hind legs one post, no hock; 3 seated pair's mid tone in shade (turn 35 deg to the sun; seated cat reads blue there); 4 seated bib small; close-up: 5 googly dog eyes; 6 seated dog tongue a bead; 7 cat cheeks faceted; 8 walking bib still hangs |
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
| 18 | Places I love. Starbucks (elements/diorama_shop.py, final elements/shop_r5b.png): parked after 5 audits, 82.5% (70, 75, 78, 80). McDonald's (elements/diorama_mcd.py, final elements/mcd_r5.png): parked after 5 audits, 84.5% (71.5, 78, 80.5, 83); showable with caveats; open for assembly: 1 figures in shade lose form (menu man, walker); 2 interior standers bunched and pale; 3 roof plants too dark; 4 nobody strides, front-left paving empty; 5 a sitter hidden by the parasol; 6 balloon a 12 px blob; 7 right pendant clips, tree table on the tree pit; 8 yellow flat (rig limit); deferred: ground shadow depth. Nike (elements/diorama_nike.py, final elements/nike_r5b.png = r5 with neutral swoosh side, not re-audited): parked after 5 audits, 85% (68, 74, 78, 83); showable with caveats; open, town size: 1 swoosh side was green paint (changed to neutral grey in r5b, check); 2 trainers read as boots, front ones under the awning; 3 blacks low (building p1 13 vs 21); 4 rim top (128,117,106); close-up: 5 edge roll 2 px vs 4; 6 shade-wall speckle 9.6 vs 3.5; 7 lit wall slightly pale; 8 tree lit side +8 L; past 90% needs 1-3 plus teal shadows (town light test); overruled: backdrop/shadow, plinth, people count | see left | Starbucks 82.5% | Starbucks, visible small: 1 wood too much (64% vs 30%) and orange; 2 emblem crude (tails blocky, too much cream); 3 fascia green pale; 4 backdrop shadow blue; 5 parasol dark side. Close-up: 6 sign board grooves, edge emblem, thin neck; 7 streaks, pane 2/5, glow hue; 8 stiff arms, canopy balls |
