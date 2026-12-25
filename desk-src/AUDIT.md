# Desk audit, 25 Dec

Judged from 4 renders + 2 live screenshots (Original view, top and scroll end, 1280 px).

**Chips: close in Blender, far on the page.** Render has gloss; live they are flat pastel matte with no highlight.
- Subsurface 0.25, radius tinted to body colour; body roughness 0.2 -> 0.08, coat 1.0. Reference reads as hard candy.
- Icons look printed. Emboss 0.6 mm and give them their own darker glossy material.
- Live: no env map reflections. Bake the Blender look or add a real HDRI at envMapIntensity ~1.5. Row is ~45 px tall, at least double.

**Laptop: far.** Reads as matte black plastic.
- Body is near-black with no metal response. Base colour ~#3a3b3f, metallic 1, roughness 0.35, finer grain; needs a long soft strip light to draw an edge highlight.
- No Fresnel chamfer line, hinge barrel, speaker perforation or rubber gasket. Screen glass shows a hard triangular reflection; use a large soft box.
- Wallpaper bars read as placeholder; put real UI on it. Key legends too small, keys have no dish (0.3 mm concave).
- Not on the live page at all.

**Notepad sheets: far.** Thick grey card, not paper.
- Thickness to 0.1 mm; white is #bdbdbd, raise to ~#f4f2ec.
- Torn spiral tabs are clean cut-outs; add ragged fibre edge via alpha noise.
- No curl or paper fibre; add 3-5 mm corner lift and a scanned roughness/normal map.

**Sticky notes: far.**
- Thick slabs. 0.1 mm, curl 8-12 mm at the free edge with a crease at the glue strip.
- Text is a computer font; use real marker strokes with ink bleed and uneven pressure.
- Colour is dull mustard; reference is canary #f7e98a with translucency 0.15.

**Passport: close (open pages), cover unseen.**
- Pages are dead flat; add gutter curve and 2 mm page-edge fan.
- Stamps too crisp and uniform; break ink with noise mask, vary opacity 60-90%.
- Shadow is a purple blurred rectangle offset 40 px, unrelated to the object. Replace with contact AO + one soft directional shadow.
- Gold foil vs reference not verified.

**Boarding pass: not judged.** Only a corner entered frame at scroll end.

**Game Boy: not judged.** Not in the Original view. Script has flat roughness 0.46 and no texture: add moulded-plastic micro bump and glossy screen lens.

**Blank sheet: far.** A flat cream polygon with no shadow, no thickness, no fibre. It is the largest object on screen and is empty.
- Add printed content (papers.jpg), contact shadow, slight warp, stack of 3 offset sheets.

**Name lettering: far.** Dark extruded italic with a muddy side; "PRODUCT DESIGNER" is illegible and collides with the name.
- Lift subtitle clear by 1 line, raise its size 2x.
- Give letters a bevel 1 mm + glossy coat so the top face catches light; drop the grey side colour.

**Overall lighting: far.** Uniform lavender wash, no key direction, no contact shadows, no speculars. This is the washed-out look.
- One warm key from top-left, cool fill at 1:4, ACES tone mapping, exposure down ~0.3 stop.
- Ground AO / contact shadows under every object.
- Darker, more saturated desk so pastels separate.

## Top 5
1. Live lighting: key light + HDRI reflections + contact shadows + ACES.
2. Scale and layout: objects fill under 20% of the frame; half the screen is empty lavender.
3. Paper objects (blank sheet, notepad, stickies): real 0.1 mm thickness, curl, fibre maps, handwritten ink.
4. Laptop: lighter metallic aluminium, chamfer highlights, real screen, then place it on the page.
5. Chips: SSS + clearcoat carried into the live page, embossed icons, 2x size.

## Round 2: notes (25 Dec)

Render judged: notes_r4.png. Note: ref/notepad.jpg is a flat vector graphic, so it sets likeness (colour, layout, holes), not photorealism.

**Notepad: close (likeness), still not photoreal.**
- Improved: no longer a grey slab; orange and charcoal match the ref; hole-and-slot edge reads right; the stack order and fan are correct.
- Not improved: white sheet has an embossed rim like 1 mm card; white is dull (~#ECE8E4); surface mottling reads as plaster, not fibre; sheets lie dead flat with no shadow between them; type is Arial-like and covers ~40% of sheet width (ref ~75%); holes ~35% too small.

**Stickies: close.**
- Improved: real curl with shadow under lifted edges, handwriting face, two ink colours, yellow much nearer.
- Not improved: yellow still dirty (~#E6D36E vs ref ~#F7E87A); writing is an obvious font (uniform stroke, perfect baselines) and too small on notes 1-2; glued top edge of note 2 is wavy; no visible fibre; under-edge shadows too pale.

Exposure: nothing blown or muddy. Lighting is soft and flat; top-left floor is near clipping.

## Top 5 fixes (round 2)
1. Thickness: `sd.thickness` .0006 -> .0001 (0.1 mm). Kill the rim on the white sheet (likely Normal Map `Strength` .7 at the alpha edge: drop to .25, fibre scale 3x finer).
2. Sticky colour #F7E87A, roughness .82 -> .7; keep the top 15 mm (glue strip) perfectly flat; raise `lift` values about 1.5x at the bottom corners only.
3. Ink: per-letter jitter (rotation +/-3 deg, baseline +/-0.4 mm), stroke 1.2-2.5 mm varying, ink #1B1B1B / #2340A8 at roughness .35; writing fills 70-80% of note width; add one cross-out or scribble.
4. Notepad: white #FAFAF7; geometric sans (Poppins), headline at 70% of sheet width; holes 5.4 mm at 8.8 mm pitch on a 100 mm sheet; lift the top sheet's free corner 2-3 mm, 0.3 mm gap between sheets.
5. Light: area `size` 1.2 -> 0.6 for firmer contact shadows; `energy` 190 -> 160 to pull the top-left floor back.

## Round 3: notes (25 Dec)

Render judged: notes_r5.png. Pixel samples: sticky face #C9B66A-#DCC773, white sheet #E7E2E2, floor top-left #EDE3FE (max 254).

**Notepad: close (likeness), far on photorealism. No real change.**
- Improved: firmer contact shadow under the stack; grain no longer plaster.
- Not improved: white sheet still has a soft bevelled rim and the charcoal sheet shows a light edge, so both read as 1 mm card; white is dull grey; headline ~30% of sheet width (ref ~75%), Arial-like; holes small; sheets dead flat.

**Stickies: close. Shape better, colour worse.**
- Improved: flat glue strip, convincing bottom-corner curl, firmer darker under-shadows, hand-drawn underline on "WHY?".
- Regressed: rendered yellow is darker and more mustard than round 2 (~#D7C371 vs ref #F7E87A), and uneven across notes (note 1 to note 6 drops ~10%).
- Still wrong: writing still reads as a font (jitter invisible at this size); notes 1-2 text ~45% of width; no circle visible; no fibre, surface reads as matte plastic; note 2's right and bottom edges are wavy; notes 4-5 corner shadows are long enough to look like 8-10 mm lift.

Wrong now: nothing clipping or unreadable; top-left floor one step from blown.

## Top 5 fixes (round 3)
1. Sticky colour: render must land at #F7E87A, not the base colour. Raise base value ~15% (or key energy back to 190 and shrink spread to stop the top-left hot spot); even falloff across the six.
2. Notepad edge: remove bevel/solidify rim and normal map at the alpha edge; true 0.12 mm, sharp cut.
3. Notepad type: Poppins, headline 70% of sheet width, body 55%; holes 5.4 mm at 8.8 mm pitch; white #FAFAF7.
4. Lift top sheet's free corner 2-3 mm, 0.3 mm gaps; cap sticky corner lift at 4-5 mm, straighten note 2's edges.
5. Ink: jitter 3x (rotation +/-6 deg, size +/-12%), stroke 1.5-2.5 mm, fill 70-80% of width on notes 1-2, add the circle; fibre bump at 0.1 mm scale, strength .1.

## Round 4: notes (25 Dec)

Render judged: notes_r7.png. Pixel samples: white sheet #FFFFFF (94% of its face clipped, sd 0), stickies #FFFF98-#FFFFA5 (R and G clipped), orange #FF8353 (R clipped), charcoal #565458, floor #F1E7FF everywhere (B clipped). 95% of the frame has a channel at 250+.

**Notepad: close on likeness, far on photorealism.**
- Improved: new artwork arrived; sheet is white; rim gone, edges read as thin paper; big headline, "no. 01", tight contact line under the white sheet.
- Regressed: exposure. The white face is pure clipped white with zero shading, so it reads as a vector shape.
- Wrong: holes read as a comb of square teeth, about 17 across (ref 11 round holes with a narrow slot); charcoal is mid-grey and reads as a cast shadow, not a sheet; body copy is pale grey hairline (#DFDDDE average), near unreadable; headline about 55% of sheet width (ref 75%); lifted corner not visible; no gaps between sheets.

**Stickies: close on likeness, far on photorealism.**
- Improved: writing now reads as a hand; underline and circle present; colour even across the six; edges straight.
- Regressed: yellow overshot to clipped lemon (ref #F7E87A); notes now nearly dead flat, curl and glue-strip break gone; shadows thin slivers.
- Wrong: notes 1-2 writing small and thin (about 60% width); circle cuts through "users"; no fibre.

Nothing clipped off, overflowing or floating. Blown out: yes, whole frame.

## Top 5 fixes (round 4)
1. Exposure: sun strength down about 35-40% (or exposure -0.6), Filmic/AgX. Targets: white sheet #F4F3EF max, stickies #F7E87A, floor under 240. Sun at 35-45 degrees elevation, angular size 3-5 degrees, so faces grade and shadows have direction.
2. Holes: round, 5.4 mm, slot 2 mm wide, pitch = sheet width / 11.
3. Charcoal to #2D2D2D with its own floor shadow; 0.3-0.5 mm gaps between sheets; top sheet free corner up 3 mm with a visible shadow wedge.
4. Stickies: bend along the glue strip, free edge 3-5 mm up, each note different; shadow widening to 4-6 mm at the free edge.
5. Ink and paper: body copy #2D2D2D, regular weight; headline 70% width; notes 1-2 strokes 2 mm, 75% width; circle clear of letters; fibre bump at 0.1 mm.

## Round 5: notes (25 Dec)

Render judged: notes_r8.png. Pixel samples: clipping 0% (was 95%). White sheet #DDD8D8, stickies #DBC971-#DECD76, orange #DA6942, charcoal #3E3C3D, floor #C4BBD5 identical far/near/left. Fibre, curl height and font judged by eye.

**Notepad: close on likeness, far on photorealism.**
- Improved: holes round with slots, 11 on the white sheet; charcoal reads as a sheet; headline about 70% width; body copy legible; nothing clipped.
- Regressed: exposure overcorrected. White is flat grey (lum 217-219 over the whole face, no gradient).
- Wrong: orange sheet's top edge still reads as square comb teeth; lifted corner barely visible, no shadow wedge; no gaps between sheets; shadow under the pad is a thin line.

**Stickies: close on likeness, far on photorealism.**
- Improved: stroke weight and size, three-line layouts, circle clears "5 users", no clipping.
- Regressed: yellow now dull mustard (target #F7E87A).
- Wrong: curl still reads flat (face lum varies only 175-182, no glue-strip crease); shadows 2-3 px slivers; lettering is plainly a font (identical repeated letters, uniform ink); fibre not visible.

Nothing overflowing, cut off, clipping or floating. Floor is one flat colour with zero falloff, which reads as CG backdrop.

## Top 5 fixes (round 5)
1. Exposure up about +0.3 stop: white #F2F0EC, stickies #F7E87A, orange #F26F3F. Keep under 250.
2. Add light falloff: smaller, lower key (30-35 degrees) plus soft fill, so faces and floor grade 8-12% across.
3. Stickies: real crease at the glue strip, free edge 6-10 mm at this camera, shadow widening to 5-7 mm.
4. Notepad: orange holes round like the white sheet; corner lift 8 mm with shadow wedge; 0.5 mm sheet gaps.
5. Ink: per-letter jitter (size, baseline, rotation), stroke-end pooling, slight bleed; fibre bump doubled or add a fibre colour map.

**Good enough at quarter size? Yes, narrowly.** Shapes, colours and words read cleanly at 400 px and the font and fibre flaws vanish. What still shows is the dull grey white and mustard yellow, so do fix 1 first.

## Phone, round 1 (25 Dec)

**Front: close. Back: far.**

**Plainly wrong**
- Back view: orange, pink and blue screen light leaks onto the desk under the phone. A face-down phone sits flush, so it is floating or the emission is far too strong.
- USB-C port is a square-cornered black rectangle. It should be a stadium.
- Lens glass shows faceted black shards (low-poly interior). Flash is a flat cream sticker.
- Back panel is muddy flat grey (about #8A867E) with no glass sheen. Reads as painted plastic.
- Side buttons are blown white and stick out about 1 mm.
- Front: wallpaper wraps over the bottom glass curve, so there is no even black border. Screen reflections are hard-edged polygons.
- Phone icon handset reads as a smile. Labels are in an over-wide font. Only 4 icon rows, so the grid looks top-heavy.

**Top 6 fixes**
1. Seat it: glass 0 mm off the desk when face-down; screen emission 1.0-1.5 max; add a 1-2 mm tight contact shadow in both views.
2. Back glass: #B8B2A6, roughness 0.35-0.4, thin clearcoat (0.3, roughness 0.1), 0.3 mm chamfer to the band. Plateau raised 1.0 mm with a 2.5 mm fillet, same glass.
3. Lenses: 64-segment rings, 15.5 mm outer, polished titanium (roughness 0.15). Glass recessed 0.6 mm, IOR 1.5, over a black barrel with 3 concentric rings and a 5 mm iris. Flash: 6.5 mm frosted dome over a yellow LED (#E8D48A).
4. Band: #A7A199, metallic 1, roughness 0.3, anisotropic 0.6 along its length, 0.4 mm edge chamfers. Port 8.3 x 2.6 mm stadium, 3 mm deep. Add 1 mm antenna lines (#8E8A84). Buttons in band colour, 0.4 mm proud.
5. Screen: uniform 1.5 mm black border on all four sides, flat display under the glass. Replace polygon reflections with one large softbox (1.5 x 1 m, upper left) at under 15% strength.
6. Lighting: key from 45 degrees left-back, fill at 1:3, desk lifted to about #B9B0CC. Home screen: add rows 5-6 or widgets, SF-like narrow labels, redraw the handset.

**Good enough for the desk at a third size, from above? Front yes, back no.** Screen-up, the silhouette, island, grid and dock read as an iPhone, and the port and font flaws vanish. Do fix 1 and 5 first: the missing bottom border and weak contact shadow still show at small size.

## Phone, round 2 (25 Dec)

**Front: close (not yet matches). Back: still far, though nearer.**

**Improved**
- Light leak gone; phone sits flush face-down. Port is a proper stadium. Back is lighter and no longer muddy. Lock screen reads as an iPhone at a glance.

**Regressed**
- Scene is now high-key and washed: the band turns pinkish and almost merges with the desk. Contact shadow is weaker than before.
- Right-hand screen reflection is near white and wipes out the wallpaper.

**Plainly wrong**
- Border is not even: the left side reads about twice the right and looks grey, not black. 3 mm is also too thick; a real Pro shows about 1.5 mm.
- Dynamic Island looks like a glossy pit with a streak inside. It should be a flat black pill.
- Padlock touches the island. Home bar sits on the bottom border and is too wide and too solid.
- Clock is too small, too heavy and too wide (extended font). Date line is too bold.
- Back view: buttons are still blown white. Flash is a flat cream disc touching the lens ring. Lens glass is still faceted shards. Back glass has no sheen at all: flat putty.

**Fine as is:** status icons (could be 15% larger), torch and camera buttons (move 2 mm further in from the edges).

**Top 6 fixes**
1. Replace the polygon reflections with one soft-edged softbox, under 15% strength.
2. Border: pure black, 1.5-2 mm, identical on all four sides; check the left edge.
3. Lock-screen type: clock 1.5x taller in a normal-width SF-like semibold, about 55% of screen width; date in medium weight; padlock 3 mm below the island; home bar 35% width, 3 mm above the screen edge.
4. Island: flat black, at most a faint 1 mm lens dot.
5. Lenses and flash as in round 1 fix 3; move the flash 2 mm clear of the ring.
6. Back glass roughness 0.3 with a soft gradient reflection; buttons in band colour; band #A7A199 with anisotropy and antenna lines; key light down 15%; tight contact shadow.

**Good enough for the desk at a third size, from above? Front yes, after fixes 1 and 2. Back no.**

## Printer, round 1 (25 Dec)

Judged by eye (no image library for pixel sampling); hex values and mm are estimates on a 300 mm wide body.

**Top-down: close in layout, far in material and light.** Proportions, slot position and paper width (about 65% of body) are right. The rest is not.

**Three-quarter: the body holds up; the paper feed and the dark card do not.**

**Plainly wrong**
- Body and paper are both blown to pure white, so the sheet melts into the printer. Reference body is light grey, paper brighter.
- Slot is a deep charcoal pit. Reference is a shallow light-grey tray with four small black paper guides.
- Paper bridges the slot like a lid over a void; it does not come out of anything.
- Almost no shadow: the printer reads as a flat sticker. Reference has a soft shadow falling right and down.
- Desk is a plain greige gradient, lighter and pinker than the stone.
- Cable is twice too thick, straight, grey, with a smooth plug.
- Corners too round. Rim line only shows on the right and bottom.
- Crop too tight: body fills 94% of the width (reference 76%).
- Dark card has no thickness or shadow: a decal. Paper edge is razor thin. Print ink is grey, not black.

**Top 6 fixes**
1. Exposure: body #DCDBD8, roughness 0.45; paper #F0F0F2, roughness 0.6. Nothing clips.
2. Light: one large softbox upper left, about 45° high; shadow 15-25 mm, soft, to the right and below. Add a tight contact shadow.
3. Slot: floor and walls #C9C9C6, 8-10 mm deep; four black guides about 6 x 12 mm; paper rises from a 2 mm gap at the back wall.
4. Desk: warm grey stone #8F877E, roughness 0.6, soft mottling and faint veins.
5. Cable: 4.5 mm, #111111, gentle S-curve to the upper right; ribbed strain relief 11 x 15 mm, five rings.
6. Corner radius 30 → 19 mm; full 0.5 mm groove 3 mm inside the rim; pull camera back 1.25x; card 0.3 mm thick with shadow.

**Good enough for the desk at a third size? No.** After fixes 1-3, yes.

## Printer, round 2 (25 Dec)

Pixels sampled with PIL (12 px patches, clip histogram); ink, cable, texture and geometry judged by eye.

**Top-down: close.** Layout now matches: body 75% of frame width (ref 76%), aspect 1.28 (1.29), paper 64% of body (65%), overhang 38% (39%). Exposure does not.

**Three-quarter: close.** Believable object; lit paper is blown.

**Improved:** framing, corner radius, shadow direction (right and down) and softness, light tray with guides, paper rising from the back, cable thickness, S-curve and ribbed relief, dark card now reads as a card.

**Plainly wrong / regressed**
- "Nothing clipped" is false: 17.9% (a) and 18.2% (b) of pixels are ≥250. Body left and paper are both #FFFFFF; reference clips 0%, body #DDDFDE, paper #DBDBE3 (cooler, not brighter). Sheet still melts into the body on the lit side.
- Light falls off across the body: #FFFFFF left to #D4D4D1 right. Reference is even (#DD to #DC).
- New: a dark band where the paper bends over the front edge, #8F8F8D against the reference's #D3D3DB. Reads as dirty.
- Desk has the right colour top-left (#D0C8BF vs #CBC6C0) but no stone: flat gradient, no mottling or veins, and too light lower right (#716C66 vs #4A453F).
- Ink is charcoal, cable dark grey, not black. Paper edge reads about 1 mm thick.
- Rim line gone on top and left (lost in the clip). Dark card is cut by the frame in (a). Feed gap is a heavy dark bar in (b); paper seems to kink at the upper right guide. No floating seen.

**Top 6 fixes**
1. Exposure: key down about 0.6 stop; body #DDDFDE, paper cooler #E4E4EA, nothing above 245.
2. Bigger softbox or right-side fill so the body varies under 5% left to right.
3. Paper: bend radius 25-30 mm, slight translucency; shaded side no darker than #C0C0C0.
4. Desk: low-contrast mottling, hairline veins, fine bump; darker falloff lower right.
5. Ink and cable #141414; sheet edge visibly thinner; card fully in or out of (a).
6. Feed gap 2 mm and lighter; check right guides for intersection; confirm full rim line.

**Good enough for the desk at a third size? No.** One pass away: fixes 1-3 make it yes.

## Printer, round 3 (25 Dec)

Pixels sampled with PIL (12 px patches, clip histogram, desk residual after removing the gradient); ink, cable, geometry judged by eye.

**Top-down: close.** **Three-quarter: close.** Neither matches yet.

**Improved**
- Clipping 17.9% to 2.2% (a), 18.2% to 2.6% (b). Reference 0%.
- Body #E8E8E6 left, #D4D4D2 right; reference at the same points #DEE0DF, #C9CBCA. Same falloff, about 10 levels bright.
- Paper bend #D0CFCD (was #8F8F8D; reference #D5D6DB). Dirty band gone, bend in (b) is clean.
- Sheet edge thin, feed gap lighter, guides clear of the paper, card out of (a). No floating or intersections seen.

**Regressed / plainly wrong**
- Desk went dark and flat: top-left #9B958E (round 2 #D0C8BF, reference #D0CBC5), lower right #89837C (reference #59524C). Reference runs light to dark across the frame; mine is one grey.
- Mottling and veins do not show at all: residual sd 0.48 against the reference's 3.89. Not fake-looking, just invisible.
- Shadows lost: right of the body #65615B on a #89 desk (reference #322E26). Almost no paper shadow on the desk in (a), so the sheet looks pasted.
- Paper flat part still #F3F3F1 and warm; reference #DBDBE3, cool. 6-9% of pixels are 245 or above.
- Ink and cable still charcoal: darkest 0.5% is 56 (reference 25).
- Tray guides read as four heavy grey blocks in (a).

**Top 5 fixes**
1. Bring back a directional key from upper left: desk #D0 top-left falling to #55 lower right, body shadow near #35.
2. Paper albedo down to about 0.80 with a slight blue tint; nothing above 240.
3. Desk texture contrast up about 8 times (target residual sd 3-4), veins just visible.
4. Ink and cable #141414, cable less glossy.
5. Guides smaller and lighter; body down about 10 levels.

**Good enough for the desk at a third size? Yes** for the printer and sheet, once fix 4 is in and the portfolio desk supplies the shadow. This desk plane is not usable.


## Live page audit (25 Dec)

Page desk.html?enter=orig, steps f = 0 / 0.33 / 0.66 / 1 of desk.scroll.max. Desktop 1415x931 (max 6.6), phone 375x812 (max 12.6). Console: no errors. Laptop absent (known).

### Desktop
- **f=0:** Name readable; "PRODUCT DESIGNER" barely (extrusion smears the letters). Chips: 6 logos readable, GitHub coin edge-on (barely), blue React chip washed out (unreadable). Blank sheet cut off right and bottom, a big empty cream slab. Top 30% dead space.
- **f=0.33:** Passport cut off left and bottom, phone cut off bottom, sheet still dominates. Stamps readable, clock readable. Passport has a heavy dark shadow; chips and sheet have almost none (mismatch).
- **f=0.66:** Name slides under the nav pill and is cut in half (broken). Background turns flat pale pink, vignette gone; passport, phone, boarding pass and Game Boy have no shadow, so they look pasted. Boarding pass: HLO > PFO readable, small print unreadable, cream on pink is washed out. Stamps barely. Game Boy screen readable. Bottom 25% empty.
- **f=1:** Printer and dark card are cut off at the bottom; scroll ends before either is fully shown. Notepad headline readable, body barely (pale grey italic). Stickies: 4 readable, "Research first..." and "Ship it. Then polish." barely. White card: name readable, body unreadable. Dark card: name readable, body barely. Empty band between notepad row and printer. Top row (passport, phone, pass) hides under the nav.

### Phone
- **f=0:** Name readable, subtitle barely. Chips cut off at the right edge (2 of 8 half gone), logos unreadable. Sheet corner and passport corner poke in. Top 40% empty.
- **f=0.33:** Name barely, subtitle unreadable. Passport cut off right (half the spread gone). Blank sheet fills the lower-left 40% of the screen with nothing on it. Stamps readable.
- **f=0.66:** Phone cut off left, Game Boy cut off right, notepad cut off bottom ("...work" only). Name and chips tiny, unreadable. Boarding pass: route barely, rest unreadable. Clock readable.
- **f=1:** Printer and both pricing cards MISSING; only two blurred shadows at the bottom edge. Everything else shrunk into the top 55%; bottom 40% empty. Stickies readable (two barely), notepad headline barely, body unreadable, pass unreadable.

### Top 8 fixes
1. Phone: extend the scroll/camera end so the printer and both pricing cards are fully on screen.
2. Desktop f=1: same, the end frame must show the whole printer and dark card.
3. Phone layout: one column inside the 375 width; nothing cut by the side edges (chips, passport, phone, Game Boy).
4. Keep one lighting/background across the scroll; at desktop f=0.66 restore the vignette and give every object a contact shadow.
5. Stop the name sliding under the nav pill (fade it or pin it clear).
6. Shrink or fill the blank sheet; it is the largest object and carries nothing.
7. Raise text contrast and size: notepad body, pricing card body, boarding pass small print, subtitle.
8. Turn the GitHub coin face-up and darken the blue chip logo.
