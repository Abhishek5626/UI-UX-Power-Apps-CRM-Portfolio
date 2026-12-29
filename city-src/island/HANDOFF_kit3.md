# Kit r12 hand-off (29 Dec ~23:45)
Baked r12 via run.sh (no Traceback, 122.2k tris), shrink.sh, shot live port 9456. r12 = live now. Backup of r11b: final/tmp_blender/island_r11b_backup.py.
Pairs: final/parity/look_kit_m_r12.jpg (phone welcome), look_kit_{d,m}_r12*.jpg; zoom frame final/parity/raw_kit/d_r12z/zoom2.jpg.
island.py changes:
- _studio_hall_kit: H1 3.8 -> 4.4, H2 2.1 -> 2.9; new upturned 'eave_tip' boxes on all 8 tier corners. Hall now 10.5 x 7.9 x 8.8 m at k 0.86 (width kept).
- front-left pine x -9.6 -> -8.2. Pink kit_tree(4.6,0.6) removed.
- pine(-10.5,9.0,z=zt) + pine(2.6,9.0) were stranded inside a comment in build_studio -> now real calls (r11 hand-off said they were placed).
- lawn() takes z=; 3 terrace lawns: (-10.7,0.7,-9.9,9.0), (-10.7,-0.4,-6.7,0.5), (-2.3,-0.4,1.7,0.5).
- terrace() already had a balustrade on front/west/east; no change.
tools/measure.py: ours crop -> (840,340,930,420) on the 2-step zoom frame.
Checked:
- Phone pair r12: two tiers + band read clearly, palace height ~ his, pink tree gone, front-left pine now fully in frame. Gaps: his upper hip roof is bigger/heavier vs the band; his lush lawn + tall grass left of the palace (ours: that edge is off frame, terrace lawns show only as a grass line); plaza still more open paving than his.
- Joints: ours 0.73 vs his 0.61 (ours too faint). Paving median ours (220,199,169) vs his (210,180,145): lighter, less warm.
- Walk: hero climbs the terrace steps (z 2.20) and stops at world y 11.13 = local 0.63 in front of the hall (collider front at 1.13 minus radius): OK. Pin my_studio z 12.65 = top of 8.85 m hall + 1.6: OK. walkprobe KeyS from spawn showed 0 move once, but a direct S test moved 4.6 m: probe timing, not a block.
NOT DONE: back-edge lawn (only 0.45 m between the hall plinth and the terrace back rail); joint darkness + paving warmth fix; bigger upper roof (try sz on the tier-2 ring + a wider ridge); desktop pair not judged.
Next: darken paving joints toward 0.61 and warm the paving a step, enlarge tier-2 roof, re-bake r13, shoot, pair.
