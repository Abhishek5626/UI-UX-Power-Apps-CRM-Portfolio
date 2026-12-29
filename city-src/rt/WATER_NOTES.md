# Water values for the real-time city (from the Cycles sea, 29 Dec water r2 (2nd round))

Source of truth: `elements/street_mats.py` `_sea` / `_sand` (Cycles, on when `CITY_WATER=1`; see `WATER_R1`).
Notes only: the rt code is not changed here. All distances are world metres; `d` = metres offshore = `y - SHORE_Y` (`SHORE_Y = L.SEA_Y - 0.5` = 75.5).

## Surface (MeshPhysicalMaterial or a custom shader)
- roughness 0.05 (glassy) to 0.14 (wind patches): a 33 m noise picks between them; foam 0.75
- ior 1.33, metalness 0, no transmission; specular level 0.5 (Fresnel does the sky reflection)
- world/sky is flat #D8DADF at strength 0.13 in Cycles, so the reflection is a soft grey lift; in three.js an env map of the same flat colour gives the same

## Depth colour (base colour, sRGB; ramp over `d / 90 m`, ramp input jittered +-8 m by a 40 m noise so bands follow fake sandbars)
| ramp pos | metres | colour |
|---|---|---|
| 0.00 | 0 | #65BCAA shallow aqua over sand |
| 0.10 | 9 | #3FA6AA aqua-teal |
| 0.32 | 29 | #1D6189 blue-teal |
| 0.85 | 77+ | #1D4273 deep ocean blue |
- these are set ~15 deg bluer than wanted: AgX VHC rendered input hue 200 as 180. In three.js with ACES/AgX tone mapping check the rendered hue (target deep 195-205, value ~140/255) and adjust.
- tone patches: multiply by 0.82..1.16 from a 25 m noise
- crests: mix toward #C4E7E5 by up to 0.07 on the swell crests; sparkle dots (0.33 m noise, threshold 0.74-0.78, max 0.4) only beyond 8-30 m offshore and only inside broad 50 m patches

## Normals (one bump, strength 0.7, distance 0.25 m)
- swell: noise stretched 4x along x (shore direction), scale 0.25/m -> ~4 x 16 m crests, weight 0.6, 2 octaves (others 1 or 0: r2 cut detail for speed)
- chop: noise 0.4/m (~2.5 m), weight 0.35
- ripples: noise 2.0/m (~0.5 m), weight 0.15
- real-time: two scrolling normal maps (16 m and 2.5 m tiles, rotated 30 deg apart) are the cheap equivalent

## Foam
- shore line: `d + 0.6 * noise(1.6/m)` from 0.7 m (full) to 1.4 m (none), broken by a 3 m noise (35-100 %)
- swash line: faint, at 2.6 m +-0.06..0.22 m, only where the 0.6 m noise > 0.42; colour #E7ECEB
- boat wakes: V arms |v| = 0.32 u + 0.5 m (width 0.08-0.35 m) plus a 0.3-0.75 m churn strip, from 2-3 m behind the boat centre, fading out by 16 m; boats at (-52, 92, 15 deg), (-14, 108, -160 deg), (22, 95, 200 deg)

## Wet sand
- multiply the sand by (0.60, 0.62, 0.70) linear (bluer = darker and less orange) from `SHORE_Y - 2.4 m` (dry) to `SHORE_Y - 0.6 m` (wet), edge jittered 1.2 m by a 1.7 m noise
- roughness 0.85 dry -> 0.35 wet
