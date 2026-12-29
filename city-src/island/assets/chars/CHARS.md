# Island characters and vehicles (built by island/chars/chars.py, run island/chars/run.sh)

Every file: 1 skinned mesh, 1 material `PaletteMaterial` (roughness 0.9, metal 0), COLOR_0 = flat albedo x baked AO
(no textures), EXT_meshopt_compression + KHR_mesh_quantization. Decode with `useGLTF(url, true)` / MeshoptDecoder.
Rigid toy skinning (1 bone per vertex). Clips are baked: 60 fps keys for gaits, 30 fps for the rest.
Units are metres, glTF Y-up, **forward = +Z**, origin on the ground under the asset. Some files have a scale on the
armature node (column "node scale"). The glb already includes it, so do not rescale.
Checked in three r187 by island/chars/verify.mjs: every clip moves, there is 1 mesh, and COLOR_0 is present.

| file | node scale | size (m) | clips (seconds) | notes |
|---|---|---|---|---|
| hero.glb | 1 | 1.75 tall | idle 4, walk 0.6, run 0.6, ride 2, ride_lean_L 1, ride_lean_R 1, sit 4, wave 2.2, pet 2.4, jump_up 0.3, fall 0.8, land 0.5 | see below |
| scooter.glb | 1.45 | ~1.8 long, seat 0.78 | drive 1 | wheel r 0.19 m: one drive loop = 1.184 m of travel |
| auto.glb | 1.15 | ~2.3 long, 1.7 tall | drive 1, idle 1 | Mumbai black and yellow; wheel r 0.22 m: one drive loop = 1.373 m; idle = engine shudder |
| dog.glb | 1.35 | 0.55 at the withers | idle 4, walk 0.433, wag 1, happy 2, sit 4 | indie, tan with a white chest; walk is built for 0.945 m/s |
| pigeon.glb / myna.glb / crow.glb | 1.3 | ~0.3-0.4 long | idle_peck 2, takeoff 0.7, fly 0.3 | takeoff moves the root up 0.78 m and forward 0.65 m (scaled); then loop fly and move the object |
| cat.glb | 1.3 | 0.5 long, lying | sleep 3.2, twitch 2 | ginger, asleep: origin = top of the wall it lies on |

## Hero wiring (the reference's blending: weight = damp(weight, target, 10, dt) per clip)
- **walk**: in place, built for **1.9 m/s**; `timeScale = speed / 1.9`. **run**: built for **4.2 m/s**; `timeScale = speed / 4.2`.
  The loops are seamless (the last frame is the first). On the baked frames the planted sole moves 0.000 m/s
  (Blender check: raw/report.json `walk_foot_check`).
- **jump_up** (LoopOnce, clamp) -> **fall** (loop while airborne) -> **land** (LoopOnce). The clips hold no height:
  page physics lifts the body (jumpHeight 0.85). jump_up ends in the fall pose, and land starts from it.
- **wave**, **pet**: LoopOnce, then blend back to idle. pet: the dog stands with its origin 0.89 m in front of the hero,
  facing him (hand pats at 0.8 m high, 0.55 m ahead). Blend the dog's **happy** clip in at the same time.
- **sit**: seat top 0.45 m, origin = the seat's front edge on the floor, hero facing away from the seat. Feet stay on the ground.
- **ride**: put hero.glb and scooter.glb at the same transform. Blend **ride_lean_L / ride_lean_R** (12 deg) by the
  turn rate. scooter **drive** timeScale = speed / 1.184.
- Bones: hips (root), spine, head, upper_arm_L/R, lower_arm_L/R (hand included), thigh/shin/foot_L/R. "_L" = the
  hero's left = +X in glTF when he faces +Z.

## Dog / birds / cat
- dog: idle (look around, tail sway), walk (timeScale = speed / 0.945), wag (fast tail, standing), happy (when petted:
  wiggle, little front hops, fast wag), sit (sitting idle, head looks around).
- birds: idle_peck, then takeoff once, then fly loop (wing beat 0.3 s) while the page moves the object.
- cat: sleep (breathing: belly scale), twitch now and then (ear flick + tail).

Previews: city-src/final/preview_island/chars_hero.jpg, chars_dog.jpg, chars_birds.jpg, chars_cat_vehicles.jpg.
