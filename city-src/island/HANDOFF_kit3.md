# Kit r10 hand-off (29 Dec ~23:05)
Baked + shrunk + shot live (port 9456): r9b and r10. No Traceback. r10 = 120.6k tris, island.glb 2.10 MB.
Pairs: final/parity/look_kit_m_r10.jpg (phone welcome), look_kit_m_r10_look.jpg, look_kit_d_r10*.jpg, raw_kit/d_r10/isl0.jpg; brands: raw_kit/brands_r10/{starbucks,nike}.jpg. r9b same names with r9b.
r9b (baked): gold trees = smooth ball clusters. Phone pair: they now read smooth and puffy like his (his is taller and more stacked). Ours had NO flat-pad pine in view; he has 3.
r10 changes (island.py):
- pine(x,y,s,z): trunk + 2 leaning limbs + 3 flat pads (sq 0.38, PINE #41693A). Placed pine(-11.6,3.0,1.1), pine(-9.8,8.6,1.0,z=zt), pine(6.4,8.6,1.05); replaces the west tree_plateau.
- roof ROOFC #6E7278 -> #5E6268, ROOFC2 #868A90 -> #73777D.
- sign marks in kit_shop: Starbucks white ring disc + green disc; Nike white two-box swoosh (new disc() helper). McDonald's already had the yellow M (arch_m) on fascia + pylon.
- coordinator ask: studio_hall_kit now builds then scales 0.78x about its base (meshes, colliders, spots, marks): 12.2x9.2x8.9 -> 9.5x7.2x6.9 m; island.json my_studio w/d/h + pin follow (pin z 10.73). My Work kit_shop 9.0 -> 7.0 m wide (7.0x5.5x7.5). Terrace + terrace steps unchanged (hall centre kept, so ~1.2 m more open terrace in front).
- tools/brands.sh: takes P=port (default 9455); Nike target x 8.3 -> 12.3.
Seen in r10 phone pair: hall smaller, closer to his proportion; roof reads darker slate. Pines: visible only as dark blobs behind the hall in isl0 (desktop); NOT in the phone welcome frame (hidden/off-frame). Not checked close up.
NOT DONE / NOT CHECKED (helper hit its context limit):
1. Pine close-up vs his (crop raw_kit/d_r10/isl0.jpg ~(380,100,700,460) vs ref_phone/01_welcome.jpg); probably move one pine to the front-left terrace corner so the phone frame shows it, like his left-front pine.
2. Phone upper-roof median not measured for r10 (r9 101,93,83; ref ~78,73,72).
3. Brand marks and Nike framing: brands_r10 shots taken, NOT looked at.
4. Paving joints on a closer frame (zoom 2 steps): not done. measure.py fixed crop now gives 0.25 on r10 because the hall moved: that crop is stale, not a joint number.
5. Re-check pins/colliders in the live page (walk into the smaller hall).
Next: look at brands_r10 + pine crop, fix, then joints with a zoomed shot, bake r11 via `GATE=3 bash island/run.sh && bash island/shrink.sh && P=9456 bash island/tools/shoot.sh r11 && P=9456 bash island/tools/brands.sh r11`.
