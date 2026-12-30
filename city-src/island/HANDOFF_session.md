# Island portfolio: session hand-off (30 Dec 2026, ~08:40)

Live Wi-Fi link: http://192.168.0.178:5292/city-src/island/index.html (serves commit 79ef5eb, no-cache HTML).
Refresh after a good commit: bash C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/refresh_stable.sh <hash>
Checks after every refresh: /tmp/lp.sh (leg lift ~0.45) and /tmp/mp.sh (walk 3.7, ride ~14, fps ~130) = copies of island/tools/legsprobe.sh + moveprobe.sh pointed at :5292.

## Done today (all on studio-page, not pushed)
- Legs animate (comment had swallowed blend weights), his 0.4 capsule + slide round small props, scooter reaches top speed.
- Ride/Jump fire on finger-down (2nd finger while walking). Sound on by default; music + island beds + board-pop/pin/horn/wind-bell (d2e0896).
- Home building rebuilt (db63854, 64a7718): gap left = red blade sign letters unreadable; 6,992 tris.
- Daytime glow 0.25 + dusk (a4e80bd).
- Tiles t6b (79ef5eb): bevelled cream grid 1.05 m + off-colour slabs + few rectangles. Pairs: final/parity/raw_bld/t6b/pair_both.jpg.

## Reference studies
- LIVELY_TEARDOWN.md, TILES_REF.json, DETAIL_INVENTORY.md (+ stairs/balustrade/kerb numbers), probe/inventory/.

## Next, one element at a time (user rule), each ending in a his-vs-ours pair on phone + desktop
1. Two-tone stone: tops one shade lighter than sides (plinth top #F4ECE4, kerb tops #DCD4C4, walls/risers #D4C8B8, bottom course #B8AC9C; map through our light ~x1.15).
2. Stairs (treads/landings/risers/cheeks), balustrade (octagonal posts every 4 m, domed caps, 3 rails), kerb blocks (staggered courses, per-block shade, moss).
3. Hall 7 colours; small buildings wall/trim/frame/glass; lawns + tufts + flowers; trees two-tone; stone lanterns + light pools; 3D place banner; bench/bushes/dock; clouds/birds.
4. Open: phone joystick turn strip vs his; birds may face backwards; Figma HUD texts.

Crop boxes used for tile pairs: ours_m2 (150,640,570,1040), ours_d2 (720,560,1920,1280); his crops in raw_bld/t3b/crop_his_*.jpg.

## 30 Dec, afternoon (s1-s4)
- s1 two-tone stone: box2() helper (up faces S_TOP, sides S_SIDE/S_ALT/S_LOW); rim = 3 running-bond courses + moss + kerb caps; terrace = block steps 0.6 deep + cheek walls + octagonal posts every 4 m + 3 rails.
- Clear paths: CLEAR_R wrapper drops any standing prop within 0.9 m + footprint of a path centreline (log 'clear ...').
- s2/s3 props: taxi() Padmini kaali-peeli, new lamp() (2.2 m iron post + lantern), bin_, hydrant, fountain (studio), shamiana (brands path square), name_board per island, edge_tufts (110/island). put_first() + grid fallback; why() logs blockers. Piers + boats removed (sky islands).
- Helpers: sky + rock undersides + clouds (461d2f2, World.tsx), calm piano music calm_loop.mp3 (81d385a), MISSING_PROPS.md (aa08b67), VIDEO_NOTES_arLzM7iU6DM.md (video = 6 prompt tips; applied: bloom-ish lamp Halos in World.tsx, detail; skipped rain/reflections/god rays/motion blur).
- Camera base x1.25 (World.tsx line ~282) after s3 pair: his hero read 1.3x ours.
- Committed bb934dc + Wi-Fi refreshed. After that, uncommitted: placement fixes, edge tufts, lamp marks -> island.json 'lamps', Halos.
- Next: pair s4, probes, commit, refresh; then MISSING_PROPS rows: big island sign like his Seoul board, food stall, more trees, flowers, steam puffs from chai stall, hydrant/bin on NYC-like brands kerb; music loads after first tap (fine).

## 30 Dec, evening (b1, helper ran out of calls)
- island.py patched in ONE pass (not one-bake-per-item as briefed): name_board() rewritten (5.3 x ~2 m, tilted 20 deg, two lines name + NB_SUB subtitle, per-island palettes from MISSING_PROPS row 2, scans front row left-to-right for a clear spot); vada_cart() (brands, put_first, steam puffs, CLEAR_R 0.75, marks 'steam'); flowers() 30/island after fill (lawn edges + lamp rings, near_path >= 1.05); bench() restyled stone legs + wood, 1.25 m (CLEAR_R 0.65); new benches on studio + brands via put_first. Lawn marks now carry z (5th value).
- Pre-patch copy: C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/island_before.py
- Chain started: bake -> shrink -> bldpair b1 -> sheet final/parity/raw_bld/b1/sheet.jpg -> moveprobe -> legsprobe; log C:/Users/Kuki/AppData/Local/Temp/claude/s/485567458213/scratchpad/b1.log
- NOT done: look at the sheet, fix what reads wrong (umbrella tilt sign, text fit, board spot), glb sizes check (<1 MB), probes read, commit.
