# Scooter drive test (30 Dec night)
Tool: drive.sh here (routes.py: 24 routes from island.py S['paths'] + island.json bridges = grand tour studio->brands over all 3 bridges, back, every branch both ways; drive.js rides each with ride on via G.path, logs drops >30%, deviation, nearest collider). Chrome 9496, muted. Raw: before.txt (cut at 1500 chars), after.txt.

## Before
- tour stopped dead at (-4.3,-4.2), work->travel bridge mouth (9.4 -> 0 m/s, rail post -3.24,-4.35): sharp dog-leg (8.5,-1)->(10.6,-6.5) local; only ~60 of 119 m driven.
- tour_back overshot 4.3 m at the work east corner (-3.6,5.6), stalled 0.1 m/s by post (-5.3,5.2).
- travel east corner overshoot 2.2 m toward wall (20,-7.1).
- studio->work bridge east mouth (-25.8,3.3) gap 0.57 to a rail post after the work west 1.5 m dog-leg.

## Fixes (island.py)
- Soft corners: studio east (8.6,-5)->(10,-5.6)->(11,-6.5); work west (-10.4,0.4)->(-9,-1); work east (6.8,-1)->(8.9,-3)->(10,-5.2)->(11,-6.5); travel east same from (6.8,-0.6).
- Clear band 0.9 -> 1.4 m + footprint in _clear() and put_first() (lamps/lamp2/bollards keep 0.9: kerbside posts). Bake cleared 1 signboard, 1 stone lantern, 1 tree; no big prop skipped. glbs: studio 960608, travel 877232, work 754548, brands 584612 B.

## After
- tour 117 m end to end, max 14.0, miss 0.4 m (was stuck at 60 m). 2 tight spots: (-20.9,1.3) gap 0.42 (work, post -19.5,0.75) and (5.8,-2.8) gap 0.20 (travel block 6.8,-1.7), both after 1.2 m overshoot.
- All short branches clean (0 drops). work b2, travel b3, brands b4: 1-2 drops each at 90 deg corners (overshoot 1.7-2 m; taxi 12.6,-11.5 gap 0.31; block 44.45,-19.05 gap 0.32).
- fps 142.

## NOT fixed / not checked
- tour_back still stalls entering travel westbound: 62 deg turn off the bridge at 14 m/s overshoots 2.8 m to the wall (20,-7.1; travel local x 2..8, y -3.6). Next: move that wall south/shorter or start the travel east diagonal further west, rebake, rerun drive.sh.
- 90 deg branch corners (work b2, travel b3, brands b4): add a 45 deg chamfer vertex each, rerun.
- Drops at corners are partly the G.path follower (cos(turn error) slow-down), not obstacles; joystick riding not tested.
- studio_b1_back start (-50.6,1.0) on the kerb end: hero never moved (route artefact).
- moveprobe.sh / legsprobe.sh NOT run (they start Chrome on 9456; rule was 9496 only).
