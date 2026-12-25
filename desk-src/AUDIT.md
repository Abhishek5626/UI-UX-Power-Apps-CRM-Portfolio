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
