# City build lessons (read this first, every round)

Every builder reads this before touching Blender. After every audit, add what was learned: one line, only if it would change what the next builder does. Remove a line when it stops being true. Keep it under 40 lines.

## Target
- The target is the user's own images in ref/user_*.jpg (isometric dioramas, lit interiors, base plates). Never judge against web photos or a guessed style. (Cost of getting this wrong: 5 tree rounds and 2 house rounds on a "handmade card model" style he never asked for.)
- Look at the references BEFORE building, and write down what they show.
- The auditor scores against the same saved references every round, with the same sub-score table, so percentages compare.

## Process
- One element at a time; 4 to 5 audits; park with % and open mistakes in QUEUE.md.
- Builders must measure their own render against numeric targets (brightness, ratios, colours) before handing back. Rounds where targets were numeric got fixed; vague ones ("make trunk realistic") did not.
- Every audit must say what is already right and must not change. Without it, fixes break good parts (tree r3 lost its gaps; r5 lost its contact shadow).
- Do not overshoot a fix: give a range, not a direction (canopy went 9% open -> 49% open).
- Check each fix did not remove something that was masking another fault (deleting the painted contact disc left the tree floating).
- Renders take 30 to 90 s; do several quick low tests, then one final. Turn adaptive sampling off or 400 samples finish in seconds and under-sample.

## Lighting and colour
- High-key studio light washes colours out: set base colours much stronger than the target and measure the rendered result (door needed #7449F0 to render as #B9A8F0).
- Grounding: every object needs a visible cast shadow AND darkening at the contact line. Measure floor beside the object vs far floor.
- Interior glow only reads if windows are clearly brighter than the walls; that needs a slightly dusk exposure, not more lamp power alone.
- Lit wall to shaded wall ratio about 1.5; flatter than that looks like a toy.

## Materials and form
- Nothing flat-coloured: every surface needs visible texture at render size; check local standard deviation against the reference surface.
- Regular procedural patterns read as CG (even helix trunk, identical tiles, uniform granules). Break pitch, size and rotation.
- Foliage as flat triangles or balls reads low-poly; use small varied leaf shapes in draped masses with gaps.
- Thin things vanish at town size: design trunks, posts and frames to survive at 60 to 120 px.

## Efficiency
- Brief the builder with: keep-list, numbered fixes with numbers, measurements to report. Skip prose.
- Send the user the render with my own honest read first; do not wait for the audit to say what I can already see.

## From diorama house audit 1 (48%)
- Reference numbers to hit (measured on user_10/user_11): window to shaded-wall brightness 1.35 or more (refs 1.7 to 1.9); backdrop pale, L about 195 to 205, nearly flat; image contrast p5 about 65, p95 about 220; floor shadow about 0.5 of floor; contact line at the plate about 0.35 to 0.45 of floor; wall texture SD 4 to 6.
- Light a building so one visible wall is lit and the other in shade BEFORE anything else; equal walls kill the form and the glow.
- A dim grey-taupe backdrop reads muddy; the references are light and clean.
- Secondary brand-colour parts (shutters) must share the door's material, and be measured too.
- An empty quadrant on the plate reads unfinished: every plate gets one hero prop (a tree) plus 8 to 10 small ones.

## From diorama house round 2 build
- An iso camera looking down makes wall glass mirror the ground, and AgX caps warm glow near 40% saturation at window brightness: use glossy-only highlight cards, warm interior surfaces, shadow-opaque glass and a low-watt amber lamp.
- Audit numbers for bump are a starting point only: the specified plaster bump (350 / .15) gave SD 1.3; scale 110 / strength .7 reached SD 4.2. Tune to the measured target, not the recipe; then check by eye it is not speckle.
- Bevels under a pixel are wasted; size them to show at the render size.
- A hero prop must not hide the building's windows or glow; place it clear of the facade.
- Strong sun turns the floor shadow blue against a cool backdrop; keep shadow hue neutral-warm.
- Builder rounds with 9 test renders take 30+ minutes: cap at 5 tests, fix the top 5 items, leave the rest for the next round.

## From diorama house audit 2 (57%)
- Change a measured parameter at most 2 to 3x per round and re-measure that patch on a low test before the final; three fixes overshot this round (smooth plaster -> speckle, dull deck -> candy orange).
- No prop may overlap a window or the glow from the camera's view.
- My own eye was wrong twice by number (shadow darkness, roof/grass saturation): state doubts to the auditor as questions and let it measure.
- Soft, large, warm sun first: pale warm shadows (sat 12% or less, soft edge) are what let golden windows win. Reference shadow: about 0.45 to 0.6 of floor.
- Texture must be fine: check the wall SD also after 4x downsample; if grain survives that, it is speckle.
- Reference colour anchors: deck sat about 50%, L about 150; grass L 130 to 140; window glow hue 29 to 38 degrees.

## From diorama house round 3 build
- Sun azimuth decides which props sit in the building's shadow: trace it before placing a hero prop.
- Under AgX, darkening a base colour raises its saturation: desaturate as you darken.
- Never post-grade saturation on the PNG; it hides scene colour errors (removing it recoloured tiles and door).
- Rounds still run 30+ min with 30+ tool calls. Next briefs: at most 3 fixes, at most 3 tests, reuse the measuring script (scratchpad m.py; copy it into city-src/tools).

## From diorama house audit 3 (65%)
- When warming the light, hold backdrop and wall saturation; before the final check p5/p95 (want about 70 / 225) and that the lit wall is clearly lighter than the backdrop.
- The reference glow comes from GOLD glass against NEAR-NEUTRAL walls (wall sat 2 to 7%), not from raw lamp power. Keep walls nearly white.
- Backdrop: vertical gradient cool top #BCC3C9 to warm bottom #D4CECA; a flat backdrop reads dead.
- Everything in one hue band (24 to 30 degrees) is a beige wash: keep greens, purple, roof and neutrals separated.
- Vegetation greens: sat 60% or less, L 110 to 125, small leaves with value variation; sat 80 to 90% reads toy.
- A hero tree needs about 40% of the building's height in crown width, with branch tips showing.
- Record the measuring method (box mean vs p90) with each number, or rounds cannot be compared.

## From diorama house round 4 build
- A cool backdrop under warm sun gives blue shadows, and gold glass at L 210+ clips red: fix p5, shadow ratio, shadow hue and clipping together, and re-measure the KEEP items on the final (shadow went 0.59 -> 0.48 and blue again; clipping 0.22% -> 1.14%).
- Builders must list every change beyond the brief; unrequested look changes (contrast preset, exposure) move every measured number.
- 4 fixes / 4 tests took 20 minutes: keep that budget.

## From diorama house audit 4 (73%)
- When correcting a measured fault, move HALF the gap and re-measure (greens, glass and deck spill all overshot).
- Measure the REFERENCE before calling something a fault: the blue 0.48 shadow equals user_10's (0.48, hue 212, sat 20%). Blue-ish soft shadow on a cool backdrop is right.
- Reusable as-is for every later building: plate, lights, backdrop, camera, grade. After their fix: plaster (shaded SD 5 or less), glass and glow rig (clip under 0.3%), roof colour (#E8A07A family, hue 22, sat 50%, L165).
- Hero tree: crown about 0.4 of plate width and 0.75 of house height, trunk mid-brown (#6B5238), overlapping clusters, upright.

## From diorama house round 5 build
- A hero tree shades everything under it: re-measure deck, shaded wall and glow after placing it. Check from the camera that the crown covers no window (it covered the side upper windows again in r5).
- 600 px tests read plaster SD about 1.5x low; do the texture check on a 1200 px crop.
- Give tree size as a fraction of the HOUSE (crown top no higher than the eaves, width 0.4 of plate), not a multiplier; "x1.7" made it as tall as the house.
- A 1200 px, 400-sample final with a 100k+ petal tree takes about 10 minutes: plan for it.

## From diorama house audit 5, final (77%)
- Size and placement are separate fixes: after scaling any prop, check its clearance from the final camera (0.15 units clear of eaves and windows).
- A dense crown self-shadows into a dark crescent: petals need translucency (about 0.4) and a small fill aimed at the tree only.
- Shaded walls pick up warm bounce and go tan: add cool fill until shaded-wall saturation is under 8%.
- State the mask/box used for every measurement; builder and auditor numbers disagreed when masks differed.
- REUSE for every later building (copy from elements/diorama_house.py): plate, plaster, roof tiles, glass and glow rig (check each window's p90), lights, backdrop, camera, grade, planters/hedges, grass, gravel, lanterns, bench. NOT reusable yet: deck wood (too saturated), blossom tree (shading, trunk, placement).

