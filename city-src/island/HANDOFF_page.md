# Island page helper: state 29 Dec late (see-through + smoothness pass, NOT proven yet)
Built (committed, see git log "Island see-through"):
- src/cut.ts: see-through circle per SEETHROUGH_TEARDOWN.md. cutout(mat) chains onBeforeCompile on every static_* material (glow patch kept). Uniforms uCut/uCutPlane/uBld[16]/uBldOn[16] updated in one useFrame (<Cutout/>) with preallocated vectors. Bayer 4x4 dither, smoothstep(.8,1), camera side only, > feet+0.15 m (ground never cut). Buildings are merged in one static mesh per island, so per-building cutOn is done in the shader: footprint of each island.json place (padded 0.6 m) picks its own eased uBldOn (ray hero+1.88 m -> camera vs padded box, damp rate 8). Sizes in hero heights: R = 2.62 m, centre +1.88 m (their 1.05/0.75 u on a 1.19 u hero).
- Hover lift: same footprints, G.hov from island onPointerMove / pin hover, colour x(1.10,1.04,0.97) eased (rate 12). placeAt(x,y) in cut.ts.
- Dusk: GlowMaterial emissive = smoothstep(dusk,.2,.85)*1.15; glow() shader uses the same curve.
- Pre-warm: <Prewarm/> initTexture on every texture + gl.compileAsync at 400/2500/6000 ms and 120 ms after each island load (checked: window.__rt.warm = 7 after 9 s, no shader errors).
- Hero: dt clamp 0.1; visual group drawn from G.hero each frame (no longer a child of the interpolated kinematic body, which lagged the camera by up to a physics step); no per-frame allocs in Hero/Dog/Birds/Lights/Probe/camera RU (input was already same-frame via G + getState()).
Checked: page loads 1440x900, phase welcome, 144 fps headless, 39 calls, no console errors from the new shaders. Teleporting the hero 7.5 m behind My Studio sets __rt.cut[0] = 1 (logic fires).
NOT checked / open (next helper, in order):
1. The hole itself is NOT visually confirmed: final/parity/cut_try1_1440.jpg (welcome card still up, hero hidden behind the hall, no hole seen). Dismiss the card first (Escape / "Look around"), let the camera follow, then look. If still no hole: log uCut vs gl_FragCoord (y origin bottom-left) and check discard path in the compiled shader (renderer.debug.checkShaderErrors).
2. Proof strip (cast.mjs) walking behind My Studio, ref vs ours, + rAF stats (mean, 1% low, >20 ms) at 390x844 DPR2 and 1440x900. Not done.
3. Welcome zoom/framing (coordinator 29 Dec): on phone his island fills the screen edge to edge (palace upper-left, hero lower-centre); ours is far out. Measure island width / screen width in both, both sizes, and match. Phone pairs must show the welcome card (clear localStorage at the page origin first).
4. UI.jsx + ui.css motion block (Leave wrapper) are now ours to commit, but only after checking panel / passport / menu open+close live. NOT done, not committed.
5. STABLE.txt not updated (nothing proven end to end yet).
Headless Chrome: launch with --mute-audio and its own --user-data-dir; kill by matching that dir in the command line.
