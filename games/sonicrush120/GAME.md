# Sonic Rush (USA) at 120 pictures a second (WideMelon 120)

Game ID `ASCE 5DAD0049`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-23: acts and bosses of the eight zones draw up to 120 different pictures a second on both screens. Measured on the
  Mac in WideMelon 120's core only: **not tried on a device**.
- **Use ARM9 x2 or more.** At x1 the DS has no time left for the picture in between in 8-99 % of the steps (zone 8's acts almost
  never get it); the game is still right, but it looks like 60 there.
- The buttons answer sooner than in the original: see "Buttons".
- The game itself is untouched: 60 steps a second, as the original.
- Still at 60: menus, map, special stages, wireless. Tails' screen in boss fights keeps its own ~26 a second.
- Without the register, or with the emulator set to 60 Hz, the game is the original.

## Why this way
The original already runs one step and draws one picture per VBlank. So the logic stays at 60 and there is one more picture,
half way between the last step and this one. At 120 Hz a step has two VBlanks, so this adds no delay:

| | VBlank S | S+1 | S+2 |
|---|---|---|---|
| work | logic, send half-way 3D | send real 3D | next step |
| screen | | half way | the real state, when the original shows it |

Everything is done where the engine hands its picture to the hardware, not object by object, so all acts and bosses share it.

## Buttons
Time from a press to the start of the first picture that shows it, on any of the two screens: 16 moments of the press over one
step, jump or run from standing still, ms (mean, and range):

| | original | 120, buttons read at the VBlank | 120, now |
|---|---|---|---|
| zone 1 act 1, ARM9 x4 | 29.3 (21.4-37.1) | 18.8 | **13.6** (5.7-21.4) |
| zone 3 act 1, x4 | 29.3 | 18.8 | **13.6** |
| zone 8 act 2, x4 | 29.3 | 18.8 | **14.6** |
| boss of zone 5, x4 | 29.3 | 18.8 | **16.7** |
| the same four, x2 | 29.3 | 18.8 | 15.7, 15.7, 16.7, 18.8 |
| the same four, x1 | 28.2, 28.2, 28.2, 29.3 | 18.8, 18.8, 26.1, 24.0 | 17.8, 18.8, 26.1, 19.8 |

- The first picture that shows a press is the one in between, so it shows half of the first movement; the real one comes one
  refresh (8.4 ms) later.
- INPUT in `frame.s`: a step does not need all the time up to the picture in between, so it starts as late as the last steps
  allow (the longest one, and 48 lines of margin) and reads the buttons then. A step that suddenly needs more skips its
  picture in between. X, Y and the touch screen are sampled by the ARM7 on its own; the wait does not change when.
- Cost: pictures in between lost in 24 stages, 1200 steps each: the same within 4 steps at x2 and x4. The wait uses 4-12 %
  more host CPU in the JIT. Pace: over 1200 steps, 0-3 VBlanks of 1/120 s more than without the wait, fewer than the original.
- Logic at 120 was not tried. It could take about 4 ms more off the mean (the press waits for half a step, 8.4 ms, and
  would wait 4.2), but speeds, timers, animations and boss patterns all count steps, so every one would have to be rescaled and
  rounding would change the runs. Not worth the original behaviour.

## How it works
- `caves/frame.s`: STEP asks for 120 Hz while the stages' overlay is loaded. PRESENT replaces the wait for the VBlank: half-way
  picture, wait, the game's own VBlank work, real places back, real 3D, wait. If the logic took more than a VBlank the
  half-way picture is skipped. The sound driver's part of the VBlank work runs once per step.
- `caves/stream.s`: during the logic the 3D commands are written down instead of sent (matrices are also sent, the game reads
  them back). Then they are sent twice: first with each matrix and vertex averaged with the last step's (models matched by
  their work area, command by command), then as they are. An axis that turned over 60 degrees is not averaged.
- `caves/places.s`: backgrounds, the per-line table of the parallax, sprites and zone 2's water line. Sprites are matched by
  the object that draws them. Rounding is always to the same side, so what stands still in the level moves with it.
- Nothing is mixed when the camera jumps more than 64 pixels in a step or the screens change places.
- Guards: the main program's codes check the main loop's first word; the stages' ones the overlay's **first** word (see Lessons).

## Measured (WideMelon 120's core on the Mac)
Random buttons, 24 stages (two acts and the boss of each zone), states made by writing the zone and act numbers.

| What | Result |
|---|---|
| All of main RAM after each step's logic, 24 stages, two runs of 1000-1500 steps, with pause and screen swap, ARM9 x4 | equal but for sound, VBlank count, timer records and stack leftovers, until an act is reloaded |
| After losing a life | everything one step later than the original; compared with that shift, equal again (8 cases) |
| ARM9 x1 and x2 at 120 Hz | equal too, same number of steps a second; at x1 many steps without the picture in between |
| Real pictures against the original's, 400 steps per stage, ARM9 x4 | same pixels in 16 stages; in the others only the water flashes below, a few palette animations or loads (1-22 pictures), and the one-step shift after losing a life (2 stages) |
| Different pictures a second while moving | 1.9-2.0 per step on the screen where Sonic runs; less when a background moves under 1 pixel a step |
| 3D parts in half-way pictures, distance to the middle | median 0.01 pixel |
| Codes on, 60 Hz only | RAM equal (sound and water leftovers in two of four runs) |
| 40 s of random buttons, 24 stages, interpreter and JIT | no freeze |
| Power-on, menus, act, pause, back to the map, act again, L+R+START+SELECT | works; 60 Hz in menus |
| Sound, 20 s | same length and loudness curve (correlation 0.91-0.98) |

The original flashes the wrong palette above the water about ten times a second with ARM9 x2; these codes do not (LATER in
`frame.s`).

## Not checked
- Any real device, and how it feels.
- Ends of acts, results, defeating a boss, Blaze's story, the final battle, time attack menus.
- Wireless: meant to stay at 60 by a condition that was never run.
- In 3D scenes a camera that turns over 60 degrees in one step can give one odd half-way picture.

## Memory map (USA)
| Address | What it is |
|---|---|
| 0x02000B24 | main loop: tasks 0x02037C60, sprites to OAM 0x02036A0C(engine), swap 0x02000C30, wait 0x02000C48, VBlank work 0x0203005C |
| 0x02087CB8 / 0x02087CC4 | loop flags (0x400 << engine: per-line table on; 0x1000 << engine: new table) / copy for the VBlank handler |
| [0x02072C78 + 4 * engine] | screen: background places +0, BG2/BG3 affine +0x28/+0x38, OAM +0x8A8, sprite pool +0x10A8, its lists +0x14A8 |
| 0x02087CDC + 0x14 * engine | per-line table: register +0, two buffers +4, bytes per line +0xC, index +0x10 |
| 0x02032D2C, 0x02032480, 0x0206B244, 0x0206AA38 | draw a sprite (r0 = animator: engine +0, x +4, y +6) |
| 0x0206B768 | draw an object's sprite (world place minus camera) |
| 0x02025268 / 0x02025364 | send 3D commands / a display list. 0x020315E0: draw a model |
| 0x0236AAD8 + 0x64 * engine | camera x +4, y +8 (8 bits of fraction). +0xC8 flags: 0x200 the screens change places |
| [0x0236AC18] | zone 2's water: state +4, line +8, one byte per engine |
| 0x022C457C / 0x022C457D | zone / act (2 = boss) of the next stage |
| 0x023B0000-0x023DA800 | these codes and their buffers; free from 0x0236ACA0 up to the ARM7 program and from 0x023A6F24 to 0x023E0000 |

## Lessons
1. The menus' overlay is shorter than the stages': the end of the stages' code stays in memory. A guard there is true in
   the menus too. Check the overlay's first word.
2. With a fast ARM9, blocks of `stm` to a full geometry FIFO overflow the emulator's queue and commands are lost (broken 3D
   at x4, perfect at x2). Look at GXSTAT before each block.
3. The VBlank work changes the loop's flags, and the loop then overwrites them with the handler's copy: update both when it
   runs twice.
4. Test at every ARM9 speed: x2 alone looked perfect. Count pictures at x1 too, not only equal memory.
