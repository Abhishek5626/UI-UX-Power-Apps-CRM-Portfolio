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

## From shop round 1 build
- Reusing the house rig works: first round in 15 minutes with glow, backdrop, shadow and clipping already on target.
- The iso camera shows an interior only within about 0.3 units of the glass: put counter, people and furniture at the glazing.
- Dark materials on a shaded, raised face get no ground bounce and go near black (lit/shaded 3 to 4, want about 1.5): add a low cool fill or lighten the shaded cladding.
- A big roof plane dominates the picture from this camera: break it with seams, skylights, plant boxes or a lower pitch.

## From shop audit 1 (70%)
- Dark brand colours need their own fill; a rig tuned on white plaster crushes them (green wall L26). Add a cool area fill on the shaded side until dark cladding is L55+ and p5 is about 65.
- A roof seen from above should be greyed and lightened (sat about 12%, L about 130), not the brand colour at full strength, and should take under about 9% of the image.
- Lettering needs a dark band behind it; white letters on glowing glass vanish.
- People: at least 4 to 5, with head, torso, arms and light clothes; dark pegs read as posts.
- Signs are drawn in Blender (curves/meshes), never a downloaded logo file.

## From shop round 2 build
- Calibrate area-fill watts on a test; "0.3 of the sun" by formula overshot 2.5x.
- Warm sun yellows a grey-green: set the base bluer (#58727A rendered as the target #6F8478 family).
- A tall sign pylon throws a shadow across the roof: check where it lands before the final (move the sun a few degrees or shorten the pylon).
- Removing something to hit a clearance number (an interior figure) is a change to declare, not a fix.

## From shop audit 2 (75%)
- Judge a brand mark at render size (about 80 px): if the silhouette is not the logo, rebuild its big shapes (face, crown, two raised tails), not finer lines.
- The sun is shared by the whole town: never rotate it to fix one building. Move or resize the object that casts the bad shadow.
- Per-pane glass clipping must be measured (one pane reached 46%); cap each pane under about 28%.
- Trees: uneven clumps of different sizes in one canopy; equal balls read as topiary.
- Fill the interior tables with seated people; empty lit rooms look like a showroom.

## From shop round 3 build
- Sun-side signs shadow the roof or facade: place tall signs down-sun of the building, fully on the plate (not hanging off its edge).
- When a big object moves, re-check the composition: what it leaves behind (a stub pier) and whether the plate still feels balanced.
- A logo drawn from thin strokes fails at 80 px three rounds running: build it as a few bold filled shapes and test the 80 px silhouette alone before the scene render.

## From shop audit 3 (78%)
- Never move a reference's signature element away to fix a shadow (the sign through the roof IS the shop). Keep it attached; put it at the down-sun end of the building so its shadow falls off the building. The sun still never rotates.
- A logo is best made as a flat image drawn by our own script (PIL, 1024 px, bold filled shapes) and mapped on the disc; check it downscaled to 95 px before using it.
- Added cool fill lights tint the floor shadow blue (sat 15% -> 28%): keep the backdrop shadow at sat 20% or less (user_10's value) after adding any light.
- A structural piece must carry something: no stub piers.

## From shop round 4 build and audit 4 (80%)
- Measure the signature element against the reference every round (sign disc / wall height: user_04 0.84); shrinking it to dodge a problem is a regression.
- The backdrop shadow's colour comes from the overhead fill, not the side lights.
- When a builder fails the same item twice, I do it myself (the emblem: tools/emblem.py draws it; four builder rounds failed).
- When one element is removed (a pier), check what the facade lost (wood/green balance: user_04 is about 32% wood, 53% deep green).
- Brand deep green needs lit L under about 75 (#23483A family); fill light turned it sage.

## From shop round 5
- A flat sign on a wall seen by the iso camera is sheared; that lean is correct perspective, not a mapping bug (I misread it once). Check by de-shearing the crop before calling it wrong.
- A pane's mean brightness is set by its dark contents (people, furniture), not floor light; judge panes by p90.
- Reuse for later shops: emblem() with explicit UVs, people builder, paving, pylon, slatted screen, fascia lettering band.

## From shop audit 5, final (82.5%)
- When restoring a material the reference has, measure its SHARE against the reference (user_04: wood about 30% of the non-glass facade); the fix overshot to 64%.
- Wood under this warm sun renders orange: base toward #8D5432 (sat x0.7, value x0.75).
- Small signs: an emblem needs cream under about 30% of the disc and striped (not solid) tails to read; the small wall emblem needs to be 1.3x larger or dropped.
- People: bend forearms about 40 degrees; straight-down arms read stiff.
- REUSE for later shops: paving, people (bend arms), emblem-on-disc method, pylon, fascia lettering, slat screen (half width), shopfront and interior rig, parasol and furniture (new colour per shop), street tree, shade fill.

## From McDonald's round 1 build
- Under AgX a sunlit yellow only stays saturated when its base is dark (#968600 gave 221,181,82); brighter bases wash to peach. Use emission for brand yellows instead of albedo if it must be brighter.
- Third building, first round in 18 minutes with clip, p5/p95, shadow and glass already on target: the reuse list works.
- Builders must not overwrite shared tools (city-src/tools is read-only for builders; scratchpad files are theirs).

## From McDonald's audit 1 (71.5%)
- Size a sign as a ratio of wall height MEASURED IN THE REFERENCE before briefing it (my brief said 0.8 for the M; user_03 is 0.5, user_02 0.4). The 0.8 figure was the coffee shop's and does not transfer.
- White buildings: the shop's shade fill (made for dark green) flattens whites to 1.09; cut that local fill until white lit/shaded is about 1.3. Sun and world stay.
- Roofs seen from above: L about 160, not the wall colour; give them planters or a skylight.
- Every interior person needs hair and a coloured top (sat 40%+); cream figures are ghosts.
- Brand red: rendered green channel under 50 (#C8201A family); coral reads cheap.

## From McDonald's round 2 build
- Under AgX a lit yellow cannot be both bright and saturated (about 205,160,50 is the limit); do not chase (250,200,50). Compare against the references' measured yellow instead (user_03 mean 225,182,67).
- A coral red is gloss mirroring pale paving: cut specular, not the base colour.
- Builders must open their own final render once before reporting.

## From McDonald's audit 2 (78%)
- When adding props, count them against the reference; remove one for every one added beyond it (roof had 8 objects, user_03 has 3). Calm beats busy: user_10 has one focal tree and no crowd.
- Clothing saturation: 65% max outside, 60% max inside; lime and pure red tops shout.
- Brand colour targets come from the reference's measured pixels (user_03 arches mean 222,178,70, p90 253,220,63), not from the brand hex.
- No lamp may sit on a figure's head from the camera; check pendants against people.
- Blank placeholder signs read as unfinished: give menu boards simple coloured tiles and a header.

## From McDonald's round 3 build
- Brand yellow recipe that works under this rig: base #A89700, roughness 0.35, emission #FFC800 at 0.12 -> rendered about (216,175,77). Emission above that or a brighter base only adds blue (peach).
- Moving people out of one crowd makes another: give each figure a spot on a spacing grid (0.25 units apart minimum) rather than "move two".

## From McDonald's audit 3 (80.5%)
- Match a brand colour's p90, not only its mean (highlights carry the "bright yellow" read).
- RIG-LEVEL, decide at assembly, not per building: auditors on three buildings asked for a deeper ground shadow (L119 here vs user_10's 97) and whites at 1.42. Test one town-wide change (world -15%, sun +10%) on all parked elements together before adopting it.
- Skin inside warm rooms washes out: interior figures need skin value x0.8.
- Auditors: write the section to a temp file, count words, then append (two commands).

## From McDonald's round 4 build
- Brand yellow is settled: three more variants all failed on blue; keep base #A89700 + emission #FFC800 at 0.12 and stop spending rounds on it.
- Check wood saturation on a 1200 px crop; 600 px reads about 6 low.
- Explicit coordinates for people work (min gap 0.40, max 4 per 0.75 square). Do not empty a table under a parasol: seated pairs give the scene its story.

## People and animals (user's reference, 26 Dec: ref/user_12_people.jpg)
- THE target for every human and animal: stylised 3D figures, clay/vinyl-toy finish, about 6 heads tall, long legs, broad rounded torso, big simple hands, small feet in real shoes, simple faces (nose, small or closed eyes, brows, smile, beards/glasses as shapes), sculpted hair, REAL clothing detail (denim weave and seams, knit, printed shirts, belts, rolled cuffs), a prop that tells who they are, lively asymmetric poses. Animals in the same style (cat, dog).
- Build our own characters in this style; never copy a specific character from the reference.
- The peg people in the house/shop/McDonald's renders are placeholders until this element is done.

## From McDonald's audit 4 (83%)
- Skin under warm lamps needs about 20% less value than outdoor skin (target L170 to 185).
- Two auditors in a row named "peg people" as the main thing separating buildings from the references: the people element comes before any building's final round.
- Menu boards: 2 x 2 large tiles (each 35% of board width) with bun, patty and a green line, plus the red header; small rings read as dice.

## From person round 1 build
- Body method that works: Catmull-Rom lofted tubes per garment, fused by voxel remesh + smooth; hair/beard as solidified subsurf shells. 400 samples renders in under 30 s.
- Check limb overlap from the camera before posing (a prop hidden behind an arm is wasted).
- Never put emission on clothing; it reads as glowing fleece.
- At true town scale a person is about 52 px tall: detail below about 3 px is invisible there, so the town version needs only silhouette, colour blocks, hair and one prop.

## From person audit 1 (42%)
- Reference people, measured: head / height 0.19 to 0.21 (bigger head than I briefed), short visible neck, hands about 0.8 of head height, feet about 0.9; eyes = white discs 0.11 of head width with a pupil, spacing 0.30; hairline brows; small skin-coloured nose; closed line smile; beard one hair-coloured mass.
- Reference cloth is thin, saturated (shirt sat 55 to 79), weave period under 0.4% of figure height, with crisp collar flaps on a band, buttoned placket, cuff bands, chest pocket, straight hem; jeans have waistband, fly, pockets, stitch lines, cuff about 3.7% of height. Shoes near-white (value 92) with a coloured sole.
- Never emission on clothes. Shoes must not match the ground colour (they vanish at town size).
- At 78 px only colour blocks, head and the cup survive: choose each town figure's top/legs/hair colours to contrast with paving and each other.

## From person round 2 build
- Set proportions as ratios, not multipliers (opening a neck lowered head/height). A collar fall over about 2 cm becomes a shoulder plate.
- Faces: white eye discs with centred pupils and no lids look startled; a beard drawn as a dark outline reads as a mask. Eyes need an upper lid or a brow sitting on the eye, and the pupil large (about 60% of the disc).
- Same-side arm and leg must oppose in a walk (left arm forward with right leg).

## From person audit 2 (47%)
- Never outline features with grooves or dark lines; make hair, beard and brows SEPARATE raised masses in a contrasting dark colour (about 35,28,26, roughness 0.7) on matte skin (roughness 0.6, no clearcoat). Hair 8 to 12% of head proud in 5 to 7 merged clumps; beard 4% proud, bevelled.
- Reference face recipe: lidless white discs 0.09 of head width, pupil 0.55 of the disc, arched brows 1.3 discs above the eye centre, skin-coloured nose, mouth one thin curve 0.3 head wide (red-brown on dark skin), plain ear lumps.
- Reference hands are a mitten palm with shallow creases and the thumb in front; legs are 0.6 to 0.7 of head width.
- Hair and skin must differ strongly in value or the head is one blob at town size.
- Auditor's ceiling for a script-built character: 70 to 75%.

## From person round 3 build
- After any pose change check foot separation from the camera; turn the FIGURE (never the lights) so both legs read.
- Shirt base must be far more saturated than the target under this light: base (94,72,216) renders lit (159,145,224).
- Doing the head first on cheap head-only renders fixed the face in one round: use that order for every character.

## From person audit 3 (61%)
- After any fix, re-measure against the reference RANGE: legs overshot from 0.92 to 0.45 of head width (range 0.6 to 0.7).
- Hair needs lit clump breaks (reference hair p90/mean 1.46 to 1.74; ours 1.16): 5 to 7 clumps with 3% valleys, roughness 0.55, quiff 10% above the skull. Beard hugs the jaw, tapers at the sideburn.
- Reference shirts are low-saturation (18 to 33); brand purple is hue 254 sat 30. Shadow side must not go ink-blue.
- Denim weave contrast must stay below the shirt's (loud twill reads as corduroy).
- Town copy of a person: head x1.15, beard trimmed to jaw, dark soles, prop x1.2; shoes never the ground colour.

## From person round 4 build
- A limb whose visible flank faces away from the sun cannot be lifted by small rotations: check normal dot sun before promising a value; change the pose or which arm holds the prop.
- Bigger white eye discs with frowning brows read as startled: when eyes grow, brows must relax (arch up at the outer end) and the pupil grow with them.
- A mouth inside a beard reads as an open grin whatever its width: on bearded faces use a moustache-only gap or a short line ABOVE the beard mass.
- Builder and auditor must share ONE measuring script per element (scales differed by 1.2x this round).

## From person audit 4 (65%)
- One facial feature per round, re-measured: brows swung from 1.4 to 0.2 discs above the eye in one go and broke the face.
- Reference bearded men: beard + moustache ONE matte mass in hair colour (roughness 0.85); mouth a small open smile 0.2 head wide inside it, or none; thin arched brows high (0.7 disc above the eye), inner ends up; small centred pupils, equal unshadowed discs.
- Reference jeans are low saturation (about 24); ours went cobalt in shadow: denim sat x0.6.
- Hands of a walking figure end at mid-thigh, not the knee.
- Ready to reuse for town people: body method, shirt, jeans, shoes, cup, tote. Not yet: face, hair, arm length, shoulder.

## From person round 5 build (final)
- Compute a limb's normal dot sun over its whole reachable swivel BEFORE briefing a value; if every angle is negative, cover the limb (sleeve down) or put the prop in the sun-side hand.
- One facial feature per close-up worked: brows, eyes, beard/mouth, hair, each checked. Keep this order for every character.

## From person audit 5, final (69%, parked: town-ready with fixes, not a hero)
- After a saturation fix, re-measure lit and shadow separately; one multiplier overshoots one end (denim went grey in light, still saturated in shadow).
- Script-built figures stop near 75%. A close-up hero needs a sculpted head (Blender Multires from the client's photos) on this body, Rigify pose, cloth simulation.
- Town people: shoes 15% darker than the ground; denim base sat x1.4 from the r5 value; free arm 8% shorter with the hand clear of any bag; both sleeves the same roll.
- Reuse: body method, face, hair, beard, props = yes; shirt, jeans, shoes, hands (smaller), pose (arm) = with the fixes above.

## From town people set, round 1 build
- people.py: make_person(spec 'A'..'F' or dict, location, heading, scale); TOWN_SCALE 0.37; under 1.2 s per figure. Untested: import from a building script, seat_h, balloon off: test these before a building relies on them.
- Lay rows across the sun direction so nobody stands in a neighbour's shadow.
- Pale clothes need base saturation above 35 to survive pale paving at town size.

## From town people set audit 1 (55%)
- Choose people colours AGAINST THE PAVING (234,220,207): every colour block (top, legs, shoes, hair) at least 40 value away from the ground; cream/pale clothes and bare pale legs vanish.
- At town size only stripes, belts and big prints survive as detail: give each figure one of those, not collars and buttons.
- Women are not men's tubes with wigs: waist x0.78, hips x1.05, shoulders x0.88; dresses need a belt and a flared hem.
- Children: head/height about 0.31, thicker limbs; never a scaled-down adult.
- A seated figure needs something to do with its hands (book, cup, table).
- Auditors disagreed on eyes (white discs with pupils vs plain dark dots): rule until settled = small discs (0.08 head) with LARGE pupils (0.65) and always brows; ask the next auditor to count both kinds on the reference.

## From town people set, round 2 build
- Working import for buildings: sys.path.insert(0, elements_dir); from people import make_person, TOWN_SCALE; make_person('F', (x,y,0), heading_deg, TOWN_SCALE, seat_h=0.45*TOWN_SCALE); balloon=False works. High seats leave feet dangling: match seat_h to the chair.
- Small bright accents (mouth, cap) render about 60 brighter in sun: pick the base 40% darker than the target.

## From town people set audit 2 (66%)
- EYES SETTLED by count on the reference (34 faces): white disc + pupil 22, plain dots 0, closed arcs 6. Rule: white disc 0.09 head, pupil half, brows; about one figure in six has closed-arc eyes. Count a feature on the reference before banning it; fix its size, not its type.
- Clothing saturation cap 60 applies to the RENDERED colour (B mustard hit 99, E 100, D 83): measure after render.
- Value-vs-ground check: use max channel AND luminance; orange near pale paving fails on max channel.
- Collars: lobe depth about 0.12 head; bigger reads as a bib or cape.
- At town size lost: thin stripes, belts, small prints, thin strings. Use 2 broad stripes (0.10 m), strings 0.012 m and dark.
- Every head needs ears (0.14 head).

## From town people set, round 3 build
- A chest print or face only survives at town size if the figure's heading faces the town camera: set headings from the small render first.
- A torso cannot hold two 0.10 m stripes; two at about 0.08 m is the limit.

## From town people set audit 3 (71%)
- Check each garment against the ground AND the wearer's skin: lit side at least 30 darker than the ground (max channel), and clearly off the skin colour (D's rust jumper matched his skin; E's pale tee melted into paving).
- Reference dress: fitted bodice, skirt 1.15x hips, knee hem, soft pleats, sleeves hugging the arm. Closed-arc eyes do not suit someone looking at a phone.
- Open garments (cardigan/overshirt) must follow the body: shrinkwrap with 0.012 m offset and a front gap, plus 2 folds; otherwise a slab.
- Cloth shader for people: sheen 0.4, roughness 0.85, bump 0.08; skin subsurface 0.12; shoes roughness 0.45.
- Men's shoulders front-on 1.9 to 2.4 head widths; women 1.4 to 1.9.

## From McDonald's round 5 build (people from people.py)
- people.py skins are already darker than the old pegs: do NOT apply the interior x0.8 again; set interior skin from a light base and measure face centres at 1200 px (target L170 to 185).
- Adults in a building: door = 1.15x adult height; here adults came out 0.363 (door/adult 1.27): size people from the door, not from the old pegs.
- Never seat someone behind a parasol from the town camera; never show a main figure as a dark back view; briefs give distances in scene units AND metres.
- A lamp that clips needs its BODY material dimmed, not only its light.

## From McDonald's audit 5, final (84.5%, parked)
- CORRECTION to my own rule: in the client's reference a door is about 1.6x its people, so adults at door/1.27 are right. Do not enlarge people; the "door = 1.15x adult" rule is withdrawn. (I called them too small by eye; the reference says otherwise.)
- Dark skin or dark tops in shade vanish at 100 px: place figures in sun, or dress them at value 0.6+ (cream, sky blue) when they must stand in shade.
- Roof/planter leaves: mean about (68,92,44); (57,76,37) is too dark, (72,102,48) slightly lime.
- References show several people mid-stride: each building needs 2 to 4 walkers, not only standers and sitters.
- Ready to reuse from McDonald's: glass and glow recipe, canopy, lettering, slats, paving, plinth, planters, lantern, bench, bin, bollards, table sets, menu boards, sunlit people.

## From town people set, round 4 build
- Sheen 0.4 adds about +30 grey: darken and saturate garment bases after adding it (base max about 115 renders lit about 200).
- people.py tops now desaturate on the side away from the shared sun (shader trick): valid only while the sun direction is unchanged.
- A child's chest is about 0.15 m wide: a print over 0.10 m does not fit.

## From town people set audit 4 (74%)
- Measure shadow-side saturation every round; it must not fall below the lit side. No shadow-desaturation shader tricks; cloth sheen at most 0.15 with the tint = the garment's base colour (0.4 white sheen = grey film). Skin sheen is fine.
- Reference garments: lit value 86 to 99, shadow saturation 50 to 70. Lit targets for the set: A 150,105,200; A tee 200,195,185; B 198,95,125; C 100,180,95; D 105,140,200; E 203,168,85; F 95,195,170.
- Inner tees are white or dark in the reference, never tan (tan reads as a bare chest).
- Auditor again asked for more fill light: overruled (lights are shared by the town); fix through materials only.

## From town people set, round 5 build (final)
- Under AgX a base colour with a near-zero channel gives 90 to 100 shadow saturation: keep the lowest base channel at 15% or more of the highest.
- Measure garments at ray-cast points on the garment (people5/jm.py), never hand patch boxes (skin contaminated them).
- Pleats need about 0.020 m depth and 10 of them to show at line-up size; 0.012 m is invisible.

## From town people set audit 5, final (77%, parked: town standard with 2 fixes)
- Never lift shadow sides with saturation; cap shadow saturation at lit +15 and keep every shadow channel above 20.
- Three people audits in a row asked for more fill (figure shadow value 0.45x lit vs reference about 0.8x), while building audits asked for DEEPER ground shadows. Both go into the one town-wide light test at assembly (world/sun/fill tried on all parked elements together); until then, materials only.
- Garment base value x1.12 next time people.py is touched (lit value 71 to 79 vs reference 86 to 99); E tee (235,205,95); vary shoes (white trainers, dark red, tan), not five identical brown pairs.
- Variants the town needs next: elderly woman, wheelchair user, dog with owner, hi-vis worker, cyclist.

## From Nike round 1 build
- Something a distance d behind glass appears shifted d along the wall and d up in the iso view: offset interior figures and displays first.
- Signs must not collide with awnings: place lettering on clear fascia above them.
- Curved logo outlines need 64+ segments (the swoosh edge showed facets).

## From Nike audit 1 (68%)
- Match a logo's proportions to the client's reference (hook rise, tail thickness measured there), and bevel it: a hard-edged extrusion with a pale side face reads as a slab.
- Measure the building's face ratio and wall-height ratio in the reference before massing (ours was squat: wall height / left width 0.63 vs 0.88).
- A reference's shade wall can be cool (hue 213) where ours was warm: tint the building-local shade fill, never the shared lights.
- Auditor asked for a charcoal two-tier plinth and smaller paving: overruled (plate, plinth and paving are shared by the town); steps at the door are building-local and allowed.
- First-round scores: Tree 25, House 48, Starbucks 70, McDonald's 71.5, Nike 68 (new facade type costs a few points; reuse still holds).

## From Nike round 2 build
- Measure a logo's SIDE face in the reference before briefing its colour (the reference swoosh has dark sides; pale sides inflate the shape).
- A cool shade wall needed its own tinted plaster material; shade fill x0.84 + tint alone was not enough.
- Glazing briefs: give a range and the reference value together; the right face went to 0.14 (reference 0.16) against a brief of 0.20 to 0.25.

## From Nike audit 2 (74%)
- After rescaling a body, re-measure everything hung on it (wordmark, awnings, window heads, fascia) against the reference; include the skirting when measuring wall height.
- Classic shopfronts need a thin fascia (0.065 of wall height here), mitred corners and a white stepped cornice under it; a heavy plain band reads as a lid.
- Awnings: rounded ribs (8), not flat seams; the shaded awning is cool-tinted.
- Shoes behind glass must be shoe-sized light shapes on stands close to the glass; coloured blocks read as boxes.
- Auditor asked for a warm backdrop and lighter cast shadow: overruled (shared rig); goes to the town-wide light test with the other shadow requests.

## From Nike round 3 build
- 600 px tests read glass near-clip at about half the 1200 px value: calibrate lamps on a 1200 px crop.
- Trees at saturation 18 read as grey stone: a reference's dull green still needs hue; floor for foliage is saturation 28 with a clear green hue.
- When a briefed move collides with a prop (door man 1.2 m hit the box stack), move the smaller prop or pick the free side; report it.

## From Nike audit 3 (78%)
- State fixes as the reference's measured RGB and texture number, never a multiplier or an adjective ("smooth, saturation x0.65" produced grey pawns).
- Reference cone trees (user_05): ONE cone each, rounded tip, height/base 2.4 (rear) and 1.4 (front), lit (117,105,85), shade (84,79,65), flocked texture (patch std 18 to 20).
- A cornice must show as light/dark lines in the render (two steps); check the lit-face profile, not the model.
- Shoes in a window: 2 per pane, side-on, about 0.55 m long (shoe/pane width 0.7), 0.15 m behind the glass.
- About half of a score gain can come from no longer penalising overruled items: read the auditor's note on real gain.

## From Nike round 4 build
- Check a briefed multiplier against the reference in pixels before applying: the swoosh side was already right (0.057 of width vs reference 0.056); the audit's "a quarter of the reference" was a wrong measure. Builder was right to refuse x2.5.
- Flocked model trees: about 4000 small mesh spikes per cone + a dark base (#3F4443) gave lit (109 to 121, 101 to 112, 81 to 92), std 18 to 21: reusable recipe for model-style trees.
- Removing interior furniture changes glass brightness a lot (right bay clipped 50% after the racks went): re-calibrate lamps at 1200 px after any interior change.

## From Nike audit 4 (83%)
- Sample the reference surface itself before prescribing its colour; never infer it from a whole-image percentile (darkening the roof to chase p5 made it half the reference's brightness: roof target (112,107,99)).
- Roof deck, rim and fascia are ONE neutral warm grey material in the reference; a separate blue-grey fascia reads navy.
- A correct colour can look wrong because its neighbours are wrong (the blue shade awning matched within 2; the wall and fascia beside it were off). Check neighbours before changing it.
- Area ratios that include soft shadow are not thickness: measure a profile in pixels.
- Use p1 (not p5) for blacks once plinth and shadow are out of scope.

## From Nike round 5 build and audit 5 (final, 85%)
- A colour sampled in a reference SHADOW is light, not paint: prescribe the material (neutral), then check the surface where it is lit and against the scene's other shadows (the swoosh side painted teal read as green paint).
- A bevel modifier on a shape with thin tips clamps to about 1 px: build the edge roll by hand and check the edge column.
- Trainers behind glass: toe height under 0.35 of heel, rounded toe, oval collar, sole band 25 L darker, one dark shoe among white; keep them below the awning line.
- When the spacing rule pins a figure against a prop, move the figure to another free zone (done: walker to front right).
- Nike trend: 68, 74, 78, 83, 85. Building trend: House 77, Starbucks 82.5, McDonald's 84.5, Nike 85.

## Animals round 1 build
- One bmesh op per sphere is quadratic (30 s per animal): collect ellipsoids as matrices and build the mesh with numpy (0.6 s).
- Reference animals (user_12): cat skull/height 0.23 (0.29 with ears), column legs about 0.40 of height, closed-arc eyes, pink nose, thick tail; dog head/height 0.16, front legs 0.45, leg thickness 0.10 of height, disc eyes, dark blocky muzzle, drooping round ears.
- A real-dog skeleton (long thin legs, tucked waist) reads as a cartoon hound, not a vinyl toy: chunky = thick column legs, barrel body, few masses.

## From animals audit 1 (53%)
- Toy animals: small lidded eyes (dog whites 0.10 of head, lid over the top third, brow ridge) or closed happy arcs (cat, 0.13 head wide); big disc eyes look startled.
- Neck and chest are ONE cone; no tucked waist (waist/chest 0.85+); cat is a pear: neck 0.95 head width, ears 0.22 of head with round tips.
- One solid saturated coat (rendered S 70+); pale only on bib, muzzle, tail tip; socks and patches read as stickers.
- The reference enlarges animals beside people (dog sit 0.69 of adult, cat sit 0.47): real-life scale turns cats into 25 px blobs at town size.
- My eye was half wrong again: the dog's legs and neck were already thicker than the reference's; the fault was the waist and stilt forelegs. Ask for ratios before prescribing.
- Own-design rule: do not converge on the sheet's exact brown dog and white cat; keep our colouring distinct (tan-orange dog with bandana, ginger cat).

## Animals round 2 build
- A coat-colour lid over a small eye scowls in shadow: check lids on a head close-up under the line-up sun first; friendly = lid line arched UP, brows raised and apart.
- Two animals briefed with near-equal coat targets (200,120,60 and 215,140,70) come out the same orange: my brief's fault. Species in one set need coats at least 40 apart in hue or 50 in value.
- Orange coats in AgX shade lose blue to under 15 (S 92): raise the base's lowest channel (people rule: lowest channel 15% of highest or more).

## From animals audit 2 (59%)
- Friendliness = open round eyes close together (centres about 1.2 diameters apart), pupils half the white and looking up, short brows floating above with outer ends down, head raised; never lids slanting toward the nose, never forehead creases.
- Standing dog: torso 0.55 of height long, chest depth 0.42, hips 0.36, back dipping 5% behind the withers, rounded rump; length/depth 1.5 (2.1 reads as a sausage).
- Fox tells on a cat: pale projecting snout, pointed ears, pale tail tip, small head. Cat head 0.36 of height, flat coat-coloured muzzle.
- Coat decision (mine): dog stays tan-orange (about 194,120,66); cat becomes slate blue-grey (104,124,160) with a pale bib: distinct from each other and from the sheet's brown dog and white cat.
- After a rescale or rebuild re-measure the ratios that were already right (cat heads shrank, dog ears grew, torso lengthened unasked).

## Animals round 3 build
- Flank rows are the blob spheres' latitude rings: use finer spheres; smoothing does nothing.
- Slate (104,124,160) renders as plain blue on a whole animal: a grey coat needs saturation under 25 with only a hint of blue.
- Shortening a standing torso without re-posing the legs gives a hunched, lumpy back: re-seat shoulder and hip blobs after any torso change.

## From animals audit 3 (62%)
- A standing animal needs paw PAIRS under shoulder and hip with a clear belly gap (0.25 of body length wide, 0.2 of height tall); straight back, hip 0.02 below withers, croup rounding only in the last 0.08.
- Toy grey is saturation 20 or less (mid about 122,130,146); more reads blue.
- Dog eyes sit 0.35 of head height below the crown, 0.13 of head wide; an open mouth under a raised muzzle howls: closed mouth, corners up.
- Bear tell on a cat: semicircle ears. Cat ears are small triangles (0.22) with rounded tips.
- Auditor asked for emission on coats to lift shade: overruled as for people (no emission; shade goes to the town light test). Allowed: subsurface 0.2, base lowest channel 0.30 of highest or more, sheen halved.

## Animals round 4 build
- Thinning a seated neck without shortening it gives a meerkat: re-check the neck in the render.
- Hitting every briefed ratio (leg 0.38, straight back, belly gap) still gave a slab on four posts: ratios from a SEATED reference dog do not define a standing one. A toy animal's standing pose needs tapered legs with a bend (elbow/hock), a chest deeper than the loin, and a neck that rises from the chest; look at the silhouette before trusting the numbers.
- With no standing dog in the reference, the sitting dog is the safer town default.

## From animals audit 4 (64%)
- Seated-reference ratios do not transfer to a standing pose. Standing toy dog: belly gap 0.22 of height or less, chest depth 0.40, loin 0.30, body length 0.65, head 0.26, neck rising 45 degrees, legs 0.13 tapering to 0.09 with a 25 degree hock bend and a thigh bulge, legs staggered so all four read, tail curved.
- A stare is small pupils, not small eyes: pupils 0.7 of the white.
- Seated dog neck: 0.22 under the jaw flaring to 0.32 at the chest, collar touching the jaw.
- A blue-ish grey on a warm ground reads blue even at saturation 16: toy grey for this town is near-neutral (mid 130,132,138, S 6 or less).
- A bib is a flush patch from collar to forelegs, never a hanging oval.
- Auditors contradict themselves across rounds on small features (cat ears: rounded, then pointed): keep the earlier measured rule (small upright triangles, softly rounded tips) unless a count on the reference says otherwise.

## Animals round 5 build
- A chest-front bandana on a standing dog is always shaded: put the point over the shoulder (and check other headings).
- Check that briefed ratios add up before building (withers 0.28 + chest 0.40 + gap 0.22 = 0.90, not 1): my brief's fault.
- Animals API: sys.path.insert(0, elements_dir); from animals import make_animal, TOWN_SCALE; make_animal('dog'|'cat', (x,y,0), heading_deg, TOWN_SCALE, pose='stand'|'sit'|'walk'); import test passes.

## From animals audit 5 (final, 71%)
- Standing quadrupeds: belly gap 0.22 or less and four readable legs first; check the MID tone of each figure sits in key light (turn seated animals about 35 degrees to the sun).
- Animals trend 53, 59, 62, 64, 71. Script-built animals cap near 75; past 80 needs sculpted heads with eyelids, a rig for bent hocks, a flocked fur shader.

## Street lamp round 1 build and audit 1 (52%)
- A lamp reads lit only when its head is the brightest thing nearby: check head L against the ground first (ours 187 vs paving 197), then clip and pool. Target head body (248,232,200), core (255,250,228), one-channel clip 25 to 40%, 55 L above paving, dark cap; paving pool +15 to +25 L, radius 1.5 head widths (a lamp-local light is allowed, like interior spill).
- Navy is absent from the references: metal is warm charcoal, lit (98,96,94), shade (42,42,44), saturation under 8. Dark poles go brown from warm specular: cut specular to 0.25 first.
- My eye was wrong again: the pole was not too thin (4.7% of height vs the reference posts' 2.5%); it read thin because the head was small and dull. Head 0.20 of height.
- References: user_01 has no decorative lamp (one grey cobra-head, thin posts); user_10 has ground box lanterns, panels (246,231,200), frame brown (115,84,56): the lantern style fits best.

## Street lamp round 2 build
- AgX whitens glow: use orange emission (core about 5 x (1,0.6,0.2)) and calibrate clip on a 1200 px crop.
- Check that briefed targets agree with each other (head body 248,232,200 is only +35 L over paving, so "+50" was impossible): my brief's fault, second time; add up targets before sending.
- Lamp light pool: a shadowless spot parented to the lamp with light linking that skips the lamps; off when lit=False.

## From street lamp audit 2 (74%)
- Judge a light pool by delta RGB against far paving (R gain at least G, B least; target ratio 1 : 0.8 : 0.3), not by its hue. Pool: ellipse about 2.4 m by 1.2 m under the head, peak +18 L, soft edge.
- Every metal part of one object shares ONE material (pole was neutral, roof/cap/arm stayed blue).
- A lit head sits +30 to +35 L over lit ground (user_10's lanterns +12); "+55" was the auditor's error.
- Pole-top lantern: roof 0.4 of glass height, glass 1.1 tall per wide. Keep scale props (dog, person) out of the thing being judged (the dog's shadow erased the pool).

## Street lamp round 3 build
- AgX lifts blue with any added light, so a warm pool needs negative blue, and that turns filled shadows orange: a daylight light pool is a fake that shows. Prefer no pool by day (or a very weak one) and let the head carry "lit".
- Builder hardcoded SUN_DIR into the metal shader (colour blended by face angle to the sun): breaks when a lamp is rotated or the town light test moves the sun. Materials must not know where the sun is.

## From street lamp audit 3 (80%)
- Light only adds: never use negative-colour lights. Never bake the sun into a material. By day a tall lamp gets a lit head and NO ground pool (user_10 is a bright day; its knee-high lanterns add +0 L on sunlit gravel).
- The first pool brief was the auditor's and mine: three rounds went into a pool the reference does not support. Check that an effect exists in the reference's lighting condition before briefing it.

## From street lamp audit 4 (final, 86%)
- Check a lit head against the surface behind it at town size, not against the backdrop (lantern only +14 over paving at 300 px: frame bars dilute it; panels brighter, bars thinner).
- Lamp trend 52, 74, 80, 86 in four rounds: small props finish fast when the brief is mostly measured RGB. Reuse: lantern default on streets and squares, globe at corners and parks; heads lit by day, no pool.
- Lamp API: sys.path.insert(0, elements_dir); from lamp import make_lamp, TOWN_SCALE; make_lamp((x,y,z), heading_deg, TOWN_SCALE, style='lantern'|'globe', lit=True).

## Ground kit round 1 build
- Reference ground (user_01): road (105,108,110) nearly smooth (std 1 to 2.7); markings L 223 to 226, 0.05 of road width; pavement (207,191,170) with no readable tile; kerb L 218 to 231; grass (102,110,65) tufted (std 28 to 35); slab edge (245,229,200), about 0.58 of a road width thick.
- Dense blade grass renders near black with blue 5: use sparse tufts over a mid-green carpet with a desaturated base (#7C9680).
- Ground API: from ground import make_road, make_lane_line, make_crossing, make_pavement, make_kerb, make_grass, make_block_demo, TOWN_SCALE.

## From ground kit audit 1 (57%)
- Judge ground texture downscaled to the reference's px/m (user_01 is about 14 px/m): detail at 72 px/m is speckle at 14.
- user_01 ground: smooth flocked grass carpet with soft mottling (std 7 to 10 at 14 px/m, blades under 0.09 m, no mat showing); near-plain warm pavement (200,192,176), joints only 6 L darker, 2.5 m wide (0.45 of road); road 5.5 to 6 m; kerb 0.25 x 0.13 m with joints 8 L under the top; clean paint; NO centre dashes or zebra (pale edge bands, a roundabout island, planted verges, forecourt aprons).
- Decision (mine): keep thin dashes and the zebra as optional pieces (town life, wayfinding to landmarks), default roads follow the reference: edge bands, no centre dashes.
- Herringbone only for squares, desaturated (212,198,182).

## Ground kit round 2 build
- A 10.4 m plate cannot hold a 5.5 m road plus 2.5 m pavements on both sides: proportion demos need one road with one full side, or a bigger plate.
- Dense flocked grass that works: cover 98%, fibres 0.05 to 0.08 m, lit (100,107,65), std 9.1 at 14 px/m.
- A measured pavement target (200,192,176) rendered right by numbers yet reads grey-green beside the warm slab edge (245,229,200) and the people/building paving (233,220,207): check a new surface next to its neighbours, not only against its own target.

## From ground kit audit 2 (71%)
- Sample a reference colour in 4+ lit spots and state it as a ratio to the reference's own rim/wall, so it sits right beside our other elements. (Auditor's round 1 pavement target was wrong: user_01 lit pavement is warm, hue 27 to 33, 0.70 to 0.88 of its rim. Our target: (203,186,167).)
- A teal/cool base colour can hit a warm number in sun and turn green in shade: check the shade hue too (pavement shade hue under 40).
- user_01 kerb = ONE pale band 0.25 to 0.4 m with a dark line at the road; no painted edge band on top of a kerb.
- Paint is never brighter than the kerb top (8 L under). Zebra bar/gap 0.35 m, 1.6 m long. Grass lit (90,107,76), sat under 32 (plus/minus 8).

## Ground kit round 3 build
- A raised block's shaded side wall is the "dark step": face it in plate stone; flush alone does nothing.
- Warm slab that works: lit (203,185,165) hue 31, shade hue 36, 0.84/0.81/0.76 of the plinth. Grass (89,106,76) sat 30.
- Do not put a dash on a bend in a demo: a single curved dash reads as a mistake.

## From ground kit audit 3 (80%)
- Replace a removed detail with the reference's low-frequency variation; blank is also wrong. user_01 pavement: soft tone drift over 2 to 4 m (plus/minus 6 L), about 8 L darker within 0.3 m of kerbs, patch std 2 to 3, no tiles.
- No dashes on bends. Straight dash 0.22 x 2.2 m, paint (216,208,198). Zebra 0.35/0.35/1.6 m, 7 bars is right.
- Brick/herringbone must be darker than the slab (0.94 of slab L), not paler. Grass (90,100,74) sat 26.

## From ground kit audit 4 (final, 86%)
- A tone step under 15 L vanishes at 14 px/m: town-size features need 20 L or a hue shift plus a 0.3 m border. (Brick square at 0.93 of slab disappeared; use (182,160,137) = 0.87 with a 0.30 m pale border (215,202,186).)
- Town defaults: road 5.2 m kerb to kerb; pavement 2.0 to 2.2 m; kerb 0.09 m high (never lower), pale top 0.22 m; zebra 7 bars 0.35 m; dashes in runs of 3+, 2.2 m dash, 3.3 m gap, none on bends or arms under 8 m; brick for plazas and forecourts; grass as edged verges and lawns.
- Ground trend 57, 71, 80, 86: two of the four rounds chased the auditor's own wrong specs (pavement colour, brick ratio). Ask for 4+ samples and a ratio BEFORE the first build.

## Sign pill round 1 build
- References: user_04/05 fascia letters are raised, pale (223,216,208) on a dark band, cap about 0.4 m, no glow; user_01 has only small dark boards. There is no pill sign in the references: this element is our own design, judged for fit.
- Segoe UI Bold runs about 0.78 cap-heights per character: size the cap from the sign width you can afford. Cap 0.45 m = 6.7 px at 300 px (legible).
- Sign API: from signpill import make_sign, TOWN_SCALE; make_sign(text, (x,y,z), heading_deg, TOWN_SCALE, mount='post'|'roof', theme='cream'|'coral'|'teal'|'plum', badge=False).

## From sign pill audit 1 (53%)
- Legible town text needs a cap of at least 0.36 m (5 px at 14.8 px/m), so name signs are building signage (fascia above the door), never street furniture. No building: a low two-leg sign, top 1.5 m, two lines.
- Pastel = saturation under 30 and value over 85. Loudness comes from darkness and foreign hue as much as saturation (plum/teal hues are nearly absent from the references).
- One sign face for all landmarks: (246,240,232) with letters (70,68,72); landmark colour only in the dot and pill sides.
- A material set to neutral that renders brown is picking up bounce from warm paving at low value: check rendered saturation of dark metals beside the lamp's.

## Sign pill round 2 build
- Segoe Semibold at cap 0.38 m fits about 7 characters per line in 2.6 m with a dot: add up name length before briefing widths. (My brief error again: cap 0.38 + max 0.55 of a 4 m facade forces even "My Studio" onto two lines.)
- Two-line pills read as boards, not pills: landmark names should be short (one or two words, about 9 characters) or the facade wide enough for one line.
- Keep scale props clear of the element being judged (lamp overlapped a sign).

## From sign pill audit 2 (71%)
- A pill is one line; a name that wraps gets shortened, never a taller sign. Rule: cap 0.38 m, pill 0.66 m high, at most 3.4 m wide and 0.57 of the facade (facades 6 m+ where a sign goes). Landmark names: max 9 characters with a dot, 11 without.
- Fascia placement: centred over the door, underside 0.30 m above the door head, 0.30 m+ clear to the roof. Low sign: one line, top 1.25 m, max 2.8 m, no dot; longer names need a building.
- A cream sign on a cream wall (+7 L) needs a theme-coloured edge 0.03 m wide and a 0.08 m stand-off shadow to separate. Dot 0.70 of cap, gap 0.40.
- Font: do NOT use SF Pro in renders (Apple's licence limits it to Apple-platform mock-ups); use Inter SemiBold if installed, else Segoe UI Semibold.

## Sign pill round 3 build
- Character counts are a guide; Segoe widths decide: check make_sign's fits flag for every landmark name ("Mimi's Poha" needs 3.42 m vs the 3.40 limit; "My Studio" and "About Me" do not fit a 2.8 m low sign).
- One-line pill centred over the door, 0.30 m above the door head, 0.08 m stand-off, 0.03 m pastel edge band: the version that reads as part of the town.

## From sign pill audit 3 (79%)
- Check descender depth against the room under the baseline ("y" crossed the pill border: descender 0.128 m, room 0.078).
- A 1 px colour edge does nothing at town size: colour the whole 0.055 m border. A theme band must differ from what is behind it (cream band = paving colour).
- Town-size strokes need about 1 px+ stems: Figtree 700 (OFL, installed at %LOCALAPPDATA%/Microsoft/Windows/Fonts/Figtree[wght].ttf, variable: may need a static weight) over Segoe Semibold; letters 0.04 m proud with sides 25 L darker.
- Limits: fascia max 3.45 m, low sign max 3.0 m. Legs 0.07 m. Test a sign on a shaded wall before calling it done.

## From sign pill audit 4 (82%)
- Dark extruded letter sides add to stroke weight in the iso view: judge front + side together at 300 px (stroke at most 0.22 of cap; sides only lightly darker, about (104,104,120)).
- Judge theme colours in shade too: a pastel base goes dark and saturated on a shaded wall (teal S 54). Give rings a lighter, greyer value there or avoid strong hues on shaded walls.
- Never thicken a Light font with Offset (counters close, corners round). Make a static weight from the variable file: fonttools varLib.instancer "Figtree[wght].ttf" wght=600.

## From sign pill audit 5 (final, 86%)
- One base colour cannot hit both lit and shade targets: choose a theme by the wall's light and test each ring lit and shaded at 300 px (delta E from the face at least 15, saturation at most 40). Town rule: sunlit walls coral, cream, lilac; shaded walls teal, lilac.
- Sign trend 53, 71, 79, 82, 86: the first design (pill on a tall post) was wrong for the world; asking "is this the right object at all" in audit 1 saved the element.
- Sign reuse: fascia over the door, one line, about 9 characters, max 3.45 m; low sign max 3.0 m; font elements/fonts/Figtree-SemiBold.ttf.

## Map pin round 1 build
- Reference pins (user_13): head/total 0.63, dot/head 0.57, flat white (231,232,228), dark dot, +75 to 90 L over terrain, about 0.9 of the building under them, tips touch the ground, no shadow.
- A face square to the town camera is edge-on to the sun: turn markers about 35 degrees sunward (camera-square gave disc saturation 78 to 100).
- Pin API: from pin import make_pin, TOWN_SCALE; make_pin((x,y,roof_z), 'coral'|'teal'|'lilac'|'butter'|'charcoal', TOWN_SCALE, hover=0.75). Sprites: elements/pin_sprite_<theme>.png (transparent, for the page's bob).

## From map pin audit 1 (62%)
- Markers are UI: face the camera squarely, light them apart from the sun (own soft light via light linking, positive only), separate from pale walls by a cool white (247,248,251) and a soft contact blob below, never a dark rim or a sun-cast shadow.
- Pin: flat-ish (thickness 0.28 of head), height 2.4 m (36 px at 300; clamp 36 to 64 px on the page), discs S about 50: coral (216,146,130), teal (112,172,170), lilac (160,142,198), butter (214,178,128); hover at most 0.5 of pin height; contact blob 0.6 x 0.3 m, minus 20 L, shrinking 15% as the pin rises.

## From map pin audit 2 (77%)
- Even lighting must not mean flat: bake a highlight, a rim falloff and an inner shadow into self-lit markers (highlight oval 0.22 x 0.10 of head width at upper left, peak 255; outer 8% rim falling to (226,229,238) lower right; disc well: upper inner crescent 0.06 of the disc, disc x 0.91).
- Hover low: 0.5 m (bob to 0.7 m); a gap of 0.37 of the pin height reads detached. Blob 0.7 x 0.35 m, minus 18 L on every surface, tint (70,58,66); a black blob sprite at alpha 102 would be 5x too dark in the page: bake it at the right opacity.
- Page bob spec: 2.4 s ease-in-out, 0.5 to 0.7 m, blob scale 0.85 and alpha x 0.7 at the top, phases offset per pin.

## Map pin round 3 build
- Under AgX, alpha tints darken dark surfaces more: lift the tint, and bake page sprites in display space (blob sprite peak alpha 0.118 gives minus 16 to 20 L).
- Pin is now emission-only with painted form (highlight, rim, disc crescent); sprites 398x564, tip pivot (0.5, 0.931); bob spec in elements/pin_sprites.json.

## From map pin audit 3 (85%, parked)
- Judge page sprites composited as the browser does (plain alpha over), not as the scene render shows them: the baked halo (60,50,70) at 0.118 goes grey and dirty in a browser; re-bake warm (120,84,60) at peak alpha 0.09.
- Rims and highlights need gradients, never plateaus: rim falloff over 35% of the radius; highlight a gaussian blob centred 0.50 R, peak (252,253,255), no clipping; core gradient (248,249,252) top to (238,240,246) tip.
- Town draw scale for the pin sprite: 0.2945.

## My Studio round 1 build
- Furniture within 1.3 m of the glass, screens facing -Y or +X, read through glass first time.
- A flat roof seen from the iso camera is the largest surface in the picture: it needs designed content (parapet, terrace, planters, roof light with real glass), never a plain plane.

## From My Studio audit 1 (58%)
- When wall, floor, wood and glass share one hue the building reads as one material: split the palette first (white wall (243,237,229) R-B under 15, paving (226,214,200), honey wood hue 30, gold glass hue 34 to 40, plus one accent, green and pink), hues at least 8 degrees apart.
- A landmark needs 3 design moves beyond the box (here: roof terrace with parasol and chairs, blossom tree, accent-colour door). A plain box with good materials scores 7 of 15 on design.
- Cladding slats: pitch 0.2 of a door width, grooves 25 L darker; finer reads as noise.

## My Studio round 2 build
- A groove shows the slat's shaded side, so it renders darker than its colour: measure groove contrast at 1200 px (got 49 L for a 25 L target).
- A canopy can hide the door head: measure door height in metres, not screen px (door 2.10 m = 125 px, adult 1.75 m = 104 px).

## From My Studio audit 2 (70%)
- Size props in door heights off the reference first: a tree crown under 1.5 doors wide reads as a sapling (user_10 cherry about 2.2 doors, flat, in 5 to 7 clusters with gaps; trunk forks, tapers, leans).
- One accent colour on at most 3 objects; two same-colour discs near each other (parasol and pin) compete: make the larger one cream with accent trim.
- A frosted panel must not equal the wall's lightness: tint it warm (236,220,196) with a gradient and a rail.
- Do not scale a name board below cap 0.36 m to make it fit: move the board or the thing it collides with.

## Main character round 1 build
- A likeness at this scale comes from hair silhouette, beard outline and outfit colours; sample the photo's skin-to-shirt ratio, not absolute RGB.
- hero.py: from hero import make_hero; make_hero(origin, heading_deg, scale, pose='stand'|'walk'|'wave'); it swaps two people.py module values during the call and restores them.

## From main character audit 1 (59%, likeness 4 of 10)
- Likeness lives in silhouette ratios: measure hair width and height against the face before detailing (his hair: width 1.10 of head, height above brows 0.87 of brow-to-chin, sides flush below the temples, uneven fringe curls).
- His face cues: flat thick brows low over the eyes (0.08 above eye centres), small dark dot eyes, closed soft smile; beard brown (62,44,34), lighter than a black mask, sharply lined "Italian" style (refs user_16, user_17).
- Olive suit in this rig: lit (86,82,54), shade (58,56,36); darker reads black at town size. Smooth cloth: ribbing reads as knit.

## My Studio round 3 build
- A crown sized in door widths can still read as a sapling: also set tree HEIGHT against the door (a garden tree is 1.3 to 1.6 doors tall, crown bottom above head height).
- A tree at the plate edge casts its crown shadow off the plate onto the backdrop as a stray blob: keep crowns 1 crown-width inside the plate down-sun.

## From My Studio audit 3 (74%)
- Convert door-height targets to metres AND px before building, and compare the px with last round: the tree was "rebuilt" at the same 92 px twice.
- Garden tree presence: total 1.5 doors (3.1 m), crown bottom 1.25 m, crown 2.6 x 1.5 m; user_10's is 2.1 doors tall.
- Garden in layers: tree, bed with grass tufts and boulders, a cloud shrub, a small ground lantern; a path is 5 slabs 0.6 x 0.4 m with 0.15 m gaps, not pebbles.
- A small wall window needs depth to not read as a sticker: 0.08 m reveal, a wood frame, a mullion and a glow gradient.

## Main character round 2 build
- Angle-space cut-outs on the egg head render as boxes: shape the mouth clearing as a rounded oval; check the beard against the hair's darkness by eye, not only RGB (on-target (66,46,39) read ginger next to near-black hair).
- hero.py now builds its own head, face, jacket, arms and hands (people.py no longer patched).

## My Studio round 4 build
- A 3 m tree in the front garden hides whatever stands behind it up to waist height: place people before sizing trees.

## From main character audit 2 (61%, likeness 5 of 10)
- Measure colour on LIT pixels: the median hid a beard 2.3x brighter than the hair. Beard: chin = hair colour (62,43,30), moustache (72,47,36), cheeks at most (85,58,42).
- Brow-to-eye as centre distances makes thick brows touch small eyes (reads angry): specify the SKIN GAP (0.04 of brow-to-chin) as well.
- His beard (W = face width, F = brow-to-chin): cheek line straight from ear-lobe top to 0.05 W outside the mouth corner; sideburn 0.06 W merging into side hair; moustache 0.08 F thick, 0.44 W wide, shallow chevron; bare gap 0.10 W between moustache and cheek beard; thin 0.03 W strand joining moustache tip to chin; soul patch 0.15 W x 0.04 F; chin band 0.16 F darkest; rounded neckline 0.03 F under the jaw; shell at most 0.01 W thick with a feathered edge.
- Curls: 8 to 10 flattened S-lobes, not 25 spheres; fringe = three rounded curls that stop well above the brows.

## From My Studio audit 4 (78%)
- Scaling a prop up exposes its build: recheck silhouette gaps and trunk ratio (trunk 8% of crown width, forked), and what it now hides.
- A planting bed boxed by its own kerb reads as a leftover: merge it into the garden, gravel near the paving colour (226,214,202), and give a lantern a visible warm pool on the ground.
- Lawn must not be the darkest large area: median (146,160,100), shade (112,126,70).


- (Studio r5) Give every colour target as ONE RGB with the hue that RGB actually has; measure hue from the median colour, never as the median of per-pixel hues (wraps at 0, gave 356 vs 11 for the same render).
- (Studio r5) Round puff crowns cap a tree at ~83%: for the user_10 open canopy, build the crown as an open branch structure with irregular clusters, not spheres.

- (Hero r3) "Sharply lined" beard = crisp cheek-line SHAPE, not a hard dark outline: check beard interior colour vs hair (beard was 21,15,11 vs hair 39,28,23) and feather the edge (luminance step <=40).
- (Hero r3) Builders must report measured numbers from the render, not the script parameters (claimed eyes 0.075 W measured 0.056; claimed beard 56,35,23 was not the body colour).

- (Hero r4) A beard can match the hair in shade and still read ginger when lit: compare LIT areas and saturation, and give beard and hair ONE material.

- (Hero r5) "8-10 flattened S-lobes" turned curls into smooth waves: spec curly hair as many small tight curls with dark gaps, and measure hair texture (local contrast) + outline bumps vs the previous round before showing.

- (Travel r1) Before showing, measure every marker clearance in px at 1200: sign >=22 px above any awning, pin tip >=50 px above the ridge, no grey halo on the roof. Each place needs ONE big theme shape that reads at 300 px.

- (Travel r2) The theme shape and the pin never share the roofline (two same-size rounds compete). Name the exact edge in every clearance target (scallop vs awning top). Keep >=80 px top margin, top/bottom within 20 px.

- (Travel r3) A theme shape moved from roof to ground needs a size target at 300 px (>=28 px) and a spot in open paving, never a corner. Auditors measure clearances column by column against the named edge; builder clearance numbers have been off twice.

- (Travel r4) After moving/turning any prop, check its outline against the building corner lines and which side faces the camera. All plots share ONE neutral ground colour (~224,210,197 / studio 226,214,202) so they read as one street. Every audit must name and compare against the user refs (Travel r1-r4 cited none).

- (Travel r5) A prop moved to clear one edge landed on the next (shutter) and drifted from its group: after any move, check it against everything behind it and re-measure distances inside the group.

- (My Work r1) Shading a saturated material makes the shade face MORE saturated (0.45 lit -> 0.63 shade): give the shade face its own RGB target, and give walls and roof different hues or a clear lightness step. Ask builders for glow ratios against the wall the glass sits in.

- (My Work r2) Give every material a BAND (min and max saturation, lightness, texture at 300 px), not only a ceiling: brick over-corrected into pink plaster (texture 5.7 -> 1.1). Check a new colour does not copy a neighbour (zinc came out teal like Travel).

- (My Work r3) Check a target can physically exist before writing it (1.15x of L 225 paving needs L 259). On bright surfaces ask for warmth (hue/saturation), or put the glow on a darker surface.

- (My Work r4) Give prop positions as px offsets from a named edge ("at the corner" lands ON the corner line). After turning a figure, re-check what it now covers. Colour claims must use a mask of that material only (roof "hue 73" did not reproduce: panels measure 208).

- (My Work r5) A prop enlarged to read at 300 px needs a cover limit for every opening behind it (door/window leaf cover <=10%). A figure moved off one shape needs >=8 px clearance from the next; touching outlines read as overlap.

- (Say Hello r1) A stepped roof reads as a lid at 300 px: a tile roof needs one continuous curve with rows as texture. A theme shape needs a size CAP (<=1.3x a person) as well as a minimum. Every plot gets a tree + a lantern so no plot reads bare.

- (Say Hello r2) A ring-tiled dome needs ONE tile tone or it reads as a bullseye. Placement targets need coordinates in open paving; distances need a named pair of edges (trunk base to seat edge). Before ruling a target impossible, try a colour that hits both (e.g. 252,212,138 = sat 0.45 at L 215).

- (Say Hello r3) A light pool needs a PEAK saturation cap and must never be redder than its lamp (median alone passed while the ring burned at sat 0.60). A tree spec needs trunk width at a named height, a leaf fill ratio and zero stray leaves. Reuse the My Work r5 tree (passed at 0.6-0.7 cover) instead of re-inventing trees per building.

- (Say Hello r4) Every fix spec needs a LOWER limit too: a light pool must be brighter than the paving around it by a set amount (r4 pool was 9 L darker). Before keeping a colour target, check at least one pixel in the frame meets it (AgX caps L>=210 + sat>=0.45).

- (Say Hello r5) A bright light pool cannot also be warm under AgX: write pool targets as "+N L over the surround at sat X" with L capped near 234, and grade them on the real shared ground, not the audit plate.

- (City s3) Hue/Sat nodes cannot move a hue far (olive -> green stuck at 92 vs 155): for large hue fixes use a colour override on that material, not a tint.

- (City s4) A layout that passes spacing rules can still read empty: check the overview for share of frame covered by real places + street life vs blank blocks before adding more places.

- (City s5) Block interiors are most of the overview: a flat fill under them reads as "not rendered" (std 1.6). Give every surface in frame real material before judging a layout.

- (City s6) Grain finer than a pixel vanishes at the overview (14 px/m): surface detail must be sized in pixels at the viewing scale (speckle >= 0.1 m, joints as 2-3 cm darker bands, per-flag tone). Measure road/pavement as luma minus gaussian(sigma 3 px) inside geometric masks (street_measure.py), not by eye.

- (City s7) Probe code can cost more than the render: calling evaluated_get() per ray cost ~1 h per place on one CPU core. Evaluate each mesh once, and run Blender with unbuffered stdout so a stall is visible in the log.

- (City web) Never show a placeholder interaction layer (flat SVG character/dog over a still render) as progress: the user judged the whole city by it. Show interaction only once its sprites/models match the render quality, or label it clearly as a wireframe.

- (RT 28 Dec) Voxel remesh of open leaf cards comes out near empty (studio 265k tris -> 48): build canopies as icosphere clumps over binned leaf vertices instead. A per-object tri cap is not enough: McDonald's is 1,700 small people parts (631k tris at a 2.5k cap), so give every exported group a total budget too.
- (RT 28 Dec) fps from a hidden Browser pane reads 1-2 (background throttling): show the pane before measuring (same scene: 1-2 fps hidden, 142 fps shown).

- (City density 28 Dec) Never grid-scan the city with scene.ray_cast: each call walks all ~16k objects, so a 0.5 m scan of the blocks (~160k rays) ran > 40 min and held a shared render. Use object bounding boxes in plan (8 s for the whole city); keep rays for a few hundred prop feet.

- (City density 28 Dec) Shared modules hit every builder: city.py imports city_fill -> density for anyone rendering, so a slow or half-done pass in my file stalls the other builders too. Dry-run new passes with 0 samples (no GPU) before saving them where city.py imports them.

- (Fillers v2) Count render-time costs per pass, not per kit: the city run with the new density.py pass sat >55 min CPU-bound in city_fill while fillers v2 build in 1.2 s for 106 houses and `--no-density` runs finish in 6 min. Time each pass (unbuffered log + timestamps) before blaming the newest kit. Repeated details as linked duplicates kept 106 detailed houses at 37 k unique + 78 k instanced faces.

- (RT 28 Dec r2) Collapse-decimating the paving kit (gk_flag etc.) tilts flag tops into a sawtooth of light/dark triangles at 2-10 cm; flat kit parts need planar dissolve + dropping unseen bottoms/sides, never collapse. A per-vertex AO bake triples Draco colour size unless the values sit on plateaus (1/12 steps, 1.0 above 0.94); per-corner shade on leaf clumps cost ~1 MB for little.
- (RT 28 Dec r2) Compare a real-time view with a render by REGION MEAN colour (road/pavement/lawn/sand/roof/wall/sea, same classifier both sides), not per-pixel: the stills are a few px off and of different dates (overview still has the old warm road, street still the slate road), so per-pixel diff stays ~40 whatever the look. Calibrate region gains in linear space and iterate 2-3 bakes; AO changes the result, so calibrate after AO.
- (RT 28 Dec r2) A hidden Browser pane stops rAF and throttles timers to ~1/min: page scripts that wait on setTimeout take minutes. Start them async, store the result on window, read it later; time frames with forced renders + gl.finish, not fps.

- (City density r4) Smooth icosphere crowns read as clay blobs (crown luma high-pass std 3.1 vs 19-22 on the leaf-card trees): build every tree from the trees.py leaf cards + tree_leaf recipe; tight clumps (0.55 sigma, ~700 cards each) give a full ROUND crown (mask 19k px vs 5.7k) at the same texture (21.2). Measure: std of L - box5(L) inside an eroded green mask per crown box.
- (City density r4) Write the measuring method next to every share you report (script path + thresholds): the 7.5% -> 6.1% "pale-flat" figure could not be reproduced. r4 method: scratchpad pale2.py = land tiles of 14 px at 1200 wide, luma std < 3, mean L > 150, sat < 0.3.
- (City batch) A background shell can die mid-batch with no FAIL line (r4: the 21:33 starbucks step vanished, the trap-less lock was then left to whoever ran next). Start long batches detached (Start-Process) with `trap 'rmdir lock' EXIT`, and watch batch.log for each step, not the shell's exit.

- (RT 28 Dec r3) Match light UNITS before touching colour: checked in Blender 5.3, a sun of strength S lights white diffuse to S/pi exactly as a three DirectionalLight of intensity S; a world of radiance L = three hemisphere irradiance pi*L; three's AgX has no "Very High Contrast" look (fit: +0.36 EV, log contrast 1.6 about 0.7, sat 0.9, 3.6/255 error). Wall gains of 4x were the missing ground bounce: hemisphere ground = ground albedo x ground irradiance. With the rig matched, walls/pavement/lawn needed ~0.9 with no gains.
- (RT 28 Dec r3) A region gain hides an albedo misread and wrecks everything sharing the region: rt_export read a MULTIPLY tint node as the tint itself (road 8x too bright), the 0.13 road gain fixed the mean and turned the white lane paint grey. Check per material, not per region; a tint's operand must be an unlinked colour to multiply (linked texture operands misread the other way).
- (RT 28 Dec r3) rt_export's build() only took real meshes: every collection instance (91 people, 54 lamps, cars, scooters, signals, stalls, round trees, pits) and every geometry-node instance was missing from the page. Read depsgraph.object_instances keyed by inst.parent (the top-level instancer; instance_object is the nested one) and draw them as InstancedMesh.
- (RT 28 Dec r3) Two 4 GB Blender jobs at once nearly ran the PC out of RAM with the user working: run Blender jobs one after another.

- (City r5 square) A pattern sized for close-ups vanishes in the views: the Studio Square herringbone has 8 mm joints (< 1 px at 109 px/m), so the plaza read as a blank beige slab. Paving that must read in a city view needs a large module (1.2 x 0.6 m slabs, 4 cm joints, per-slab tone, border band, medallion, wear) sized in pixels at the viewing scale (elements/r5_fixes.py shader).
- (City r5 street) A dark road blob with nothing in frame is an off-frame caster, not a bug in the asphalt: shadow rays from the shaded road found Centre Avenue round trees at (-4,-12) / (-4,-64) just past the left edge, smeared into shapeless blobs by the 18 deg sun disc. Probe it with one sun ray per road sample (caster name + instance location + in/OFF frame), then frame the view so the caster is in it; do not hide casters.
- (City r5 life) Check every camera for people/vehicles straddling the frame edge by projecting instance bounding boxes (numpy, no rays) and nudge the camera by the smallest shift that clears them (r5_fixes._unclip).
- (City r5 batch) A module hooked into city.py runs in every other builder's renders the moment it is saved: my r5 hook crashed the lead's city_travel / city_say_hello finals (lin() already returns RGBA, I appended a 5th value). Blender exits 0 after a Python Traceback, so a batch must grep the log for Traceback, not trust the exit code. Dry-run a new hook (samples 0) before saving it where city.py imports it.
- (City r6 street) When no small camera nudge can frame an off-frame shadow caster, move the caster (whole tree: trunk, leaves, pit, by matrix_world so ROOT-parented parts move in world metres) along its pavement until a re-run of the shadow rays clears the frame; then drop vehicles the final frame cuts (r5_fixes._move_casters / _drop_cut).
- (City r6 people) Thin a crowd by density, not at random: remove the person with most others within 6 m, never one a close-up camera frames, until the city total hits the target (124 -> 98, r5_fixes._thin_people). A plain area next to a place is found by its top-hit object (blk_base) on a 0.5 m ray grid and paved with an overlay mesh, so the shared ground object stays as it is.
- (City r6 temp) Long Cycles finals can die with "Error opening tile file ...\Temp\blender_*\cycles-tile-buffer-*.exr": something clears %TEMP% mid-render (McDonald's 02:03, street 08:33). Run finals with TEMP/TMP set to a project folder (final/tmp_blender) and count "Error opening tile" as FAIL next to Traceback.

- (Water r1-r4, 29 Dec) The effective sea is street_mats.py `_sea` (applied after the cache load), not city.py M_SEA: grep for every place a material is replaced before editing it. Gate a new shared-module look behind an env flag (CITY_WATER) until it passes, so other builders' renders keep the old look meanwhile.
- (Water) Depth colour from metres offshore (y - SHORE_Y) with a +-8 m noise jitter reads as real shallow-to-deep water; Wave BANDS textures repeat (autocorrelation peak 0.5): use noise stretched 4x along the shore for swell instead.
- (Water) Sparkle needs a share cap: a uniform 0.70-0.76 noise threshold read as snow (5 % of sea pixels). Keep it ~0.5 % and only inside broad patches; crest lightening above ~0.1 reads as whitecaps/clouds.
- (Water) Monkeypatching bpy.ops.render.render from a wrapper does NOT take (the crop test rendered full frame): crop the PNG in PIL instead, or add a real option to the script.
- (Water) A metric must follow the look: a global "brighter than median" glint share reads the shallow-to-deep gradient as 30 % glint; measure sparkle against a local blur (L - gauss8 > 25).

- (Water r2, 29 Dec) AgX Very High Contrast pulls saturated blues toward cyan: input sRGB hue 200 rendered 180. Set a target hue ~15 deg past the goal and measure the render, not the swatch.
- (Water r2) Time an A/B before blaming a shader: at 1080p/256 the whole city build is 12-19 min and varies by 7 min run to run, while the sea shader costs ~1 min more than the old one. A slow 4K final is mostly the build + RAM (6.9 of 24 GB free), not the material; log build time (grep "CITY camera" in the log) and free RAM.
- (Water r2) A wet-sand multiply with a bluer factor (0.60, 0.62, 0.70) darkens AND desaturates; a warm factor made a burnt-orange smear.
- (Water r2) Check other cameras with a crop of the frame edge facing the sea before re-rendering them: McDonald's / Travel / Say Hello show dry sand only, so the sea and wet band changes do not reach them.
- (Water r2) The 4K overview final crashed at 10 min (C++ exception, free RAM fell to 244 MB of 24 GB: Chrome 8.7 GB + Claude 6.4 GB + Figma 2.3 GB open). Before a long final, check free RAM is > ~9 GB; Blender needs ~7 GB for this scene.

- (RT r4, 29 Dec) The rt colour estimator followed TEX_BRICK's first input (Color1 0.94 grey), so every filler roof and brick wall exported as the same light grey and the bake hid it with a 0.18-0.35 "roof gain". Check what a node TYPE returns before tuning a region gain; fixed by averaging bricks/mortar by area and letting a MULTIPLY by a brick texture multiply.
- (RT r4) Region gains fitted to one set of stills go stale when the stills are re-rendered: against the 29 Dec stills the r3 gains (pavement 0.71, wall 1.55, lawn 0.33-0.54) were all wrong by 1.4-2x while the page had not changed. Re-measure against the stills of the day before every bake, and keep gains near 1 unless a material is proven misread.
- (RT r4) A hidden Browser pane throttles timers and image decodes to minutes (a 4k still decode never finished). Drive a headless Chrome with the real GPU over CDP instead (rt/cdp.mjs: eval / shot / ortho); CDP emulation overrides end with the session, so pass the size on every call that measures or shoots.
- (RT r4 water) Porting Blender noise thresholds to value noise needs re-tuning by look: the 0.60-0.74 crest band lit 4x more sea than in Cycles (grey cloud blobs); 0.66-0.80 matched. Find a lift's source by switching parts off (sun 0, env 0) and measuring the share of bright pixels before changing normals.
- (RT r4 phone) Draw calls on the phone were the ground's 40 m tiles x looks (~120 meshes, x2 with shadows): joining them per look into 80 m cells at load cut start 229 -> 165 draws. VSM soft shadows cost +66 draws and 2x frame time on the phone; PCF with shadow.radius gives the same soft look at no extra draws.
- (RT r4) Never edit a shell script while a background run of it is going: bash reads the file as it runs, so my mid-run edit became a syntax error after the 60 min export (the bake step never ran). Copy the script to a temp file and run the copy.
