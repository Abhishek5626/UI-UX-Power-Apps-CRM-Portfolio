# Kit r14 hand-off (29 Dec ~23:55)
r14 baked clean (no Traceback; logs final/tmp_blender/r14_run.txt, r14_shoot.txt). r13 source backup: final/tmp_blender/island_r13_backup.py.
island.py changes:
- JOINT #998B73 -> #A3947B: zoom2 joint/slab 0.62 (his 0.61; r13 0.58).
- Hall tier 2 ring n-1 x m-1 -> n x m (t2 = 1.15 t): upper hip 10.4 m wide vs skirt 12 m; roof_cap, ridge, ridge ends, eave tips follow (n-2 / n).
- Hall + steps + paths 1 m east (studio_hall_kit(-3.5, 5.0), step_x -3.5); terrace x1 2.0 -> 3.0 so the east gap is unchanged. island.json my_studio x -49.5 -> -48.5, pin [-48.5, 15.5, 13.19] (auto from marks); spot + collider move with the call.
- West terrace lawn (-10.7..-9.2) 1.5 m wide + interior row of tall tufts (1.2-1.6); front strips shifted (-10.7..-5.7, -1.3..2.7); front-left bed x1 -6.2 + tufts to -6.7.
- plaza_square -> (-7.6,-7.2,0.6,-3.6); potted 2.32,1.3; planter -0.3,-1.6; ground pine 2.6 -> 3.9,9.0 (off the wider terrace).
Walk (final/tmp_blender/walk14_9456.sh + island/tools/walk14.js, port 9456): all 4 corner lanterns, 2 stone planters, planter, lantern 3.4 block from 3 sides (gap 0.52-0.81 m, none inside). Steps: hero reaches terrace z 2.20. West-lawn path test stopped at local (-7.45,0.20): straight path ran into the terrace pine (-8.2,-0.1); re-test with a path around it.
NOT DONE (helper hit its context limit): look once at final/parity/look_kit_m_r14.jpg (is the hall still ~0.60 of the phone width, does the west green mass show, upper roof width), then mark PARITY.md Look rows match/wip (r14 notes added as wip). Commit made with the paths below.
Next: view look_kit_m_r14.jpg, measure hall screen width, update the 3 PARITY rows, re-walk the west lawn around the pine.
