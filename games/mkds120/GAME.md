# Mario Kart DS (USA) at 120 pictures a second (WideMelon 120)

Game ID `AMCE 59604513`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-22: 569 codes in 31 guarded parts. Races, time trials, battles, missions, the replay and the title's demo draw 120
  different pictures a second. Measured on the Mac in WideMelon 120's core only: **not tried on a device**.
- The game itself is untouched: 60 steps a second, as the original. The same buttons give the same race, step by step.
- Still at 60: menus, the fly-over before a race and before a battle (it draws 3D on both screens), the map on the lower
  screen, wireless and Wi-Fi.
- Without the register, or with the emulator set to 60 Hz, the game is the original.

## Why this way
The original already runs one step and draws one picture per VBlank (59.8 different pictures a second). Two ways to 120:
1. Logic at 120 with everything rescaled: physics, drift, items, CPU karts, random numbers and ghosts are all per step,
   so races, ghosts and records would stop matching the original.
2. **Chosen**: logic at 60 and one more picture, half way between the last step and this one.

Drawing half way usually costs delay. Here it does not, because at 120 Hz a step has two VBlanks:

| | VBlank S | S+1 | S+2 |
|---|---|---|---|
| work | logic, draw half way | draw the real state | next step |
| screen | | half way | the real state |

Time from a key press to the start of the first picture that shows it, 8 phases of the press: original 41.4 ms on average,
120 version 24.7 ms (x4 and x2 alike). That first picture is the half-way one; the real one came 8.4 ms before the original's.

## How it works
- `caves/frame.s`, RENDER replaces the call to race_render: asks for 120 Hz, draws the half-way picture, swaps, waits for the
  VBlank, draws the real one. If the logic alone took more than one VBlank, the half-way picture is skipped.
- `caves/frame.s`, START runs at every turn of every scene's loop: a turn that did not reach RENDER goes back to 60 Hz.
- `caves/interp.s`: before the half-way picture the drawn values of the camera, karts, course objects, items and particles
  are replaced by the average of the last two steps; after it they are put back. What moved more than CUT (64 units) on an
  axis (respawn, camera cut) is drawn as it is. Angles are averaged the short way round.
- Values that drawing itself advances (polygon ids, item box angle, a kart's flicker) are put back too, so they advance
  once per step.
- Guard: the code sits behind overlay 1 (0x021D0600-0x021DA300). Nintendo WFC loads overlays 0 and 3 there; then the two
  patched instructions get their original words back.

## Measured (WideMelon 120's core on the Mac, ARM9 x4 unless said)
"Equal" = all of every kart's memory, the race status and the camera, compared at every step with the same buttons.

| What | Result |
|---|---|
| 32 courses, GP 50cc with 8 karts, 45 s each | equal, 2693 of 2693 steps on each |
| Three 215 s races (player got lost, CPU karts raced) | equal, 12863 steps each |
| Figure-8 (3 laps, won) and Baby Park (5 laps, 3rd), to the results | equal, 10470 steps; same laps, places and points |
| Time trial, 3 laps, new record | race status and camera equal; one word at the place of a fourth kart, which does not exist in this mode, differs |
| Time trial against the ghost of that race; its replay | ghost equal; replay as the time trial |
| VS, balloon battle, mission 1-1, 60 s each | equal |
| ARM9 at x2; codes on without 120 Hz (Figure-8, Delfino, 45 s) | equal |
| All of RAM after 60 s (Figure-8, Bowser Castle) | only sound, timers, drawing leftovers and the patch differ |
| Different pictures a second, 32 courses, 21 s, ARM9 x2 | 119.3-119.7; less only while the screen is black after a fall |
| Real pictures against the original's | same pixels, except up to some hundreds around objects such as Lakitu |
| Half-way pictures: pixels unlike anything near them in both neighbours | usually 0-20 of 49152, worst seen 448 (texture shimmer) |
| From power-on: menus, fly-over, race, pause, quit, menus | 60 Hz, 60, 120, 120, 60 |

## Not checked
- Any real device, and how it feels.
- Wireless and Wi-Fi: they are meant to stay as the original, by a condition that was never run. The WFC guard was only tried
  by making its comparison fail.
- Whole cups, the award ceremony, credits, 100cc/150cc/mirror, shine runners, the other battle stages, missions other
  than 1-1 (bosses included).
- ARM9 at x1 with 120 Hz. Emulated ghost download, and other regions of the game.

## Memory map (USA)
| Address | What it is |
|---|---|
| 0x020487FC | scene loop (turn starts at 0x02037A40) |
| 0x0203A0DC / 0x02062464 / 0x02062284 | race scene step / race logic / race_render (ARM) |
| 0x020B2EC0 | returns 1 when paused (**Thumb**) |
| 0x02037658, 0x0200C894, 0x0214A9D0 | swap and wait, wait for an interrupt, G3X_Reset |
| [0x0217AA34] | race state: +4 step counter, +8 pictures drawn |
| [0x0217AA4C] | camera: position +0x24, matrix +0x30, +0x24C != 0 when it draws on both screens |
| [0x0217ACF8] | karts, 0x5A8 each: position +0x80, matrices +0x120, +0x150, +0x184 (tilted), wheel angle +0x3A4, flicker +0x384 |
| [0x0217B4D0] | course objects: list +0, count +4. Object: type +0, position +4, scale +0x1C, matrix +0x28 |
| [0x027E00CC] | 14 item sets of 0x44: list +4, size +8, in use +0x10. Item: position +0x50, matrix +0x94 |
| [0x0217B01C], [0x0217B024], [0x0217B02C] | particle sets: emitters +4. Emitter: particles +8 and +0x14 |
| particle (0x44) | position +8, rotation +0x20, age +0x26, size +0x30, origin +0x38 |
| [0x021755FC] | race status: random seed +0x47C, +0x494, +0x498 |
| [0x021759A0] | race configuration: course +0, mode +8 (0 GP, 1 TT, 2 battle, 3 VS, 4 mission, 5 Wi-Fi), display +0xC |
| 0x023CDEC0 | course of the next race (write it in the menu to force a course) |

## Lessons
1. The random seed comes from the clock while the race loads. Comparisons must start from a state saved after that, or even
   two runs of the original at different CPU speeds are different races.
2. Compare the last sample of each step: at the middle VBlank the averaged values can still be in memory.
3. A fast host (JIT, no 3D) hid a crash: a Thumb function called as ARM. Always run the interpreter with 3D too.
4. Look for what is drawn while the kart **moves**. Standing still hid the third kart matrix; without it the kart shook by
   4 pixels at 60 Hz in some places.
5. A particle's memory is reused at once: average only when its age is exactly one more than last step.
6. Check pictures, not only state: real ones must be the original's pixels, half-way ones must lie between their neighbours.
7. `notes/scenes.py` makes the states (needs the core's test host in HOST).
