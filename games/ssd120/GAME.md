# Spider-Man: Shattered Dimensions (USA) at 120 pictures a second (WideMelon 120)

Internal name `SPIDER_MANSD`, game ID `B3PE BA2AAFFD` (the last letter E is the USA version). Target: WideMelon 120, whose
display refreshes at 120 Hz while the game asks for it (register 0x04FFFA80). `codes.txt` is **generated** by
`notes/build_codes.py` from `caves/inbetween.s`: never edit it by hand.

## Current status
- 2026-12-24: first working version, 369 codes. The whole first level (opening, streets, Mysterio) shows about 119 different
  pictures a second instead of 30. Measured on the Mac in WideMelon 120's core only: **not tried on a device**.
- The game itself is untouched: 30 steps a second. With the same buttons the last picture of every step is the original's,
  pixel by pixel, in every scene measured.
- Menus, comic scenes, lower screen, fades and drawn animation frames stay as in the original.
- Without the register (or display at 60 Hz) it shows 60 different pictures a second.

## Which approach, and why
**The logic stays at its own 30 steps and the game draws real states in between.** Not rescaled logic: the game counts
frames everywhere (scripts, combos, animations, physics), and rescaling by 4 would change jumps and fights.
Each step the game's own drawing of the scene runs 4 times (2 at 60 Hz). In drawing k the camera, every object and every
animated bone are placed k/4 of the way from the step before to this one; k = 4 is the game's own drawing, unchanged. The
geometry engine draws every one of them; no picture is made from other pictures.

| | refresh 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| work | logic, draw 1/4 | draw 2/4 | draw 3/4 | draw 4/4, clean up |

- **VBlank**: the game's handler (0x01FF8840) is replaced in the SDK's table by one that at 120 Hz calls it every second
  refresh, so the limiter, fades, waits and loads keep their time. In the other refresh only the textures waiting are sent.
- **Matrices**: `lerp43` keeps the matrices of the step before in a table (key = address of the matrix, or render object +
  bone). It does not blend what was not drawn in the step before, what moved more than 16 units in one axis (a cut) or
  turned more than 90 degrees. Rotations get their length back after blending.
- **Late logic** (half a step or more): straight to the whole picture, so no step gets longer.

## Measured (`notes/compare.py`, ARM9 x4, original at 60 Hz against patch at 120 Hz, same buttons at the same step)
| Scene | Steps/s | Different pictures/s, top screen | Whole pictures the same |
|---|---|---|---|
| Opening scene | 29.9 -> 29.9 | 29.9 -> 119.2 | 281 of 281 |
| Walk, climb the crate, jump | 29.9 -> 29.8 | 30.1 -> 118.7 | 161 of 161 |
| Web swing | 29.9 -> 29.8 | 29.9 -> 119.5 | 161 of 161 |
| Web zip | 29.8 -> 29.8 | 29.8 -> 119.5 | 176 of 176 |
| Wall crawl, breaking crates | 29.9 -> 29.9 | 29.9 -> 118.8 | 281 of 281 |
| Collectible, doors, save point, boss entrance (includes still panels) | 29.6 -> 29.6 | 20.2 -> 96.2 | 440 of 441 |
| Mysterio: combat | 29.9 -> 29.9 | 29.9 -> 118.7 | 386 of 386 |
| Mysterio: random buttons | 29.9 -> 29.9 | 29.9 -> 119.4 | 236 of 236 |
| After the boss: car park, building with windows (includes a load) | 29.3 -> 29.3 | 29.8 -> 112.7 | 202 of 202 |
| Mysterio: end of the fight, load, start of the comic | 29.7 -> 29.7 | 24.7 -> 89.6 | 599 of 620 |
| Comic scene | 28.7 -> 28.7 | 24.1 -> 24.2 | 284 of 284 |
| Title and profile menus | 29.8 -> 29.8 | 3.0 -> 3.0 (only change with a button) | 325 of 325 |

The one different picture is a panel that darkens the scene: the darkening comes one refresh apart. The same happens when
pausing (294 of 295). At the end of the fight the 21 are around the load and then one step of shift, as the comic follows
the voices.
- **Other settings** (combat): 120 Hz with ARM9 x2: 118.5. 60 Hz: 59.6 at x4, 59.0 at x1 (29.5 steps/s against 29.9).
- **Button to picture**: 58 ms on average in the original, 38 ms now (4 phases of the press). The reading is still 30 a second.
- **Sound** (14 s of combat): same length and no drift; loudness follows the original's (correlation 0.89).
- **In-between pictures**: none looks like neither neighbour. The few local differences found are fast scenery.
- **Memory**: what differs step by step is the codes, stacks, timers, and lists of free nodes in another order (435 free in both).
- **Cold boot** with the exported file: to the first control of Spider-Man, at 120 Hz x4 and at 60 Hz x1.

## Where it is not 120, and why
| What | Shows | Why |
|---|---|---|
| Title, profiles, options, pause | as the original | 2D, still except when a button is pressed; not drawn by the scene |
| Comic scenes | about 24 | 2D layers moved by the script once a step; the scene is drawn twice a step, so it is left alone |
| Lower screen (map, messages) | up to 30 | 2D, changes once a step |
| Fades and darkened panels | 30 | screen brightness, once a step |
| Dust, flashes, sparks, other drawn frames | position 120, frame 30 | the frames are textures: there is nothing in between |
| First picture of something that appears, cuts, turns of more than 90 degrees | on the step | there is no step before to blend with |
| Object scale, field of view, texture scrolling | on the step | not blended (no fault seen) |

## Not checked
- A device: real speed, heat, and savestates made there.
- Noir, 2099 and Ultimate levels, their powers, other bosses, challenges, running out of health, stylus events.
- The whole Mysterio fight in one go with the codes: it was beaten in the original, and the codes were compared from saved
  states along the way (start, middle, end, stealing the tablet, comic).
- Hours of play (the table has 256 entries, the busiest scene had used 217 since boot; if it fills up, that object just
  moves on the step).

## Memory map
| Address | What it is |
|---|---|
| 0x02008F18 / 0x02008EC0 | main loop / one step: 0x0200890C (update, draw), then 0x02009998 (present) |
| 0x020099C8, 0x020099D2 | limiter: `cmp r0,#2` on the count of VBlanks at 0x02158078 (reset at 0x020099E0) |
| 0x02008440 | wait for VBlank; also used by fades and loads |
| 0x01FF8840 | VBlank handler (ITCM); its place in the SDK's table is DTCM 0x02FE0000 |
| 0x020C8C70 | sends the waiting textures if the queue is ready ([[0x021580B4]+0x14]+0x18) |
| 0x02018168 (vtable word 0x02127A08) | draws the scene: reset, 0x0201818C (camera 0x0201AEFC and layers), swap, clean up |
| 0x020EFAE7 / 0x020E0721 | return address of the usual caller of that / of the comic scenes' extra one |
| 0x0215E27C, 0x0215E238 | camera matrix, projection matrix |
| 0x01FF8A90 / 0x02024298 | sends an object's matrix / builds it (pointer in r4 + 8 at 0x020242CC) |
| 0x02018CF4 | sprites in the scene |
| 0x0202EA20 / 0x0202F110 | NNS_G3dDraw / node description; bone matrix sent at 0x0202F3E4 |
| 0x021580D0 | list of free nodes |
| 0x02332860 | Spider-Man's health in the Mysterio fight: most, now, now/most (fixed point; heap, changes with the scene) |

## Code caves (free memory in use)
| Address | Purpose | Patched site |
|---|---|---|
| 0x02000000-0x0200059B | code | 0x02127A08, 0x0201AF74, 0x020242CC, 0x02018DB4, 0x0202F3E4 |
| 0x02001700-0x020017FF | state | |
| 0x02001800-0x02003FFF | matrices of the step before | |

The 16 KB under the ARM9 program: the original never writes there (watched for 60 s from cold and 14 s of combat).

## To do
- [ ] Try it on a device.
- [ ] Noir, 2099 and Ultimate levels.
- [ ] If wanted: comic scenes and fades at 120.

## Lessons for this game
1. Same studio as Web of Shadows, but another engine: Thumb code, no overlays, NitroSystem G3D. Nothing carries over.
2. Taking the limiter down to 1 VBlank gives 60 steps a second and exactly double speed.
3. Hiding refreshes from the game also hid its texture uploads: dust flashed for one picture. They must run in every refresh.
4. A drawing that crosses a refresh is shown one later, and the next one then waits for it: take the time **after** drawing,
   not before, or the whole step ends late.
5. Count how many times a step draws the scene: comic scenes do it twice, and with in-between pictures they ran at 20 steps/s.
6. Compare with the buttons tied to the step number, not to the time, and check that both start on the same step (`WARM`).
   When the voices end moves the opening's fade by up to 4 steps, in the original too, with the ARM9 clock.
