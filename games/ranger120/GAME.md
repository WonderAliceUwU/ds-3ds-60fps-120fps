# Pokemon Ranger (USA) at 120 pictures a second (WideMelon 120)

Game ID `ARGE 05EE47DF`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-24: 1834 codes. The field, captures, the title, the menus and both screens' sprites and backgrounds show up to 120
  different pictures a second. Measured on the Mac in WideMelon 120's core only: **not tried on a device**.
- Buttons and stylus answer sooner: 15.9 ms on average from the press to the first picture that shows it, against 41.0 in
  the original.
- The game itself is untouched: 60 steps a second. The same buttons and strokes give the same positions and captures.
- Still at 60, because there is nothing between two steps: letters that appear, sprite animation frames, glows, moves of one
  pixel, fades (the console has 16 levels), the opening letter (one pixel every 3 steps), blinking arrows that change place.
- Still at 60, although it could be done: the light that crosses the logo in the travel scene, less than a second. That
  drawing also starts a sound and places sprites, so it cannot simply be drawn twice.
- Left at 60 on purpose: wireless, and the credits (their names move one pixel a step, so there is nothing in between).
- The 3D of the opening letter, the name screen and "save complete" does not move: it only appears and fades.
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
- Only the field and its menus wait: other scenes write fades straight to the registers, and the first lines of a picture
  showed the old one.
- FRAME replaces the call to the drawing. In every scene but wireless, with no scene change pending, it asks for 120 Hz. The
  field and the title (table SCENES) draw half way, swap, wait, draw the real state. The others draw once: only their
  2D is mixed. If the half-way picture took too long, it takes the place of the real one.
- The 3D queue has to be through before the swap. With a full queue at x1 the swap waited past the VBlank, and the step
  lasted one 60 Hz picture more.
- `caves/flat.s`, the 2D of both screens, for every menu and window at once:
  - OAMB replaces the function that builds a screen's list of sprites at the end of each step, and builds a second list with
    each sprite half way. A sprite's parts are compared one by one if they are the same as before; otherwise they move as
    their object. Up to 26 px in a step counts as a movement, up to 48 only if it goes on from the step before. Slides
    start at 9-25 px. What jumps goes over 48, or is a cursor of one class (vtable 0x020E8FEC) that moves by whole rows: 8 or
    16 px of that class are a jump. Rotation and size are mixed too. Backgrounds: up to 64 px, up to 100 if it goes on.
  - EXEC notes the offsets of the backgrounds as the game's VBlank queue sets them. TAIL, at the end of the VBlank
    interrupt, puts the half-way list and offsets over the game's at S+1 and the game's own back at S+2.
  - WAVE: the pages of the browser's upper screen open in two halves with an offset set line by line, read from memory while
    the picture is drawn. It is read from a copy made in the VBlank, or a page would be cut in two.
  - PART: sparks and the pieces of a broken line, half of their last move back.
  - SQUARE, FLIER, GLINT and SHINE, in the title's overlay: clouds and stars, what flies past, the lights that pulse, the
    light that crosses the logo. The title is worked out from a count of steps, so what it draws is kept by place and mixed
    with the step before. TITLEIN puts them in when the overlay is loaded. What is shown before the title (ModeWarning) has
    a copy of the same functions in its own overlay, 0x24B0 bytes lower (TDELTA).
- **Stylus**: the game samples it every VBlank and averages the last samples. At 120 Hz there are twice as many, so every
  second one is used (VBL and PEN hooks): the averages are the original's, three samples of this step and one before.
- `caves/interp.s`: camera, sprites (OBJ) and shadows (BILL) are drawn with the average of the last two steps; the game's
  values go back at once. More than 48 px (camera: 32) in a step is a jump and is not mixed.
  Nor is a scale that was over 4 times as big: the band that opens a capture flashed wide for one picture.
- Average of two whole pixels: the lower whole pixel, for camera and sprites alike. Otherwise the player shakes by 1 px.
- LINE: the last point of the line being drawn is half way to the one before. Loops are counted from other data.
- LOOPS: the yellow ring of a finished loop widens and narrows by 0x2000 a step and fades by 3 levels of 31. In between it has
  the average width and colour. Its points go back after drawing; they are kept in the free end of the list of records.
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
| Capture, 200 steps with lines breaking: mean, busiest half second | 48, 58 | 64, 92 |
| Title, upper screen | 60 | 120 |
| "Touch the lower screen", stars: mean, busiest half second | 40, 60 | 79, 120 |
| Field menu opening; a menu inside it opening: busiest half second | 46; 46-54 | 82; 70-92 |
| The same, upper screen | 18-40 | 34-54 |
| A dialog; the opening letter (nothing moves but letters and glows) | 50; 34 | 50; 34 |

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

Checked again with the 2D part (2026-12-24):

| What | Result |
|---|---|
| Every scene reached so far (title, name, letter, prologue, field, dialogs, the six menus, captures), taps and buttons at random, about 80 runs of 200-900 steps, x1, x2, x4 | equal, but for the cases below |
| A capture won, 900 steps | equal, one picture differs |
| Layers against each other: all that moves alike between two real pictures is equally far in the one in between (sprites, backgrounds; 7 runs, about 1 million sprite positions) | yes; one pixel once, two sprites that have nothing to do with each other |
| Pictures in between that look like neither neighbour (flashes) | none seen in the worst of 10 runs |
| Presses and taps, also in the menus | each counts once: the memory of the game's objects ends the same |
| After a load the pictures in between come back | in 4-10 steps, never stuck at 60 |
| Recompiler against interpreter, same input, 5 runs of about 700 pictures | equal |
| Codes on, 60 Hz only: capture, menu, title | equal |
| Press to picture, field and field menu | 15.9 ms, as before |
| Long random runs with the recompiler | 3 runs of 10 minutes at 120 Hz (108000 steps, field, captures, menus): no freeze |

Last round (2026-12-24): ring, starts of slides, title lights, and scenes opened by program.

| What | Before | Now |
|---|---|---|
| Ring of a finished loop, widening and narrowing | 60 | 120 |
| What is shown before the title (stars, then the title), new pictures a second, busiest half second | 62 | 120 |
| Title's lights: steps in which they change by two or more levels and the picture in between is between both | 0 | 356 of 448 |
| First step of the slides of the field menu | 60 | half way: 2-4 more pictures each time a menu opens |

| Checked | Result |
|---|---|
| 13 scenes of the game's table: 12 run (all but wireless), about 5-10 s each, x1, x2, x4, 50 runs | equal, but for the cases below |
| Capture won, same strokes, 700 steps, x1 and x4 (900 at x2) | equal (one picture at x2). Same memory at the end, but 7 words after a load |
| Layers against each other, 7 runs | none uneven |
| Credits | were broken: no names on the lower screen. Now equal, 1200 steps, x1 and x2 |
| Recompiler against interpreter, 4 runs, 2528 pictures | equal |
| Codes on, 60 Hz only: capture, menu, before the title | equal |
| Press to picture | 15.9 ms, as before |
| Long random runs with the recompiler: capture, field menu, title | 3 runs of 10 minutes at 120 Hz (108000 steps): no freeze; at most 25 steps in a row without a picture in between |

Pictures that differ:
- Before the title, at x2, the original shows a cloud wrong for one picture now and then (not at x4). The patch does not.
- The browser's pages open one step later against the rest than in the original (see WAVE): 3 to 6 pictures each time.
- After a load in the title, the mosaic of the fade is one step off, on a nearly black picture.
- At x1, letters of a dialog can come one step sooner, and a picture in between can take the place of a real one.
- Entering or leaving tall grass, the character's shadow goes one step earlier. In the original the shadow is left alone for one
  picture, because the sprite's drawing decides it and the shadow is drawn first.
- For 3 pictures when a menu opens: the first 24 lines of the upper screen. For one, the box that says a capture is complete.
- One reading of the stylus in the 9000 steps of the forest: 0x78 against 0x7A, so the player ends 8/512 px away and a few
  pictures round differently from there on. It is a race of the original game, a sample that lands while it reads: the
  original itself gives 0x78 at x1 and x2 and 0x7A at x4. The patch always gives what the usual rule gives.

A load ends about one 60 Hz picture later than in the original.

## Not checked
- Any real device, and how it feels.
- Taps in the dictionary (opened by program it has no data, and the original stops there too); from the menu it was not reached.
- Bosses, later areas, field moves, vehicles, wireless; anything beyond about the first 20 minutes.
- **Running out of energy**: captures were lost because the Pokemon escaped; no Pokemon tried here takes energy away.
- Other regions of the game.
- A savestate made with the codes on holds addresses inside the caves: with another version of the codes it can hang.

## Memory map (USA)
| Address | What it is |
|---|---|
| 0x020292A0 | builds a list of sprites: manager 0x0212383C (lower screen), 0x021292B4 (upper). +4 entries, +8 list, +0x408 objects |
| 2D object | drawing [vtable+0x10], next +0x44, x +4, y +8, offsets +0x3E, +0x40 |
| 0x020B6780, 0x020B1174 | run a command of the VBlank queue (0x5F-0x62, 0x7F-0x82 = offsets), end of the VBlank interrupt |
| 0x01FFEC6C, 0x020F4590 | offset of a split background for a line; its 8 records of 0x24 bytes (distance at +0xC) |
| 0x02026864 | draws 128 pieces of 16 bytes: type, wait, size, colour, angle, x, y, move x, move y |
| 0x020FC335, 0x02100B68, 0x020FFBF4 | title (overlay 0): draw, a square, what flies past |
| line object | finished loops: points at +0x1014 (0xC00 each), and at +0x4C14 (20 each) segments, state, width, colour |
| 0x020FFEE4, 0x02100418 | title (overlay 0): a light that pulses, the light that crosses the logo |
| 0x020FA3A1, 0x020FA9E0 | draw of the scene before the title (overlay 1; travel has the same address), of the credits (overlay 8) |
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
5. The buttons that reset the game only count on every second step, in the original too: a check that seems to differ there does not.
6. A scene never opened hides faults: the credits had no text for a whole version. Any scene opens at once by writing its factory
   object to [[0x020F18C8]+0x6C]: a word in 0x021DC0A0-0x021DC108 that holds the factory's vtable (title 0x020E5FF8, field
   0x020E5F84, names 0x020E5F00, letter 0x020E5E04, before the title 0x020E5D88, travel 0x020E5C90, credits 0x020E5C10, save complete
   0x020E5B84, check 0x020E5AFC, dictionary 0x020E5A04, download choice 0x020E5E7C, copyright 0x020E5D08, wireless 0x020E5A88).
7. A test state must be saved without the codes (`clean` in `notes/compare.py`; `notes/host_lib.diff` is the library it needs).
