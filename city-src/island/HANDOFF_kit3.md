# Kit r8 hand-off (29 Dec ~22:50)
Baked r8 (119.1k tris, no Traceback; shrink ok) + shot (shoot.sh r8, brands.sh r8). Sheet: final/parity/sheet_kit_d_r8.jpg (ref look | ours look | Starbucks | Nike).
- Collider "never moved" = NOT a bug: both south starts (-56.6,10.5) and (-42.8,-0.3) have floorAt null (past the kerb), so Hero.tsx step() blocks every move and clears G.path. The tree collider centre itself is off-floor (unreachable). Checked with the page's own store.ts/path.ts modules (tools/walkprobe.sh).
- Spawn (-40.5,7.0) 5 s walks after "look around": W 11 m, A 12 m, S 8 m, D 9 m, never stuck. Keys only work in phase 'play'.
- Root cause found: write_albedo reset alb alpha to 1, so the lift_alb soft-AO tag (front_lift, side_lift) never reached the bake. Now kept; joints tagged soft too; soft AO = 0.85+0.15ao.
- Numbers (live d look, same crops as r7): joint/slab 0.78 (r7 0.47, ref ~0.72). Hall-front yellow median (131,92,8) vs ref (145,97,0) (r7 114,80,6 in this crop).
- Brands: side walls lit and readable. brands.sh target offset frames McDonald's in the middle; Starbucks only half in frame.
Next: joints a touch darker (#C9B797 or so) to hit 0.72; hall still ~10% dark: try front_lift k 1.6 now that soft AO works; fix brands.sh framing (shift target ~ -4 m x for Starbucks).
Tools: tools/walk.js (collider walk), tools/walkprobe.sh (floor + WASD, port 9455), tools/brands.sh (port 9455).
