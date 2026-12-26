# City layout (plan, 27 Dec)

**Goal:** one big spread-out city on one continuous street ground that fills the screen and runs past it. Each of the user's places is its own house in its own part of the city, with a sign pill and a coral map pin. Brand places sit between them, and the visitor walks from place to place.
**Must stay:** the audited look of every parked element: same camera angles (az -45, el 35, ortho), same sun and light rig, no rotation. All pins coral. Shared street colour (228,215,203).
**Proof:** `python layout_plan.py` checks the spacing and frame rules (the asserts) and redraws `layout_plan.png`. Each assembly step below has a numbered audit.

The coordinates live in `layout_plan.py` (PLACES, STREETS, ROUTE). `city.py` should import them, not copy them.

## Units and datum
- Plan units are metres: x = east, y = north, origin = middle of Main Street below Studio Square. Scene units = metres × MU (MU = TOWN_SCALE / 1.75 = 0.2114).
- Height datum: the plot top sits flush with the pavement top (ground.py PAVE_Z = 0.115 m above the asphalt). Every element root goes at z = PAVE_Z·MU.
- Each audit plate (2.2 units = 10.4 m square) becomes that place's **plot**. The plot's front (-Y) edge touches the back edge of the pavement.
- **No rotation.** Every element was lit and audited with its front facing -Y, toward the sun and the camera. So every place faces a street or the square on its south side.

## Overall shape
- A grid city about 230 × 120 m, with filler blocks past every edge so the ground never ends inside any frame.
- **Coast along the north:** coast plots (y 51–66), then the promenade (66–70), the beach (70–76) and the sea. On screen the sea is the top band.
- **Pier:** 3 × 30 m, at x -82. The **lighthouse** stands on the pier head (-82, 102), at the top centre of the overview.
- **Districts:**
  - South, Market Lane: arrival, Home, Starbucks.
  - Centre: Studio Square with My Studio, plus Square Gardens (park) to the east.
  - West, Main Street: Nike, My Work, How I Work (the work quarter).
  - North, Harbour Road coast: Arcade (at the pier), Mimi's Poha, McDonald's, Travel, Say Hello.
  - East blocks: filler houses and street life.

| Street | Axis / at | Carriageway | Pavement each side | Corridor |
|---|---|---|---|---|
| Main Street | E-W, y 0 | 7.0 m, dashed | 3.0 m (street trees fit) | 13.0 m |
| Market Lane, Harbour Road | E-W, y -40 / +46 | 5.5 m | 2.5 m | 10.5 m |
| Centre Avenue (stops at Main St), West St (x -40), East St (x +40), Pier St (x -104) | N-S | 5.5 m | 2.5 m | 10.5 m |

- Kerbs are 0.25 m wide inside the pavement (ground.py defaults).
- Each junction is ONE `make_road_area` polygon (no seams).
- Zebra crossings go where the route crosses: (2,-40), (3.9,0), (-40,5), (-100,46), (-40,50), (40,50).
- Studio Square is brick, x -15..15, y 6.5..24, with the ground fix: (182,160,137) and a 0.30 m pale border.

## Places (plot centres in metres; route order)
| # | Place | Plot centre | Script | Why here |
|---|---|---|---|---|
| 0 | Arrival (bus stop) | (0, -47.5) | small prop | Bottom centre of the overview. From here, the Studio pin sits straight up the avenue: the first sight. |
| 1 | Home (cottage) | (-20, -29.6) | to build | Quiet residential lane. "Who I am" before "what I do". |
| 2 | Starbucks (brand) | (20, -29.6) | diorama_shop.py | Coffee across the avenue from Home, between Home and Studio. |
| 3 | **My Studio** | (0, 29.2) | diorama_studio.py | Heart of the city. Fronts the square, where the hero waits. |
| 4 | Nike (brand) | (-27, 11.7) | diorama_nike.py | Between Studio and My Work, on Main Street. |
| 5 | My Work (gallery) | (-58, 11.7) | diorama_work.py | Work quarter, first stop past West Street. |
| 6 | How I Work (workshop) | (-88, 11.7) | to build | Next to My Work: what I made, then how I make it. |
| 7 | Arcade | (-82, 56.5) | to build | Seaside arcade at the foot of the pier. Detour: pier and lighthouse. |
| 8 | Mimi's Poha (stall) | (-48, 56.5) | to build | Food on the promenade. |
| 9 | McDonald's (brand) | (-12, 56.5) | diorama_mcd.py | Between Poha and Travel. Directly behind Studio, so the coast reads busy. |
| 10 | Travel | (24, 56.5) | diorama_travel.py | Harbour side: departures by the sea. |
| 11 | **Say Hello** | (60, 56.5) | diorama_hello.py | End of the walk: the contact call. |

**Route (dotted line in the plan):** arrival → north up Centre Avenue (Home on the left, Starbucks on the right) → cross Main Street into Studio Square → west along the north pavement of Main Street (Nike, My Work, How I Work) → north up Pier Street → east along the north pavement of Harbour Road (Arcade, Poha, McDonald's, Travel, Say Hello). The walk stays on pavements and crosses only at zebras.

## Spacing rules (checked by the asserts in layout_plan.py)
- Places on the same street: plot centres at least 30 m apart. Across a block: at least 28 m (closest now is Studio / McDonald's, 29.8 m, across Harbour Road). At least one filler house between neighbouring places on one frontage.
- A brand place sits on the route between two of the user's places, never two brand places in a row.
- No plot enters a street corridor. Overview pins (tips about 9 m up) are at least 60 px apart at 1600 px (closest now: 233 px) and at least 8 m inside the frame.
- Props near streets: tree pits, corner groups, benches and planters stay at least 1.0 m from any kerb (72 px at place-camera scale; Say Hello's rule asked for at least 40 px).
- Street trees: Main Street only (3 m pavement), every 12 m, never in front of a door or sign. They follow the My Work r5 cover rule: 10% or less of any opening.
- Lamps: every 18–20 m, alternating sides, at least 4 m from a place's door.
- Filler houses stay at or below the eave height of the nearest place, and never inside a place's camera wedge (the 20 m strip south-east of its plot).

## Cameras (all orthographic, az -45 / el 35, the audit angles)
- **Overview:** ortho width 168 m (35.5 units), 1600 × 1200, target (-27, 47, 0). This frames screen u -70..98 m and v -32..92 m; the dashed blue shape in the plan is that frame on the ground. Scale is 9.5 px/m, so a 7 m building is about 66 px wide and a 3D pin only about 12 px. So the overview renders **no 3D pins**: the page draws `pin_sprite_coral.png` at a fixed size on each place's projected pin anchor (exported as JSON per camera), with the subtle bob.
- **Place cameras (one per place):** ortho width 22 m (4.65 units) at 1600 px = 72.7 px/m. That is the same scale as the 1200 px audit frames (72.5 px/m), so every px rule in QUEUE.md carries over 1:1. Target = plot centre + (0, 0, 2 m). These renders show the 3D coral pin and the sign. Paving and roads run out past all four edges.
- **Walk camera:** ortho 30 m, same angles. It follows the hero along ROUTE between place cameras (page-side pan, no new render style).

## Dropping the plinths, and the open fixes the layout must respect
In city mode each element skips:
- `read_factory_settings` and the render block
- the backdrop plane and its gradient material
- the plate box: replaced by a flush 10.4 m plot slab, top face only, shared street colour (228,215,203), ground.py slab tones
- the plinth recess box
- WORLD / SUN / FILL / SPILL (all scripts use the same 0.13, 7.3, 1.3, 1.0: built once in city.py)
- the self-check and render call

Everything else stays, including `make_sign`, and `make_pin` with the theme forced to `coral`.

Open fixes to do when each element is placed:
- **All:** one ground colour (228,215,203). Pins coral (Travel butter, Work teal and Hello lilac switch). Signs: every front is sunlit (no rotation), so warm sign themes. Measure px on the place camera.
- **My Studio:** optional tint pass on the blossom (225,190,180), the lawn shade (112,126,70) and the lantern pool.
- **Travel:**
  - globe 0.3 m to the lip, at least 8 px clear of the shutter
  - fingerpost 30–45 px beside the globe, and the bench 35–45 px from it: one plaza corner
  - window glow +25%
  - 2–3 low planters at the house foot
- **My Work:** tree moves into open paving right of the window (10% or less cover on door and window). Fascia (70,68,64).
- **Say Hello:** corner group and tree pit at least 1.0 m from any kerb once the plate is gone. Lamp pool sat 0.18–0.22 at L 228–234, and at least +8 L over the real street (grade it on the shared ground, not the plate).
- **Starbucks:** less wood (30%) and less orange, cleaner emblem, deeper fascia green, parasol dark side. The backdrop shadow goes away with the backdrop.
- **McDonald's:**
  - figures in shade
  - interior standers
  - roof plants
  - a striding figure front-left
  - the sitter hidden by the parasol
  - balloon
  - the pendant clip
  - tree table off the tree pit
  - yellow
- **Nike:** check the neutral swoosh side; trainers must not read as boots; blacks; rim top.
- **Ground kit:** brick square colour and border; pavement drift (patch means 174–194); no dash runs of 3 or more.
- **Tree:** base contact shadow, flared roots, denser crown.
- **People:** cloth shade sides not inky, lit ×1.12.
- **Lamp:** lantern head readable at 300 px.

## Refactor each element needs
1. **Diorama scripts** (studio, travel, work, hello, shop, mcd, nike) all copy the same rig at the same line ranges. Each needs:
   - one `CITY = os.environ.get('CITY_MODE') == '1'` flag and about six `if not CITY:` guards (the blocks listed above)
   - with CITY on, `make_pin(..., 'coral', ...)`
   - at the end: move all new objects into collection `<name>` and save `elements/blend/<name>.blend`

   The camera block stays, because signs and pins face the camera when they are built. The city's camera uses the same angles, so nothing changes. A loader that runs the scripts with `runpy` would avoid touching them, but the plate, backdrop and render still have to be skipped, so the guards are needed either way.
2. **city.py** (new): one rig (render, sun, fill, world, grade), the ground net from ground.py, then each place as a **linked collection instance** at (x·MU, y·MU, PAVE_Z·MU) with rotation 0. Linking keeps each place's own materials (hello, travel and work look up `bpy.data.materials[...]` / `objects[...]` by name, so they would clash in one scene) and keeps memory low. Repeated props (trees, lamps, people) are instances too.
3. **Function-based elements are ready:** `make_road / make_road_area / make_pavement / make_kerb / make_crossing / make_lane_line` (ground.py), `make_lamp`, `make_person`, `make_animal`, `make_hero`, `make_sign`, `make_pin`.
4. **tree.py has no build function** (module-level studio script). Extract the My Work r5 tree into a `make_tree(loc, scale, variant)` (new `street_tree.py`, as LESSONS says) and fix the tree's open mistakes 1, 2 and 5 there.
5. **Missing elements:**
   - a low-detail **filler house** kit (3–4 variants in the shared palette; no sign, no pin)
   - a bus-stop prop
   - the queued places (Home, How I Work, Arcade, Poha) and the coast element (sea, beach, promenade, pier, lighthouse)

## Assembly order (one element at a time; quick low-res test first, auditor subagent, results logged in AUDIT.md and LESSONS.md)
1. **City mode in diorama_studio.py only.** Audit: place-camera render vs studio_r5.png. Material medians on masks within 5 L. Sign and pin clearances re-measured. No plate edge or backdrop pixel anywhere.
2. **Ground only:** street net, plots, square, park, coast stub, filler ground past the edges. Audit:
   - overview and two place cameras
   - ground fixes 1–3
   - the ground fills all four edges in every camera
   - plot slab flush with the pavement (no step at 72 px/m)
3. **My Studio** onto the ground, with its tint pass. Audit: place camera and overview.
4. Then **Starbucks → Nike → My Work → McDonald's → Travel → Say Hello**, each with its open fixes. Each audit:
   - its place camera vs its audit render
   - kerb clearances of 1.0 m or more
   - overview: pin spacing, and at least 70% of the front facade visible (object-index pass), so no neighbour hides it
5. **Street trees, lamps, filler houses.** Audit: overview reads as one city, not islands. Facade cover per place stays 70% or more.
6. **People and animals** along the route, and the **hero** in Studio Square. Audit at walk-camera scale.
7. **Queued places as they get built** (Home, How I Work, Arcade, Poha, coast). Each goes into its reserved plot with the same audit as step 4.
8. **Town-wide light test** (people shade, teal shadows, pool grading on the real street), final render settings, and the pin-anchor JSON export for the page.

## Decision 27 Dec
- Pins: ONE colour (coral) on EVERY place, the user places and the brand stores (Starbucks, McDonald's, Nike) alike.
- Pins: 3D pins only, also in the whole-city view (user, 27 Dec). Scale them up for the overview (make_pin scale) so each reads at >=28 px; keep the >=50 px roofline clearance rule at that camera.
