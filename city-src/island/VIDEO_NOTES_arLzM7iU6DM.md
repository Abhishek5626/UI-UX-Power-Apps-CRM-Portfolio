# Video notes: arLzM7iU6DM

- Title: "6 Claude Prompts that make your video game look crazy!"
- Creator: AISuperHub: Trending AI Prompts & Tools (YouTube Short)
- Length: 29 s, vertical. Speech covered by English auto captions (no whisper needed).
- Files: C:/Users/Kuki/Downloads/yt-30dec/ (v.webm, v.en-orig.vtt, v.info.json, frames/, sheet.jpg)
- What it is: a promo for a prompt list ("Comment CITY"). It shows a three.js night-city car racer. Its claim is that naming each render technique works better than asking to "make it look real". There is no code, no settings and no tutorial. It shows only the before/after result for each named effect.

## What it shows

Scene: a flat low-poly blue car on a sunny toon street (0-6 s, 23-24 s) turns into a wet, rainy, neon night city (0-1 s, 17-28 s). On-screen counter "1/6 ... 6/6".

| # | Time | Technique (video's words) | How in our stack (R3F 9, drei 10, three 0.187, ortho cam, baked meshopt glbs, vertex colours) |
|---|------|---------------------------|------|
| 1 | 6-10 s | Hard surface modeling: vents, grilles, panel lines cut into the car | Asset work, not a shader. Model the bevels, inset vents and panel grooves in Blender (bevel + inset + boolean), then bake AO into vertex colours. Same pipeline we already use. |
| 2 | 10-12 s | Clear coat: a second glossy paint layer | `meshPhysicalMaterial` with `clearcoat=1`, `clearcoatRoughness~0.05`. Only pays off with an environment map (drei `<Environment>` with a small HDR or `preset`). Vertex colours still work on it. |
| 3 | 12-15 s | Planar reflections: the wet road mirrors the street | drei `<MeshReflectorMaterial>` on the ground plane (blur, mixStrength, roughness map for puddles). Ortho cam is fine. Cheaper fake: mirrored, darkened copy of the scene under a semi-transparent ground, or a baked/blurred reflection texture. |
| 4 | 15-18 s | Neon bloom: signs and windows glow | Emissive materials with colour values above 1 and `toneMapped={false}`, plus a Bloom pass (`@react-three/postprocessing` `<EffectComposer><Bloom luminanceThreshold=1 mipmapBlur/>`). |
| 5 | 19-20 s | God rays: headlight beams through rain | Cheap: additive cone meshes with a gradient/fresnel shader (drei `<SpotLight volumetric>` does this). Full: postprocessing `<GodRays sun={mesh}>`. |
| 6 | 21-22 s | Motion blur: speed feels doubled | No built-in in postprocessing v6. Options: radial/zoom blur shader pass keyed to speed, or speed-line streak meshes. True per-object blur needs a velocity buffer (custom). |

Also seen but not named (frames 0-1, 13-28 s): rain streaks (instanced lines/points), wet dark asphalt (low roughness), exponential fog/haze (`<fogExp2>`), a night palette with tone mapping (ACES/AgX), and a speedometer HUD overlay (HTML).

## Needs a new library or asset

- New library: `@react-three/postprocessing` + `postprocessing` for 4, 5 (GodRays) and 6 (custom pass). Not installed now.
- Already have (drei): `MeshReflectorMaterial` (3), `Environment` (2), `SpotLight volumetric` (5 cheap).
- New asset: an HDR env map for clear coat (~50-300 KB; `preset` loads from a CDN, so better to self-host a small 1k .hdr). Re-modelled car/props for 1 (Blender).
- No library: clear coat material, fog, rain instancing, cone beams, emissive tweaks.

## Mobile cost (mid-range phone, rough)

| # | fps cost | load cost |
|---|----------|-----------|
| 1 Hard surface | Small. More triangles. Fine if baked + meshopt and kept under a few hundred k tris total. | +glb size (tens to hundreds of KB). |
| 2 Clear coat | Low-medium. Physical shader is heavier per pixel; apply only to hero objects. | Env map 50-300 KB. |
| 3 Planar reflection | High. Renders the scene twice (+ blur). Often -30-50% fps on phones. Use `resolution=256-512`, low blur, or the fake mirror. | None. |
| 4 Bloom | Medium. Composer + mipmap blur, ~2-4 ms on phones. Turns off MSAA unless set `multisampling`. | ~60-100 KB JS (gz ~25-35 KB). |
| 5 God rays | Cone meshes: very low. GodRays pass: medium-high (radial samples full-screen). | Included in postprocessing. |
| 6 Motion blur | Zoom-blur pass: medium. Velocity-buffer blur: high, skip on mobile. Streak meshes: low. | Small shader. |

Practical mobile rule: one composer pass chain (bloom + optional zoom blur), fake the reflections, cone-mesh beams, and drei `<PerformanceMonitor>`/`AdaptiveDpr` to drop effects below ~45 fps.

## Fit with the island

The video's look is a rainy night city at street level from a chase camera. Our island is daytime, floating in the sky, and uses an orthographic camera. Items 2 (clear coat on the taxi/cars), 4 (bloom on window/lamp emissives, for a dusk mode) and 1 (more modelled detail) carry over directly. Items 3, 5 and 6 are about wet roads, night and speed. On a sunny floating island they would mostly add cost without matching the reference look.
