# Island chain assets (for the page / R3F helper)

Built by `island/island.py` (Blender, via `bash island/run.sh`), shrunk by `island/shrink.sh` (palette + meshopt + quantize).

## Files (island/assets/)
- `isl_studio.glb`, `isl_work.glb`, `isl_travel.glb`, `isl_brands.glb`: one per island, load island by island (studio first).
  Each holds `static_<id>` (plinth, places, props; the bridge to the next island east belongs to the west island), `trees_<id>` (sway these), and on studio/brands a `boat` / `skiff`.
- `island.glb`: all four in one file, only for the stage-1 page (`index.html` loads it). Do not ship both.
- Materials: `PaletteMaterial` (everything) and `GlowMaterial` (lamp heads, windows, skylights, rickshaw glass, scooter lights). Make `GlowMaterial` emissive at dusk. Colour + baked AO are in `COLOR_0`; use `vertexColors: true`.

## Round 3 (look)
- My Studio, Travel and McDonald's are procedural now (`studio_hall`, `globe_landmark` + `travel_kiosk`, `mcd_shop` in island.py), not decimated city models. Place keys and `places{}` fields are unchanged; positions moved: brands island is now Starbucks (west), McDonald's (centre, hero), Nike (east).
- Paving = 1.2 m running-bond tiles with 4.5 cm joints (darker core shows through). Kerb band = hedge runs + grass strips with tall tufts; lawns have tufts along their edges; open-paving check is a 2 m grid (no patch over ~3 x 3 m off the path).

## island.json
Coordinates are Blender metres: x east, y north, z up. In three.js: `(x, z, -y)`. Water is z = 0, paving `top` = 1.0.
- `islands[]`: `id`, `name`, `glb`, centre `cx, cy`, half sizes `hx, hy`, corner radius `r`, `bounds [x0, y0, x1, y1]`, `frame {target [x,y,z], radius}` (camera framing for one island), `places[]`, `tris`, `empty_cells` (density check, should be 0).
- `bridges[]`: `from`, `to`, `width`, `path [[x, y, z] ...]` (deck centreline, kerb to kerb, arched).
- `places{key}`: `island`, `x, y` (centre), `z` (floor it stands on: terrace for My Studio / My Work), `w, d, h`, `pin [x, y, z]` (where the pin floats).
  Keys: my_studio, home, my_work, how_i_work, travel, say_hello, starbucks, nike, mcdonalds.
- `walk[]`: walkable floors. `kind: island` (rounded rect `cx, cy, hx, hy, r, z`), `terrace` / `lawn` (box `x0..x1, y0..y1, z`), `pier` (`path`, `width`).
- `ramps[]`: `steps` (box `x0..x1, y0..y1`, rises `z0 -> z1` towards `up`), `footbridge` (`path`, `width`, over the work-island pond).
- `colliders[]`: `[cx, cy, cz, hx, hy, hz, rz, island]` boxes (half extents, rotation about z in radians) for Rapier cuboids. Covers places, walls, hedges, fences, balustrades, bridge parapets, trees (trunks), props.
- `spots{}`: named marks: `dog` (where the dog lies), `cricket`.
- `start`: island the visitor starts on.
- `plinth`, `trees`: stage-1 page compatibility only (`plinth` = half sizes of the whole chain).
- camera: `{dir [x,y,z], fov}` suggested view direction (target -> camera) so the chain reads upper-left -> lower-right like the reference.
