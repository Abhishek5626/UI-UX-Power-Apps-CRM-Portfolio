# Kit r11b hand-off (29 Dec ~23:25)
Baked r11 + r11b via run.sh (no Traceback), shrink.sh, shot live (port 9456). r11b = live now, 119.9k tris.
Pairs: final/parity/look_kit_m_r11b.jpg (phone welcome), look_kit_{d,m}_r11b*.jpg; r11 same names; brands: raw_kit/brands_r11/{starbucks,nike}.jpg (r11 bake, marks unchanged in r11b).
island.py changes (backup of r10: final/tmp_blender/island_r10_backup.py):
- studio_hall_kit k 0.78 -> 0.86 (10.5 x 7.9 x 7.7 m). Phone width from the pair: r10 ~0.50, r11 (0.94) 0.655, r11b 0.60 = his ~0.60. His palace is still taller (two-tier roof).
- big yellow tree(2.9,8.2,1.9) -> tree(6.9,9.3,1.33): only its crown peeks behind the brick house (r11 at 9.2,9.2 was fully hidden).
- plaza: 4 stone lanterns in one row at y -3.8 (x -8.4,-0.6,3.4,7.4); dropped tulsi, bench(0.6,-2.4), bench(5.2,-8.9), 3 matkas groups, potted(-10.1,0.2). ~65% of props left.
- pines: new pine(-9.6,-0.1,z=zt) front-left terrace corner; pine(-9.8,8.6) -> (-10.5,9.0) (was inside the bigger hall); pine(6.4,8.6) -> (2.6,9.0).
- brands: Starbucks = white disc + green ring + white centre; Nike swoosh strokes 0.1 -> 0.16.
Checked:
- Phone upper-roof grey median r11 (84,77,68) vs ref (85,79,76) in my crop (old note ~78,73,72): brightness matches, ours a bit warmer/less blue.
- Brands r11 zoomed: Starbucks reads as a round white emblem on green; Nike reads as a tick on a dark board (low contrast); Nike building fully in frame.
- Pines: flat-pad look reads like his, but the front-left pine is HALF CUT at the left frame edge.
NOT DONE (helper hit its context limit):
1. Joints: tools/measure.py crop still stale (hall moved). Shoot a desktop frame zoomed 2 steps (refshot "c:zoom in" twice after "c:look around"), pick a sunlit paving crop, compare with his 0.61.
2. Walk into the hall in the live page (colliders + pins at 0.86x). Port-9456 copy of the probe: sed 's/9455/9456/g' island/tools/walkprobe.sh.
3. Pink kit_tree(4.6,0.6) still reads loud on the plaza; his has none.
Next: front-left pine x -9.6 -> -8.2, bake `GATE=3 bash island/run.sh && bash island/shrink.sh && P=9456 bash island/tools/shoot.sh r12`, then joints + walk.
