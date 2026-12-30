# Sound credits (all CC0 1.0, http://creativecommons.org/publicdomain/zero/1.0/)

Downloaded 29 Dec 2026; each licence checked on the source (Kenney: License.txt inside each zip says CC0; freesound: the sound page licence link is publicdomain/zero/1.0). Converted to mono mp3 with ffmpeg (trims and level changes noted).

## kenney-impact/ - Kenney "Impact Sounds" 1.0, https://kenney.nl/assets/impact-sounds
footstep_concrete_000-003 (stone steps), footstep_wood_000-001 (bridge steps), impactSoft_heavy_000 (jump land), impactPunch_medium_000 (stamp), impactBell_heavy_000 (soft bell)

## kenney-interface/ - Kenney "Interface Sounds" 1.0, https://kenney.nl/assets/interface-sounds
click_002 (ui tap), open_001 (ui open), close_001 (ui close)

## freesound/ - freesound.org HQ previews
birds.mp3: 'bird chirps5.wav by keweldog', https://freesound.org/people/keweldog/sounds/184870/ - licence http://creativecommons.org/publicdomain/zero/1.0/
dog_woof.mp3: 'Single Dog Bark by kwahmah_02', https://freesound.org/people/kwahmah_02/sounds/277058/ - licence http://creativecommons.org/publicdomain/zero/1.0/
wings.mp3: 'pigeons_fly away_ wing flaps_CsG by csaszi', https://freesound.org/people/csaszi/sounds/528250/ - licence http://creativecommons.org/publicdomain/zero/1.0/
water_loop.mp3: 'WavesOnTheShore.wav by richardemoore', https://freesound.org/people/richardemoore/sounds/260263/ - licence http://creativecommons.org/publicdomain/zero/1.0/
scooter_idle_loop.mp3: 'Motorcycle Startup and Idle by brucehep', https://freesound.org/people/brucehep/sounds/724080/ - licence http://creativecommons.org/publicdomain/zero/1.0/
Edits: wings first 1.6 s +16 dB; birds first 9 s +18 dB with fades; water 2-22 s +10 dB; scooter 8-11 s -12 dB (idle loop).

## Added 30 Dec 2026 (all freesound.org HQ previews, each page's licence link checked = http://creativecommons.org/publicdomain/zero/1.0/)
Built with numpy + ffmpeg: level set by EBU R128 loudness (peak capped -1 dB), loops get a 2 s crossfade from their end into their start.
music/ukulele_lofi_loop.mp3: 'simple relaxing guitar loop by Kodack' (ukulele + guitar, soft beat), https://freesound.org/people/Kodack/sounds/395037/ - CC0. Whole file = 5 sections of 9.697 s (48.485 s), 5 ms edge fades, stereo 128 kbps, -20 LUFS.
freesound/amb_meadow.mp3: 'Springtime birdsong with soft wind ambiance by rubindaniel', https://freesound.org/people/rubindaniel/sounds/847380/ - CC0. 107-169 s, -31 LUFS, mono 64 kbps.
freesound/amb_town.mp3: 'Fountain in small town by BonnyOrbit', https://freesound.org/people/BonnyOrbit/sounds/442481/ - CC0. 0-58 s, -31 LUFS.
freesound/amb_seaside.mp3: 'Pea Point, New Brunswick, Seaside ambience by AlexLane', https://freesound.org/people/AlexLane/sounds/530210/ - CC0. 67-129 s, -31 LUFS.
freesound/board_pop.mp3: 'popping up skateboard by nolimitkid', https://freesound.org/people/nolimitkid/sounds/515226/ - CC0 (scooter mount).
freesound/pin_pop.mp3: 'UI Bubble Pop by Qvantor', https://freesound.org/people/Qvantor/sounds/878245/ - CC0 (pin tap).
freesound/horn.mp3: 'Honk! (Vintage Bicycle Horn) by Breviceps', https://freesound.org/people/Breviceps/sounds/468441/ - CC0 (scooter horn).
freesound/wind_bell.mp3: 'wind chimes - single 04 by Anthousai', https://freesound.org/people/Anthousai/sounds/398496/ - CC0 (new island).
freesound/land_grass.mp3: 'SFXJumpLandingGrass.wav by WakuWakuWakuWaku', https://freesound.org/people/WakuWakuWakuWaku/sounds/422969/ - CC0 (small hops).
freesound/land_soft.mp3: 'Jump Landing [remix] by qubodup', https://freesound.org/people/qubodup/sounds/172960/ - CC0 (small hops).
music/calm_loop.mp3 (30 Dec 2026, replaces the ukulele loop as the music bed): 'Sleepy Upright Piano Seamless Loop by blankie.rest' (soft upright piano lullaby), https://freesound.org/people/blankie.rest/sounds/859607/ - CC0 (page licence link checked). Whole file with its last 2 s crossfaded into its start (113.75 s), +10.9 dB with a -1.5 dB limiter, -18 LUFS, stereo 128 kbps.
freesound/amb_wind.mp3 (30 Dec 2026, sky wind bed under every island): 'Looping Gentle Wind Ambience on an Open Desert Plain.wav by dhallcomposer', https://freesound.org/people/dhallcomposer/sounds/697217/ - CC0 (page licence link checked). 2-32 s with 32-34 s equal-power crossfaded into its start (30.0 s loop), mono, +19.1 dB with a -1.5 dB limiter, -24 LUFS, 96 kbps. Plays at 0.18 on the amb bus.
Balance pass 30 Dec 2026 (file LUFS + sound.ts gains, master left out): music bus 0.25 -> 0.2 (-32.4 LUFS); beds -42.5, wind -44.1; footsteps (0.7+0.5k)*0.6 -> (0.9+0.3k)*1.2: stone -38.5/-33.8 -> -30.3/-27.8 (walk/run); ui bus 0.45 -> 0.6, tap 0.7 -> 1.8 (-39.8 -> -29.1), pin 0.6 -> 0.65 (-32.5 -> -29.3), open/close 0.7 -> 0.45 (-24.9 -> -28.8), stamp 0.8 -> 0.6 and bell 0.35 -> 0.26 (unchanged loudness); board pop 0.7 -> 0.9 (-30.8 -> -28.7); scooter unchanged (-30.2 at full speed).
