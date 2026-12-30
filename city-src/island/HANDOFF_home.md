# Home rebuild hand-off (30 Dec, helper hit its call limit before the bake ran)
State: island/island.py home() REPLACED (not baked, not seen, not committed). Copy of the new code: scratchpad home.py (same text as in island.py).
New Home = Mumbai/Thane 3-storey stucco (#EDBFA3) with a round SE corner (R 1.7) facing the camera; helpers added just above home():
outline / prism / ring / run / se_path / text3d (Blender text -> mesh, Segoe UI Bold + Nirmala.ttc for Devanagari) / grille_win.
Parts: stone plinth, white floor bands + cornice + parapet ring, wrap-round dark-glass window bands with white mullions + sunshades on 3 floors,
blue door + marigold toran + 2 steps + brass nameplate, box grilles with pots, blue HOME fascia, red vertical sign "घर" + small HOME (east face),
green-rail balconies (F1 + F2) with rail pots, washing, an AC unit; roof: stair hut + black Sintex tank on it, 2 AC units, dish, pot;
at the door: tulsi, 2 potted, parked blue scooter. Footprint 6 x 5 + collider unchanged; marks h 7.5 -> 9.2 (pin higher, tank top ~TOP+9.6).
The bake log prints "ISL ... home tris N" (target < 6000).
Bake did not start: `bash island/run.sh` sat waiting on the GPU/RAM gate (no Blender running at 06:17; see lock lines above this file's creation).
Next steps:
1. From city-src: `bash island/run.sh` (background) -> fix any Traceback (risk points: text3d font load of Nirmala.ttc, bevel on prism ngons).
2. `bash island/shrink.sh`, reload the page, `bash island/tools/bldpair.sh r2`, contact sheet of his_d2/ours_d2/his_m2/ours_m2, look once at 0.5.
3. Fresh auditor subagent with the two images + rubric; fix top 3 gaps; max 2-3 rounds.
4. Known risk: the orange tree at studio (10.8, -1.6) hides the Home's ground floor in the zoom-2 view; consider moving it.
5. Commit island.py (+ assets/island.json, isl_*.glb if tracked) on studio-page with the Co-Authored-By line.
UPDATE 06:22: run.sh exited at the RAM gate (3 GB free, needs 6). Nothing baked; bake_log.txt is still the old 23:42 one. Re-run run.sh once RAM frees.

## 30 Dec 06:50 update (helper 2) -- committed db63854 on studio-page
Done: baked r2-r4, shots final/parity/raw_bld/r{2,3,4} (bldpair P=9467). Auditor r2 verdict 6/10: sign too small/hidden, windows one dark strip, tree blocks ground floor.
Fixed: tree (10.8,-1.6,1.2) -> (11.0,-3.1,0.95); balconies 3.2 -> 2.2 m wide (hid the fascia); HOME fascia 1.9 x 0.56 with white border, 0.46 letters, fully readable;
red blade sign moved from the hidden east back to the south face at x+0.33 projecting out; chajjas 0.6 -> 0.38 deep; glass #5E8F96; 3 lit WIN panes; walls #F7D9C4; sill/chajja bevel off.
Home tris 10196 -> 8272 (target 6000 NOT met; biggest: vsign_txt 884, 4 band runs x360, fascia_txt 324).
NOT done: no auditor pass on r4 (ours_crops.jpg in r4 is the latest look); no side-by-side vs his at r4.
Still weaker: glass still reads near-black teal (renders much darker than #5E8F96 -- check fixcolor/AO), lit panes read as yellow panels not glow,
Devanagari on the blade small, desktop zoom-2 crops the Home at the frame's right edge + nav pill over the roof (camera framing, not the model).
Next: auditor on r4 crops vs r2/crop_his_d.jpg; cut tris (text3d resolution_u 1, fewer band segments n=6); brighten glass.

## 30 Dec 06:57 update (helper 3, bld r5) -- baked + shrunk, NOT shot, NOT audited
Changes in island.py (home + shared):
- mat(..., soft=True) = albedo alpha 0.5 -> light AO. Glass H_GLASS #5E8F96 -> #86A6B8 soft (light blue-grey); frames H_FRAME #E2DCD2 at every pane joint + a transom bar ('wtran').
- Bake: faces with a *glow* material now skip AO (flat #FFCF8A, like his emissive swatches). Affects every lamp/window island-wide (brighter only).
- Lit panes 4 -> 3 (ground gl[3], F1 corner gl[6], F1 French door).
- Blade sign 0.95 wide; letters "घर" 0.62 -> 0.85, ext 0.04, cream soft H_LET #FFF6E6, sit proud (x+0.1); small yellow HOME removed.
- Calmer: balcony rail pots/washing/AC gone (one pot on the top rail), grille pot plants gone, 4 grille bars, 5 rail posts, 1 roof AC, no dish/roof pot, one door pot.
- Corner bands n 8 -> 6; text3d resolution_u 1 for strings > 2 chars.
Home tris 8272 -> 6992 (still > 6000). Top: vsign_txt 560, wmul 324, hpara 312, hband 304, wglass/wsill/whead/chajja/wtran/brail 288 each, sc 240, fascia_txt 236.
Next tri cuts (~1000): brail + dpan bevel 0 (~340), vsign_txt resolution_u 1 (~250), hpara/hband bevel 0.04 -> 0 (~300), drop wsill or merge whead into chajja (~288).
Page note (src/, not edited): GlowMaterial emissiveIntensity is 0 by day (src/World.tsx:34 `e = smoothstep(d,0.2,0.85)*1.15`), so lit panes never glow in daylight. His = emissiveMap always on at 1.0. Fix would be e.g. `e = 0.35 + smoothstep(...)*0.8` there.
Next step: `P=9467 bash island/tools/bldpair.sh r5` (dev server 5207 up), crop his clinic + our Home same scale d/m, fresh auditor (rubric in the brief), then tri cuts above, rebake, commit.
Desktop framing (camera, not the model): zoom-2 crops the Home at the right edge and the nav pill covers the roof.
