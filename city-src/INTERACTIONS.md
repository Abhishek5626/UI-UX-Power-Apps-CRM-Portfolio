# danielyesung.com: interaction teardown (27 Dec 2026)

Ideas only. None of their code, art, characters or sounds gets reused.

## 1 Summary and stack
It's a playable portfolio: four small islands (Seoul, Seattle, Austin, New York) linked by bridges, with a low-poly "Daniel" you walk, skate and jump with. Red pins open the case studies. Floating postcards hold memories. A **passport** (0/14) turns all of this into a collection game, and finishing it unlocks a ferry ride home. It runs in **real-time WebGL**: Vite + React (`src/main.tsx`, `index-*.js`, `App-*.js`, `Case-*.js` lazy chunk), **@react-three/fiber** (pmndrs credits in the bundle), **three.js** (`window.__THREE__`), **Rapier physics** (`rapier-*.wasm`, colliders, rigid bodies), **zustand** state, meshopt/Draco/KTX2-compressed **GLB per object** (`daniel.glb`, `magpie.glb`, `skateboard.glb`, `tiger.glb`, about 65 files that stream in city by city). Sound is **Web Audio** playing mp3 samples from `/sounds/` through a sfx bus, with pitch and volume jitter. There's no Howler, GSAP or Spline. Haptics use `navigator.vibrate` (tap, press and toggle patterns, plus an iOS fallback). Progress is saved in localStorage (`dw.stamps`, `dw.welcome`, `dw.coach.seen`, `dw.rat`, `dw.panel.wide`). The site respects `prefers-reduced-motion`, and without WebGL2 it falls back to plain `/about` and `/work` pages.

## 2 Every interaction (trigger -> what happens -> feedback -> why it works)
1. **Boot**: page load -> a clay-coloured overview of all 4 islands. Seoul turns full colour first while the others load, under the line "Building a small world of the cities I've lived in…" -> the loading screen doubles as a map preview -> the wait feels like part of the show.
2. **Intro camera**: the world is ready -> the camera dives from the overview to Daniel -> a welcome card ("Hi, I'm Daniel", 3 lines, speaker button "Hear it from me" for a voice intro) with **Look around** / **See my work (Enter)** -> a recruiter gets a one-click exit and a player gets an invitation. It shows once (`dw.welcome`).
3. **Click/tap to walk**: click the ground -> he pathfinds there. "Long trips go by skateboard": he hops on the board for a long trip -> footsteps that change with the surface (4 stone, 2 wood samples), board roll -> you can move with no keyboard at all.
4. **Clicking somewhere you can't go**: click water -> a dark toast: "That's the river. The bridges connect each city." / "Can't get there from here." -> a dead click becomes a bit of narration.
5. **WASD walk**: keys -> he walks, the camera follows smoothly.
6. **Hold Shift = skate**: he rides the board, faster -> board-roll loop, `board-pop` on Space (ollie), `jump-land` louder on harder landings, grind/scrape/squeak on rails -> movement is fun on its own.
7. **Boardslide trick**: grind a rail -> a live label "Boardslide", then "Boardslide · 3.2 m" when you land -> a tiny score with no score system.
8. **Proximity prompt**: walk near something -> a pill above him: `E` + verb ("Read the memory", "Pet the husky", "Feed the pigeons", "Sit for a while", "Throw the ball") -> one key, and the verb tells you what it does.
9. **Postcards (memories)**: E or click near a floating postcard icon -> a postcard pops up anchored over the place (place name, city/state, 1–2 personal lines, a stamp illustration). The counter ticks (1/14) and you get a `stamp` sound -> personality in small, skimmable pieces.
10. **Red work pins**: hover -> tooltip with company + role. Click -> he travels there, the counter stamps, and the case study opens in a right-hand panel (Previous / "3 of 3" / Next, widen/narrow, close). The URL becomes `#zello` and the camera reframes the island so it stays visible -> the work sits inside the world, deep-linkable, and you never lose your place.
11. **Top-right nav**: About me / Work / Résumé (PDF) / sound -> the plain route to everything, always visible.
12. **Passport (the "task list")**: the `0/14` button, bottom-left -> a sheet: "My work" (3 slots) + "Places I remember" (11 slots). Empty slots are dashed stamp outlines labelled by city. Filled slots show the stamp. The "How to explore" (?) card lists the verbs (WASD, Shift, Space, E, F, drag/scroll) -> the checklist tells you what's possible, and a visible count makes you want to finish it.
13. **Passport complete**: 14/14 -> "Passport complete… you now know more about me than most people I meet at parties", "Tell me you found them all" (contact CTA), then "Ferry unlocked" -> **Take me to the ferry** -> a ferry cutscene from NYC back to Seoul ("Skip · Esc") -> the reward is a moment, not a badge.
14. **Animals with verbs**: husky (pet, throw/pick up the ball, "Woof woof!"), sleeping tiger (pet/calm, a looping **purr** while petted), pigeons (feed, coo), gulls, magpie ("까치 · good news") -> each one has a speech bubble and its call plays **when the bubble appears**, louder the closer you are.
15. **The bird**: birds take off when you come close -> a wing-flap sound, at most once per 1.2 s -> the world reacts to you without asking for a click.
16. **Hidden pizza rat**: an easter egg you catch -> a "Wow, I'm impressed" card: "Take a screenshot and send it to me as proof" / "Let him go" -> a secret that ends in a conversation.
17. **Ambient life**: a cab that honks, a ferry and sailboat moving, wind bells, one ambience loop per city (`amb-seoul`/`-seattle`/`-austin`/`-nyc`, water, rain) -> each city sounds different.
18. **F = sit on a bench** -> he sits, the camera rests -> a calm moment.
19. **Camera controls**: drag = orbit, scroll/pinch = zoom. On-screen buttons: zoom +/-, "See the whole world", "Back to Daniel", mute -> you can always get back.
20. **Sound**: a mute toggle in 2 places ("Turn sound on" / "Mute sound"). The AudioContext resumes on the first gesture and suspends when the tab is hidden.

## 3 Flows
- **First visit**: clay map loads -> camera dive -> welcome card -> either *See my work* (Enter, opens a case panel) or *Look around* -> coach hints, each shown once (`dw.coach.seen`).
- **Exploring**: walk/skate -> prompts -> postcards and animals -> counter ticks -> open the passport to see the gaps -> chase the rest -> complete -> ferry cutscene.
- **Finding work/contact**: red pins in the world, the Work nav, case panels with Prev/Next, the Résumé PDF. Contact shows up at reward moments ("Tell me you found them all", "Send me the proof").
- **Mobile** (`hover:none, pointer:coarse`): a virtual stick ("Drag the circle to walk. Lean further to go faster.") plus action-pad buttons (Skate, Jump, contextual Throw/Sit). Tap anywhere to go there, drag to look, pinch to zoom. Postcards dock instead of floating (`desk-only` anchor). Separate layouts for ≤640px, ≤384px and short landscape. Vibrations on taps and toggles.

## 4 Adapt for our city (mobile-first)
- **Passport -> "City stamps"**: one stamp per place: My Studio, Travel, My Work (one per case study P1–P6), Say Hello, each brand store. Bottom-left chip "0/N". The sheet lists *verbs* the visitor can try (the task list the user likes). The finish reward is our own: e.g. the street lights come on at dusk and a "You've seen it all, say hello?" card that opens Say Hello.
- **Floating map pins** = our pins over each place. Tap -> the character walks there -> stamp + sound -> case study in a **full-screen drawer on phones** (matches the mobile-full-drawers rule), side panel on desktop, deep link `#p1`.
- **Main character = the user**: tap-to-walk first. A joystick is optional on phones, so a tap path is enough. Our own "fast travel" (a scooter or e-bike, not a skateboard) for long trips.
- **Welcome card** with two buttons: *See my work* / *Look around*. Recruiters must reach work in one tap.
- **Clicks on empty spots** answer with a short line in the user's voice.
- **Ambient life**: our own creatures and motion (e.g. crows or parakeets lifting off, a street dog, a chai cart's steam, an auto-rickshaw horn). Sound starts muted on mobile, with a visible toggle. Motion stays tied to state (premium-motion rule: no looping pulses).
- **Haptics** on tap/stamp (Android `vibrate`).
- **Don't copy**: their islands-per-city structure as-is, Daniel/tiger/magpie/rat/husky, the passport naming and its dashed-stamp art, the ferry ending, Korean labels, their sound files, the clay boot look, or their copy lines.

## 5 Build note
- **Fine on a pre-rendered isometric city** (one big render + DOM/canvas layer): pins, postcards, the stamp collection, toasts, the welcome card, case drawers, camera pan/zoom (CSS transform on a big image), tap-to-walk on a hand-drawn nav graph with a **sprite-sheet character** (8 directions, rendered in Blender), sprite animals with idle/fly-off frames, ambience and sfx through Web Audio, haptics, localStorage progress. Light and fast on phones.
- **Needs real-time 3D** (R3F + physics): free camera orbit, physics jumps, grinds and landings, ball throwing, a lit day/night that changes with the camera, large walkable worlds. Their scene loads about 65 GLBs plus a physics WASM, which is heavy for mobile.
- **Recommendation**: pre-rendered city + sprite character + DOM interaction layer now. A three.js layer later only if a feature really needs it.
