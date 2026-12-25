# Desk object queue (25 Dec)

Rule: one object at a time. Each goes render -> auditor -> fix -> render again until the auditor says "matches"; only then is it final on the desk. Verdicts are logged in AUDIT.md.

| # | Object | Script | Reference | Last verdict | On desk |
|---|---|---|---|---|---|
| 1 | Printer + two pricing cards | printer.py | ref/printer.jpg | round 3: close, good enough for the desk | yes (not final) |
| 2 | iPhone, lock screen | iphone.py | real iPhone Pro | round 2: front close, back far | yes (not final) |
| 3 | Notepad sheets + sticky notes | notes.py | ref/notepad.jpg, ref/stickies.jpg | round 5: close | yes (not final) |
| 4 | Laptop | macbook.py | space-black MacBook Pro 14 | round 1: far; reworked, not re-audited | yes (not final) |
| 5 | Printed research papers | not started | ref/papers.jpg | - | no |
| 6 | Open notebook, clip, marker, paperclip | not started | ref/notebook.jpg | - | no |
| 7 | Passport: stamps, flat pages, shadow | passport.py | ref/cover.jpg + stamp photo | round 1: close (pages) | yes (not final) |
| 8 | Chips: soft candy plastic, pressed marks | chips.py | chips photo | round 1: close in Blender | yes (not final) |
| 9 | Blank sheet: grain, content | in page | - | round 1: far | yes |
| 10 | Boarding pass, Game Boy | gameboy.py | - | not judged | yes |
| 11 | Pen holder, car key (from the reference portfolio) | not started | to research | - | no |

Blender settings applied to every object: Cycles on the GPU with denoising, real sizes in mm, bevelled edges (no razor corners), measured roughness per material, fine bump or scanned normal maps for surface grain, clear coat on glass and glossy plastic, soft area key light plus fill, contact shadows, no clipped whites.
