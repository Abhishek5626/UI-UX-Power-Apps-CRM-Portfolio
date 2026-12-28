# Option B: the real-time 3D city (plan, 28 Dec)

PRIVATE until the whole city is finished. No deploy, no tunnel, no link.

## Stack
- three.js 0.187 from portfolio-studio/node_modules (GLTFLoader + DRACOLoader + OrbitControls), plain ES modules + import map. No bundler, no installs.
- Served by `python -m http.server 5282` from portfolio-studio/ (launch.json "city-rt"), page at `/city-src/rt/`.
- HUD markup, `web/styles.css`, `web/config.js` (places, pins, links, tasks), `web/core.js` (store, progress, door), `web/audio.js` (10 synthesised Indian sounds) are reused as they are. `rt/main.js` holds the 3D app with option A's HUD logic.

## Asset pipeline (`rt/rt_export.py`, Blender 5.3, CPU only)
- Input: `city_blends/ground.blend` (collection city_ground) + the 7 place blends, put at their layout_plan plots the same way city.py does.
- Each object is evaluated (modifiers, booleans, curves to mesh) and moved to world metres.
- Material colour is estimated from the node tree (ramps pick a colour per object, mixes and hue/sat nodes followed) and written as a per-corner colour. Walls get a cheap contact-AO fade over their bottom 0.8 m.
- Thinning: grass blades are dropped (lawn colour carries them), flags/kerbs/edging/brick are planar-dissolved at 3°, every object is collapse-decimated to at most 2.5k tris (people at walking size arrive at 400k), and tree leaves become soft icosphere clumps (0.7 m cells).
- Joined per (look, 40 m tile). The looks are solid / leaf / glow / glass / water / pin_<place>, so the page draws about 100 meshes, not 6000. Draco (pos 14 bit, normal 8, colour 8), no UVs or textures.
- Later: a CPU AO bake to vertex colours per place, LOD (tiles past 120 m get a 25 % decimate copy), the city.py tint/override pass and city_fill houses exported via a `--full` run of city.py.

## Budgets (phone first)
- Under ~25 MB first load (ground first, then places nearest the start). Target 60 fps desktop, 30+ fps mid phone.
- Under 300 draw calls, under 1.5 M tris in view on desktop, under 0.8 M on phones (phones: pixel ratio 1.5, 1024 shadow map).

## Scene
- Light: city.py rig. Sun at az -137, el 38, warm (1, .80, .60), plus a hemisphere fill, AgX tone mapping, warm fog past 260 m.
- The shadow box (120 m) follows the view target.
- Camera: perspective fov 28, starts at the overview angle (from the south-east, el 35). Orbit is drag to turn and pinch/scroll to zoom, with elevation clamped to 28–70°. The camera follows the hero, and "See the whole city" / "Back to me" glide to their views.

## Moving things
- Walkers on pavements and an auto-rickshaw plus scooters on the roads (option A paths).
- Sea shimmer in the water shader, tree sway in the leaf vertex shader.
- Birds take off when the hero comes near. The dog wags only while petted.
- Pins lift on hover. Motion is tied to state: no idle pulse loops.
- Later: place loops (Starbucks door, painter brush, man posting a letter, McD balloon), lamps at dusk.

## Hero
- Placeholder capsule (olive jacket, cream shirt, dark hair) plus a simple scooter.
- Later: export elements/hero.py at low poly with a walk/ride rig (Blender armature -> glTF animation) and the dog from animals.py.

## Interactions
- Pins open the case-study panel, with Prev/Next and a #hash deep link. The welcome card shows on the first visit; the passport has stamps and tasks; the proximity pill uses E.
- Moving: tap-to-walk (raycast on the ground; sea and buildings answer with a toast), WASD relative to the camera, the mobile joystick, and R or the Ride button for the scooter (trips over 40 m ride on their own).
- Sounds: option A's.
- Collision: city bounds, sea line, pier, and the place footprints (layout_plan sizes + 0.35 m).

## HUD
- First-pass option A components, unchanged, ready for the Figma round-trip (QUEUE: HUD design round-trip).

## Two views of one agency site (user, 28 Dec ~7 p.m., clarified ~7:30 p.m.)
- The main portfolio stays separate as the entry point. It will link to ONE site (an Easter egg or similar, still to be decided). That site has two views of the same content, and both serve the same purpose: services, pricing, process, work, contact.
  - The one-man design agency view (the studio page, "Classic").
  - The 3D city view ("City"). The city is not a page inside the portfolio; it is the agency site's second view.
- The City | Classic toggle lives on that site, switches between the two views and keeps the visitor's position.
- **Content source:** `portfolio-studio/src/content/site-content.json`. Its sections are services, process, plans, work, about, contact and loves. Each section has a `classic` CSS selector: the matching section on the live studio page (v27: `#sf-h`, `#hw-h`, `#pr-h`, `.st-workwrap`, `#about`, `#contact`). A `places` map gives each city place its sections.
  - Text is copied read-only from src/studio (SERVICES, PROCESS, PLANS, AboutStudio LINES, ContactStudio, StudioPage offer). Prices are still the studio page's placeholders.
- **City cards (rt/):** a place's panel shows its sections from that file, with option A's panel as the sliding card. My Studio = services + plans + process, My Work = work (case-study links), Say Hello = contact + booking, Travel = about, Starbucks / Nike / McDonald's = places I love. These are first-pass HUD for the Figma round-trip.
- **Toggle:** a persistent "City | Classic" control (top centre, in rt/).
  - Classic opens the studio page at `#/studio?at=<selector of the open card>`.
  - Classic to City opens `/city#<place-id>`. The deep link already opens that card and glides to it.
- **Still open:**
  - Which view a visitor lands on depends on the portfolio's link into the site (recommended: Classic with an "Explore the city" invite). That is the user's call.
  - The studio page still has its own copies of the text. It does not read site-content.json, does not scroll to `?at=`, and has no "City" toggle. Those changes belong to the session that owns src/studio.

## Milestones and how each one is measured
| M | What | Measure |
|---|------|---------|
| M1 | rt_export.py: ground + my_studio, then all 7 | per-asset MB, tris, meshes (rt/assets/manifest.json) |
| M2 | scene loads, render-like light, orbit | load ms, draws, tris, fps (in-page counter, ` key or ?stats) |
| M3 | pins, panel, welcome, passport | flow check in the browser via window.__rt |
| M4 | hero: tap, WASD, joystick, collision | walkable() checks at footprints, sea and pier |
| M5 | walkers, vehicles, sea, trees, birds, dog | fps before/after |
| M6 | real hero + dog rigs, place loops, AO bake, LOD | fps on a mid phone, MB |

## Measured, 28 Dec (rt_export full = through city.py's build, filler houses + street life included)
- Assets: 8.6 MB Draco total. Ground 5.7 MB and 1.04 M tris (661k solid + 380k leaf clumps). Places 0.34–0.62 MB each, 80–127k tris. The full export takes ~60 min on the CPU (city.py build ~10 min, then ground processing 22 min).
- Load: 1.15 s on localhost (ground visible at 0.58 s).
- Draws and tris rendered, shadow pass included: street view 112 draws / 1.6 M tris, overview 222 draws / 2.4 M tris.
- Speed: overview 4.3 ms per forced frame on this PC. Earlier, with the pane shown: 142 fps (old 2.8 M-tri ground). Not measured yet on a phone.

## Round 2, 28 Dec evening (rt_bake.py, rig_export.py, measure.js)
- Pipeline: `RT_OUT=rt/assets/src blender -b -P rt/rt_export.py -- full` (~60 min, paving kit no longer collapse-decimated) -> `blender -b -P rt/rt_bake.py` (~3 min: unseen faces dropped, paving decimated in-plane, region colour gains from rt/assets/colour_fix.json, plateau AO, props split, ground -> ground + ground_far). `?src` loads the unbaked files for A/B.
- Look check: `(await import('/city-src/rt/measure.js')).run('overview'|'street')` = region mean colour difference vs the final/ stills (same classifier as the bake). Against the stills as of 28 Dec ~9:30 p.m. (other builders re-render them): overview 26.4 -> 9.4, street 62 -> 5.0 (sea 16.6 -> 7.4, road 110 -> 12.9, roof 30.6 -> 7.2, sand 32.9 -> 19.9).
- Phone (375x812 emulation, pixel ratio 1.5): start view 1.83 M -> 0.83 M tris (118 -> 122 draws), overview 2.35 M -> 1.16 M; first load ground 5.3 MB -> 2.3 MB (+ my_studio 0.3), whole city 8.4 MB. Frame 3-7 ms forced (hidden pane, GPU shared with renders: not a phone number).
- Hero/dog/scooter: rig_export.py -> hero.glb (14.8k tris, walk/idle/ride), dog.glb (5.7k, walk/idle/wag), scooter.glb (density.scooter). Walk timeScale = speed / no-slide speed (hero 1.149 m/s, dog 1.199); game walk now 2.3 m/s (2x pace); the dog trots behind-right when the hero is within 10 m of its spot.
- Open: lamps and road-marking brightness missing vs stills (lamps not in the export?), flag pattern lost on paving, tree clumps read as cubes, sea has no texture/boats, sand saturation short (AgX + clipped gain), wall gains are large (>4x red): light rig vs Cycles, not albedo. Real phone fps not measured.

## Round 3, 28-29 Dec (lead review of r2)
- **Light = Cycles rig in the same units** (checked in Blender 5.3 with a calibration scene): sun 7.3 at 4300 K = three DirectionalLight 7.3, colour (1.343, 0.938, 0.606); FILL sun 1.36 (no shadow); sky = world #D8DADF x 0.13 as hemisphere irradiance pi*L; hemisphere ground = one bounce off the lit ground (albedo 0.50/0.42/0.34 x sun + fill + sky). Exposure 2^-0.12; AgX + "Very High Contrast" look patched into three's AgX (+0.36 EV, log contrast 1.6 about 0.7, sat 0.9; 3.6/255 mean error vs Blender's own curve).
- With unit gains and the r2 colours, walls/pavement/lawn already matched (gain 0.93/0.92/0.9; walls had needed 4.4). The rest were **albedo misreads in rt_export's node estimator**: a MULTIPLY tint read as the tint (road 8x bright). Fixed for unlinked tints; linked texture operands keep the plain mix.
- Remaining region corrections in colour_fix.json (albedo, not light): wall 1.55-1.59, pavement 0.71, sand 0.80/0.60/0.55, lawn 0.44/0.54/0.33, roof 0.35/0.26/0.18 (roofs are the worst estimator misread); road 1.0; sea colour from the ported shader x (0.62, 0.72, 0.73).
- measure.js vs the stills: overview 9.4 -> 4.8 (pavement 2.6, wall 4.6, sand 20 -> 3.0, sea 7.4 -> 1.4, lawn 3.2, roof 7.2 -> 15.9, road 13 -> 17.6), street 5.0 -> 3.8 (road 2.5). The overview road disagrees with the street still (overview wants x0.5, street 1.0): left at 1.0 so the white paint stays white.
- **Gait**: walking 1.4 m/s (was 2.3), walk timeScale = speed / 1.149 (rig stride/cycle) = 1.22; trips > 40 m ride the scooter. Planted foot world speed (in-page, 120 Hz steps): median 0.010 m/s both feet (0.25 m/s without the scaling).
- **Instances**: rt_export dropped every collection/geometry-node instance. rt/rt_instances.py (CPU, ~29 min) -> instances.glb 1.7 MB + instances.json: 452 templates, 971 instancers (people 100 at <= 1.6k tris, 54 lamps, 161 pits, 110 round trees, cars, scooters, cycles, 15 signals, carts, chai stalls, benches, dogs); 35 shared templates = InstancedMesh, 417 one-offs merged per look in the page.
- **Detail**: paving flags ported from street_mats.flags (0.45 x 0.30 half-bond, per-flag tone, joints, fade past ~8 px); sea ported from _sea (teal noise ramp, foam band at 75.5 m + broken 2nd line, wave normals); leaf cards (canvas leaf texture, alpha test, outward normals) over the clumps, instanced crowns = cards only with a shadow-only core; dog body 2550 -> 4200 tris + underside shade (belly line).
- **Phone** (375x812 emulation, pixel ratio 1.5 cap, 562x1218 canvas, forced frames + gl.finish; pane hidden, GPU shared with the G3 render): start 1.7-3.2 ms (179 draws, 1.44 M tris incl. shadows), overview 3.2-3.7 ms (264 draws, 1.79 M). Download 10.6 MB total.
- Open: real phone fps; roof/lawn albedo still corrected per region (fix the estimator per material, or bake Cycles diffuse colour); lamps have no dusk glow; boats come in as one-off instances (not checked on screen); capsule walkers + box traffic still the moving life.
