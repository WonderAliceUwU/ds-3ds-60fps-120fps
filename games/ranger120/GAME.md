# Pokemon Ranger (USA) at 120 pictures a second (WideMelon 120)

Game ID `ARGE 05EE47DF`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-23: 911 codes. The field and captures show up to 120 different pictures a second. Measured on the Mac in WideMelon 120's
  core only: **not tried on a device**.
- Buttons and stylus answer sooner: 15.9 ms on average from the press to the first picture that shows it, against 41.0 in
  the original.
- The game itself is untouched: 60 steps a second. The same buttons and strokes give the same positions and captures.
- Still at 60: title, the upper screen (map, styler), menus, text, sprite animation frames, particles, the pieces of a
  broken line, the yellow ring of a finished loop.
- Without the register, or with the emulator set to 60 Hz, the game is the original.

## Why this way
The original runs one step and draws one picture per VBlank, in the field and in captures (the same scene, ModeField).
Logic at 120 would mean rescaling movement, line length, loops, timers and random numbers, and captures would change. So
the logic stays at 60 and one more picture is drawn, half way between the last step and this one:

| | VBlank S | S+1 | S+2 |
|---|---|---|---|
| work | wait for line 2, read the input, logic, draw half way | draw the real state | next step |
| screen | | half way | the real state |

### Time from a press to the picture
To the start of the first picture that shows it, 8 phases of the press, the same at x1, x2 and x4
(`notes/compare.py STATE delay RIGHT`, or `delay 60,60` for the stylus):

| | Mean | Worst |
|---|---|---|
| Original | 41.0 ms | 48.3 ms |
| 120, step right after the VBlank (first version) | 24.3 ms | 31.6 ms |
| **120, step waits for a newer input (now)** | **15.9 ms** | **23.3 ms** |

Measured with a walking key in two places, a tap in the field and the start of a capture line. It counts the emulator's
pictures; what the console's screen and touch panel add is not in it.
- Logic and half-way drawing take 40-120 of the 263 lines up to the next VBlank (up to 150 at x1). So the step can start one
  picture's worth of input later and still be shown at the same VBlank.
- **Part of the logic at 120?** Not with identical results. Each step reads one stylus average, adds one point to the line and
  moves timers, animations and random numbers on by one: at 120 all of these would double. And there is no more than one
  picture (8.3 ms) left to win. Reading late wins that much with the logic untouched.

## How it works
- `caves/frame.s`, STEP replaces the call to the logic and installs the other hooks. After a step that took too long it
  waits for the 60 Hz grid, so loads do not shift the game.
- LATER, in STEP: halts until the first stylus sample of the next picture (line 2), and only then the game reads its input. If
  the last steps took over 150 lines, 60 steps go without waiting. This changes only with the stylus up for 4 steps, because
  the step in which it changes is one picture longer or shorter: inside a stroke, the line would get a different point.
- FRAME replaces the call to the drawing. Only in ModeField, with no scene change pending: asks for 120 Hz, draws half way,
  swaps, waits, draws the real state. If the half-way picture took too long, it takes the place of the real one.
- **Stylus**: the game samples it every VBlank and averages the last samples. At 120 Hz there are twice as many, so every
  second one is used (VBL and PEN hooks): the averages are the original's, three samples of this step and one before.
- `caves/interp.s`: camera, sprites (OBJ) and shadows (BILL) are drawn with the average of the last two steps; the game's
  values go back at once. More than 48 px (camera: 32) in a step is a jump and is not mixed.
  Nor is a scale that was over 4 times as big: the band that opens a capture flashed wide for one picture.
- Average of two whole pixels: the lower whole pixel, for camera and sprites alike. Otherwise the player shakes by 1 px.
- LINE: the last point of the line being drawn is half way to the one before. Loops are counted from other data.
- BGANIM and ADVANCE run once a step: animated tiles, and sprites whose animation moves on when they are drawn. What
  waits for the real picture (tiles, the line's glow) is done by BGLATE and FRAME when there is no time for that one.
- The caves are in the ARM7's part of main memory, behind its program. The ARM9 may not touch it (protection region 2),
  so the way in is a stub over an unused type name, which switches that region off.

## Measured (WideMelon 120's core on the Mac, ARM9 x2 unless said)
Different pictures a second on the lower screen:

| Scene | Original | 120 version |
|---|---|---|
| Walking diagonally | 60 | 120 (59.5 and 119 over longer runs) |
| Walking straight, by place and direction | 56-60 | 77-120, usually 96-111 |
| Capture, drawing the line | 59-60 | 110-120 |
| Capture, Pokemon moving, no line | 54 | 82-95 |
| Capture, 200 steps with lines breaking | 47 | 65 (the pieces stay at 60) |
| Standing still; field menu; a dialog | 9-12; 14; 33 | 9-12; 14; 34 |

Against the original, step by step with the same input and the same clock (`notes/compare.py`). "Equal" = every real picture
has the same pixels on both screens.

| What | Result |
|---|---|
| First capture won, 3 ways of circling, 1000 steps each | equal |
| Two wild Pokemon captured, up to the field again (x1, x2) | equal, but 1-5 pictures of the upper screen while it fades |
| The same two escaped after 2750 steps of broken lines (x2, x4) | equal |
| Capture scribbles, runs of 500-1200 steps | equal |
| Random walking, buttons, taps and scribbles, 3 runs of 9000 steps, x2 | 0, 12 and 119 pictures differ (below) |
| Memory of the game's objects at the end of the captures | 0-8 words differ. The ones looked at belong to drawing |
| Stylus averages, 600 steps, x1, x2, x4 | equal |
| Recompiler (as on a device): field, first capture, wild capture, 800-1500 steps | equal but for a menu that opens and a load (3 and 13 pictures) |
| Things that change for one picture and come back (flicker), 5 runs | none that the original does not have |
| Codes on, 60 Hz only: field and capture, 900 steps each | equal, one picture differs |
| Sound | same loudness over time (correlation 0.994-0.999), no drift |
| Saving, then power-on and Continue with the codes on | works. The file is scrambled with a seed, so it cannot be compared |
| Power-on to the title; soft reset in the field | as the original; goes back to 60 Hz |
| Memory of the caves filled with a pattern, original game: power-on, field, capture | nothing writes there |
| Long random runs with the recompiler | 3 runs of 10 minutes at 120 Hz (108000 steps): no freeze |

Pictures that differ:
- Entering or leaving tall grass, the character's shadow goes one step earlier. In the original the shadow is left alone for one
  picture, because the sprite's drawing decides it and the shadow is drawn first.
- For 3 pictures when a menu opens: the first 24 lines of the upper screen. For one, the box that says a capture is complete.
- One reading of the stylus in the 9000 steps of the forest: 0x78 against 0x7A, so the player ends 8/512 px away and a few
  pictures round differently from there on. It is a race of the original game, a sample that lands while it reads: the
  original itself gives 0x78 at x1 and x2 and 0x7A at x4. The patch always gives what the usual rule gives.

A load ends about one 60 Hz picture later than in the original.

## Not checked
- Any real device, and how it feels.
- Bosses, later areas, field moves, vehicles, wireless; anything beyond about the first 20 minutes.
- **Running out of energy**: captures were lost because the Pokemon escaped; no Pokemon tried here takes energy away.
- Other regions of the game.
- A savestate made with the codes on holds addresses inside the caves: with another version of the codes it can hang.

## Memory map (USA)
| Address | What it is |
|---|---|
| 0x02001238, 0x02001242 | main loop: logic (0x020014C0), drawing (0x02001494) |
| 0x02000304 | wait for the VBlank (Thumb) |
| 0x0210A859 | ModeField's draw (scene vtable +0x1DC) |
| [[0x020F18C8]+0x6C] | not 0 = a scene change is pending |
| [game+0x130]+0x7828 | camera: position +0x64, shake +0x7C |
| sprite object | position +0x4C, scale +0x70, +0x74, angle +0x80, offsets +0x2AA, +0x2AC. A pixel is 0x200 |
| 0x01FF838C, 0x01FFEF2C, 0x01FF8B04 | ITCM: draw a sprite, draw a shadow, move an animation on |
| 0x020218AC, 0x02055D08 | draw a run of the capture line, move animated tiles on |
| 0x020CD4FC, 0x020B1118 | read the stylus, VBlank interrupt |
| 0x0210CB60, 0x020F8954 | stylus samples (5 x 8 bytes), index of the latest |

## Lessons
1. Compare at the same ARM9 clock: at x1 and x2 even the original differs after a load.
2. The VBlank count at 0x027FFC3C is kept by the ARM7 and can come late. The caves count their own.
3. Things that move on while drawing hide in few places (the picture that opens a capture ran at double speed): compare every
   picture, not only the state.
4. Look at every picture that differs in a long run, not at the first ones. An icon one step late, thousands of steps in,
   showed that a half-way picture that replaces the real one skipped the animated tiles.
5. A test state must be saved without the codes (`clean` in `notes/compare.py`; `notes/host_lib.diff` is the library it needs).
