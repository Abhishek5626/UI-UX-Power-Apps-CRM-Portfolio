# Reel DhiyxnQRIVQ notes (30 Dec 2026)

- **Title:** "Video by omnyalab" (caption: "Save these 12 words for your next 3D with Claude")
- **Creator:** omnyalab (Omnya Lab, "Renders & Films")
- **Length:** 37.1 s, 1080p vertical. Local copy: C:/Users/Kuki/Downloads/ig-30dec-2/reel.mp4 (+ reel.description, sheet.jpg)
- **Audio:** audio track present; no subtitles in the download, not transcribed. All words come from the on-screen captions and the post caption.

## What it is
A before/after flight (boat, then drone with a speed/altitude HUD) over a tropical tower city. 0-6 s: polished end result; 4-7 s: flat "before" (plain blue water, low-poly green trees, grey interior). Each next shot adds one "word" as a caption. It's a prompt-vocabulary list, not a tutorial. It shows no code, and its own caption says the prompts sit behind a "comment OPUS" giveaway. The final look reads as an offline render or film (path-traced interior, volumetrics), not live WebGL.

## Techniques (timestamp, R3F/three.js how, fit to sunny floating-island look, mobile cost)

1. **HDRI sky** (7-9 s). drei `<Environment files="sky.hdr" background />` or a baked sky gradient; a small 1k HDR for lighting only. Fit: yes, as a soft warm sky/IBL (keep the background a gradient like danielyesung). Mobile: low-medium (1k HDR ~1-2 MB; use `.ktx2`/small `.hdr`).
2. **Water shader** (10 s). Custom ShaderMaterial or drei/three `Water` with normal-map waves. Fit: **no**, we dropped water for sky-floating islands. Mobile: medium.
3. **Planar reflection** (11-13 s). `MeshReflectorMaterial` (drei) / `Reflector`. Fit: no (no water). Mobile: high (renders the scene twice).
4. **Textures** (on flat colours, 14 s caption "plastic turns into stone"). Texture maps on materials. Fit: mostly no, the look is vertex-colour flat; at most a tiny tiling noise/grass detail. Mobile: medium (memory, downloads).
5. **Normal maps** (14-16 s). `normalMap` on MeshStandardMaterial. Fit: weak; stylized look wants clean bevels baked in Blender. Mobile: low-medium.
6. **Soft shadows** (17 s). One directional light with `castShadow`, `shadow-mapSize 1024`, drei `<SoftShadows>`/PCFSoft, or `<ContactShadows>`/`<AccumulativeShadows>` under props; or bake into vertex colours. Fit: **yes**, the main grounding cue for the island look. Mobile: medium for live; ~0 if baked or static (`shadows` + `frameloop` freeze / `gl.shadowMap.autoUpdate=false`).
7. **Ambient occlusion** (18-19 s). Bake AO into vertex colours in Blender (best); else postprocessing `N8AO`. Fit: **yes**, soft corners suit the toy look. Mobile: baked ~0; N8AO high, so desktop only.
8. **Particles** (waterfall, 21-22 s). `<Points>`/instanced quads with a shader, drei `<Sparkles>`/`<Cloud>`. Fit: partly; slow drifting clouds or leaves below the islands fit, waterfalls don't. Mind the "no looping pulse/twinkle" taste rule. Mobile: low if under ~2k points.
9. **Environment map** (glass reflects sky, 23-25 s). Same drei `<Environment>` (preset or small HDR) so `metalness/roughness` glass picks up the sky. Fit: light use (car windows, shop glass). Mobile: low once the env is loaded.
10. **Volumetric light** (26-27 s). God-rays via postprocessing `GodRays`, or cheap cone meshes with additive gradient material, plus `<fog>`. Fit: a soft depth fog/haze yes; real volumetrics no. Mobile: fog ~0; god-rays pass high.
11. **Path tracing** (interior, 28-30 s). `three-gpu-pathtracer` for stills only. Fit: no for live; use it in Blender (Cycles) for the vertex-colour bakes we already do. Mobile: not viable live.
12. **Color grade** (31-32 s). `ToneMapping` (ACES/AgX) plus `HueSaturation`/`BrightnessContrast`/LUT in `@react-three/postprocessing`, or just tune `gl.toneMapping` and exposure. Fit: **yes**, a warm, slightly saturated grade. Mobile: low with a single merged effect pass; ~0 if done by tone mapping only.

## Fit summary for the island
Use: 6 soft shadows (baked + one live sun), 7 AO (baked), 12 colour grade, 1/9 small env map for IBL, light 10 haze/fog, a few drifting cloud particles (8).
Skip: 2 water, 3 reflection (no water now), 4/5 realistic textures (clash with the flat vertex-colour style), 11 live path tracing (Blender only).
Mobile rule: bake shadows and AO into vertex colours; keep live post to one pass or none on phones (drei `<PerformanceMonitor>` to drop it).
