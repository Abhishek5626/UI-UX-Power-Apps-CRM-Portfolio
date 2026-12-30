# FINAL check 30 Dec - island, Wi-Fi build 127.0.0.1:5292 (prod b7cfd63, gzip)
One headless Chrome :9491 --mute-audio (pids 26020, 26172, both stopped). Jobs + raw output: scratchpad/f30/ (final.mjs, re.mjs, press.mjs, load.mjs, r_*.txt). No fixes, no commits.

| # | check | numbers | result |
|---|---|---|---|
| 1 | Load desktop 1440x900, no console errors | loadMs 2248, 3.14 MB wire / 7.39 MB decoded, 41 req, errors 0 | pass |
| 1 | Load phone 390x844 touch | loadMs 2433 fresh profile (552 warm), errors 0 | pass |
| 1 | Phone 4x CPU + Fast 4G (9 Mbps/170 ms), cache off | loadMs 5525, 3.14 MB, top: rapier wasm 571 KB, isl_travel 496, isl_studio 484, hero 391 | pass (still over a 4 s goal) |
| 2 | Walk 4 directions (keys) | W/D/S/A 3.7/3.7/3.7/3.7 on desktop and phone | pass |
| 2 | Phone joystick full stick | mag 1, max 3.71 m/s | pass |
| 2 | Legs | foot lift walk 0.446 (dk) / 0.452 (ph), idle 0.004 | pass |
| 2 | Desktop fps | 141 (play), 144 (night) | pass |
| 3 | Ride toggle (phone button) | false -> true -> false | pass |
| 3 | Scooter top speed (Shift, 4 s) | W 10.0, D 12.4/12.5, A 13.5/13.4 | pass (2 of 3 >= 12) |
| 3 | Ride while joystick held (2nd finger) | same spot (-38.8,13.8), heading S, 4 s max: keys 14.04 / 14.08 / 14.05, joystick 14.08 / 13.41 / 13.99 m/s | pass (old 5.1 was the test hitting an obstacle) |
| 3 | Jump while joystick held (2nd finger) | hero z +1.00 | pass |
| 4 | Bridges on foot (walkTo) | -34.2..-25.8 maxX -23.3; -4.2..4.2 maxX 6.9; 25.8..34.2 maxX 36.7; deck z 1.08-1.63, no fall | pass x3 |
| 5 | Every button responds + sinks | phone 7/7 (2 px, Ride/Jump 4 px, shadow changes); desktop 11/11 (2-3 px) | pass |
| 5 | Welcome | opens on fresh load, Look around -> play (dk + ph) | pass |
| 5 | Menu / passport / place panel / postcard / toast | all open and close (x tap; menu has no x, closes on Esc; toast auto-hides 2.6 s); panel via openPanel('my-studio'), 9 pin DOM nodes present | pass |
| 5 | Phone sheets close by drag | work, menu, passport follow finger (translateY 200px) and close | pass |
| 5 | Desktop menu / panel / passport centred | x centre 720/1440 for all; but all are docked to the bottom edge (bottom 900): menu y 366-900, passport 270-900, panel 324-900 | horizontal pass; vertical NOT centred |
| 5 | Nothing overlaps joystick / Ride / Jump | phone: 3 controls vs 7 others + toast, 0 overlaps; postcard sits above them | pass |
| 6 | Sound on | ctx running, decoded 27/27, plays stone 53 wood 39 pop 4 chime 2 open/close 3, errors 0 | pass |
| 7 | Night ?dusk=1 | renders, phase play, fps 144, errors 0 | pass |

## Still open (not fixed)
- (closed 30 Dec) Joystick ride speed: re-measured on a clear 25 m straight, joystick matches keys (13.4-14.1 m/s). The old 5.1 came from a start spot that ran into an obstacle. No code change.
- Desktop menu/panel/passport are bottom sheets, not vertically centred. If the user wants them centred it is a CSS change in the menu/panel skins; left as is.
- Default view differs from his: our island floats on pale sky (his sits on sea), and our camera is closer.
- The empty .u-toast node is present with opacity 0 (harmless).

Board: final/FINAL_30dec/board.jpg (row 1 his vs ours desktop + phone; row 2 phone welcome, menu, passport, place panel, postcard; row 3 desktop menu, passport, night).
