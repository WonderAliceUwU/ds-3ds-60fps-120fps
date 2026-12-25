# New Super Mario Bros. (USA) at 120 pictures a second (WideMelon 120)

Game ID `A2DE 77DAD131`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-24: 1594 codes. The whole one-player game asks for 120 Hz: title, menus, world map, levels, their lower
  screen, wipes and minigames. What moves across the screen has a real place half way, and now also the **poses** of
  everything made of 3D (the player, many enemies, the map's figures). Before, the player's body changed 60 times a second
  while standing almost still on the screen: the likely reason why 120 was hard to notice in a level.
- Fixed on 2026-12-24: the picture with the camera far away on the map; and the big coins' turn on the lower screen when
  one is picked up, which did not start with the version of 2026-12-23 (`947db66`). Also a faint shape, 8 ms too early,
  when a level opens.
  Measured on the Mac in WideMelon 120's core only: **not tried on a device**.
- Buttons answer in 16.5 ms on average instead of the original's 41.6 (X and Y 24.9): see "Answer to the buttons".
- The game itself is untouched: 60 steps a second, as the original. The same buttons give the same game, step by step.
- Still at 60, and why: see "What stays at 60".
- Without the register, or with the emulator set to 60 Hz, the game is the original.

## What stays at 60
| What | Why |
|---|---|
| Fades to black or white | the hardware has 16 levels and a fade takes 32 steps: there is nothing between two of them |
| Minigames: the two with 3D on both screens | the screens take turns, one real picture each per step and a copy of it in the next: they run at 60 Hz, as the original |
| Minigames: the 3D parts (the dealer in the card games, the balls in one) | drawn once a step in their own code; the rest of those games is at 120 |
| The star that opens and closes in the minigames' menus | two windows that change line by line, from a table of their own (sent at 0x02066EB8, twice 192 values a picture); it needs its own code and the two gaps for code are full (16 bytes left) |
| Poses of 2D sprites, animated tiles, glows, shape of small effects | drawings one after another: there is nothing between two of them |
| Loading, and a still screen | nothing moves |
| Mario vs. Luigi and wireless minigames | left out on purpose: they stay as the original, by a condition that was never run |

## Why this way
The original already runs one step and draws one picture per VBlank (59.8 a second). Two ways to 120:
1. Logic at 120 with everything rescaled: gravity, speeds, enemies, timers and random numbers are all per step, so jumps
   and levels would stop matching the original.
2. **Chosen**: logic at 60 and one more picture, half way between the last step and this one.

Drawing half way usually costs delay. Here it does not, because at 120 Hz a step has two VBlanks:

| | VBlank S | S+1 | S+2 |
|---|---|---|---|
| work | logic, draw half way | draw the real state | next step |
| screen | | half way | the real state |

Each picture of the original appears no later in the 120 version.

## Answer to the buttons
Milliseconds from a press to the start of the first picture that shows it: mean and range of 8 moments of the press, 2.1
ms apart (`host_checks.py buttons`). Right and A (jump) in 1-1, 2-4, 4-1 and 8-1, right on the map; Y while walking.

| | Original | First 120 version | Now |
|---|---|---|---|
| Right, A in levels, ARM9 x4 and x2 | 41.6 (34-49) | 24.9 (18-32) | **16.5 (9-24)** |
| X, Y | 41.6 | 24.9 | 24.9 |
| Map, x4 / x2 | 41.6 | 24.9 / 24.9 | **16.5** / 24.9 |
| Levels at x1 | 41.6 | 24.9 | 16.5, or 24.9 in busy ones |
| Map, x1 (no picture in between) | 41.6 | 33.2 | 33.2 |
| Codes on without 120 Hz | 41.6 | 41.6 | 41.6 |

No press was answered later than in the original.
- The picture in between is the first to show the press: 16.7 ms less.
- `caves/frame.s`, LATER: the game read the buttons right after the VBlank, and the emulator renews them 71 lines later, at
  the start of the next picture. The step now waits for that and is still on time for the same VBlank: 8.4 ms less. It only
  waits when the last steps left room for it (99 % of the steps
  at x4 and x2, except the map at x2); after a step that was late for it, not for 4 seconds.
- X and Y are looked at by the ARM7, every 4 ms, so at the start of a picture they are still the old ones. Making its alarm
  (period at 0x03808524, in the ARM7's memory) 0.25 ms while at 120 Hz, and reading at line 10, gave them 16.5 ms as well.
  It is not done: `tools/codes.py check` only takes codes for main RAM.

### The logic itself at 120?
Not with the same game. What it could still gain is 4.2 ms on average (buttons read every 8.4 ms instead of 16.7).
- Speeds change once a step by whole numbers. A jump from a standstill starts at 14720 (1/4096 pixel a step) and loses 256,
  1024 or 1408 a step: 67.41 pixels high. The same numbers in half steps give 66.48. Jumps, gaps and enemies would differ.
- Timers, animations and random numbers count steps, in 131 overlays with 2.7 MB of code; each would need its own change.

## How it works
- `caves/frame.s`, RENDER replaces the call to the main loop's drawing phase, which runs the draw function of every object
  in a list. It is run twice. What an object changes in itself while it draws is saved and put back after the first time.
- `caves/interp.s` averages where the game's drawing meets a few common functions, not object by object: 6 functions that
  add sprites, 2 that draw a model, the camera, the layers' offsets and the tables that move a layer line by line. A
  record of the last step is kept by (object, how many it has drawn). Platforms and the like send their faces themselves:
  their place is averaged before they draw (ACTOR).
- Two sprites are the same one if they have the same cells: first the same number, then the nearest one of that object, as
  what an object draws can change in number between two steps.
- Poses (`caves/anim.s`): the game's animations have a frame in 1/4096 and data that may be read between two of them. The
  half picture is drawn with the frame, and the share when two are mixed, half way between the last two steps.
- Lower screen: its layers are sent by the wait's own routine; `caves/lower.s` sends them half way before.
- Wipes with a shape (into and out of levels, pipes, doors): the game draws the shape once a step, before the rest; at 120
  Hz it is drawn half way first (SHAPE3D) and as it is afterwards (SHAPED).
- Minigames (`caves/minigames.s`, `caves/sprites.s`): they have their own main loop, which draws into copies of the sprites
  and of the layers' places. After each step the copies are changed for ones half way, shown for one VBlank, and put back.
  Sprites have no owner there: they are matched by picture and shape, the nearest one of the last step, and turned or
  scaled ones get the mean of both turns.
- 120 Hz is asked for in every step, because a saved state does not hold it.
- What moved too far (a warp), is new, or changed kind is drawn as it is.
- Layers and sprites only move by whole pixels, so the camera in between is up to half a pixel away from the middle.
  Models follow the same rule (HALF): what stands still in the world goes with the camera, what moves with it goes half
  way on the screen. Without it, anything the camera follows shakes by a pixel.
- If the step has no time left for two drawings before the VBlank, the one in between is left out.
- If an object draws outside the drawing phase (a new one, in its first step), the one in between is left out too.

## Measured (WideMelon 120's core on the Mac)
"Equal" = all of RAM at the top of the main loop, at every step, with the same random buttons, except sound buffers, the
draw list, buffers of what is sent to the screen, a field of some objects that the game never sets (+0x264), and this
patch. 147 places (149 for the memory: two more states of levels): the 96 first areas the level loader accepts
for 8 worlds x 12, 42 further areas (bosses' rooms, underground and bonus rooms), the 6 power-up states and 3
levels with the mega mushroom.

The codes of 2026-12-24 were checked in 12 places (1-1, 1-2, 1-4, 2-4, 2-8, 3-7, 4-1, 5-9, 7-3, 8-1, 8-2, 8-11) and on the map:

| What | Result |
|---|---|
| All of RAM at every step, buttons only, 11 s, one seed each at x4, x2 and x1 (39 runs) | 33 equal. 5 have 1 or 2 steps with a wrong division **of the original** (it disagrees with itself at the other speeds; the codes give the right one). 1 (8-11, x1): the last 5 steps, while something loads |
| Pictures of the original found in the 120 run, pixel by pixel, 1.8 s | 1118 of 1127 in the 12 places (8 of the 9 others in 5-9, one in eight pictures) before the last two small changes; 1-1, 8-1 and World 5's map after them: 297 of 297 |
| Random buttons and touches for 40 s, three seeds from 1-1, 8-2, World 5's map, the title and the minigames' menu | no freeze, same longest stop, never at 60 for long; what `random` calls flashes was looked at: a turning coin that shines, clouds of the demo |
| Loading a level ("World x-y") | up to 0.2 s shorter than in the original, as in the versions before: a step of it takes one and a half 1/60 and no longer waits for two |

The rows below on memory are of the codes of 2026-12-23. Those from "Real pictures" down are of the version before the menus and
minigames; repeated with the current one in 12 places at x4: 346 of 348 real pictures the same, at most 5 strange pixels.

| What | Result |
|---|---|
| ARM9 x4, 149 places, 3 s | equal but for 7 steps, all right after a division read too early (lesson 1): 26673 steps |
| ARM9 x2, the same | equal but for 4 steps, all right after a division read too early (lesson 1): 26674 steps |
| ARM9 x1, the same | equal: 26723 steps |
| Codes on without 120 Hz, x4 | equal but for 7 steps, all right after a division read too early (lesson 1): 26820 steps |
| The original at x4 against itself at x2 | 11 steps differ, for the same reason: 26460 steps |
| Real pictures against the original's, 147 places, half a second each | x4: 4245 of 4263 the same, pixel by pixel; x2: 4214. In the others some animated tiles and coins (up to 872 pixels) show their next shade one picture (8.4 ms) later than the rest: the logic writes them to the screen directly, and now runs after the picture has begun |
| The same going through a pipe and a door, pause | the same, but for 4 such pictures of 414 |
| Pictures in between: pixels unlike anything near them in both neighbours | at most 14 of 49152 |
| ... still parts that change in the picture in between | none to speak of, except the drifting mist of three areas of world 7 and 8, whose dots shift by a pixel |
| Steps with a picture in between, at x2 | 99-100 % everywhere |
| The same at x1 | 98-100 % in 126 of 145 places; 12 levels and 7 other areas 25-96 %; the map 0 % |
| Random buttons for 120 s, four starts, x1, x2 and x4: deaths, map, entering levels | no freeze: 6508-6816 steps against 6501-6809, same longest stop (1.37 s or less), sound 48003 samples a second against 48006 |

Menus and minigames (18 one-player minigames, 4 s each with the stylus; menus, options, map, title's demo, 8-20 s each):

| What | Result |
|---|---|
| Steps, original / 120 | the same in every minigame: 238 / 238; in menus the same or 1 apart |
| 2D state of every picture of the original (registers, sprites, palettes) also in the 120 run | all in the minigames (with the touch given one step later at 120: see below); in the rest all, but 1 or 2 in 480-1200 in options, title and demo at x4; all at x2 where tried |
| RAM in minigames at steps 60, 140 and 200, without sound buffers | equal, but for the sprites being shown and one pointer in one game |
| Pictures of the original in the minigames, pixel by pixel, 2 s, both screens | 120 of 120 in the 16 games at 120 Hz |
| Every sprite and layer against both neighbours, in every picture between | in the middle; what jumps goes with the next picture |
| Steps lasting other than two VBlanks, minigames at x4, x2, x1 | 0, 2 and 3 of about 3800 |
| A touch, against the original | seen one step (16.6 ms) earlier, and let go one step earlier: it lasts and counts the same |
| Wipes with a shape, real pictures | 81 of 81 steps the same (out of a level by a pipe and by a fall); the shape in between is between both |
| Random keys and touches for 60 s, 7 starts (one from power-on), x1, x2, x4 | no freeze, steps within 0.7 % of the original's, same longest stop, sound 48006-48016 samples a second |

Different pictures a second, ARM9 x2:

| Scene | Original | 120 |
|---|---|---|
| Title, file select and options (x4), lower screen while moving through them | 6-13 | 9-22 |
| Minigames (x4), the busiest screen of each | 7-60 | 10-119; eight of them over 85 |
| Pause menu sliding in | 60 | 120 |
| World map, still / walking | 60 / 60 | 64-88 / 104-120 |
| Level, running / standing | 60 / 60 | 116-120 / 71 |

(Standing still, only what is animated changes, and that is made 60 times a second.)

## How smooth, in numbers (2026-12-24)
Running and jumping for 4 s in 12 levels, each picture against the next (`shake`, and places read from the game's memory):

| What | Before | Now |
|---|---|---|
| Half pictures in which the 3D changes shape, 1-1 / 2-4 / 8-1 | 67 of 225 / 91 of 245 / 108 of 255 | 171 of 224 / 203 of 245 / 198 of 255 (the real ones: 176 of 219 / 218 of 246 / 206 of 254) |
| 3D away from the middle of its path, half of it under | 0.03-0.37 px | 0.01-0.10 px |
| Layers and sprites that disagree with the others | 0 in 11 levels; 23 pairs one pixel apart in 1-4 | the same |
| New pictures a second, World 5's map walking, x4 and x2 | 84 | 113-120 |
| The same, level running | 120 | 120 |

- The world does move in every picture. The camera goes 2-5 whole pixels a step while running (3 at a steady run): 3 is
  shown as 2 and 1, as layers only take whole pixels. So at most half a pixel away from an even move, in both renderers.
- What moves less than a pixel in a picture (walking slowly, a figure that breathes) shows no new picture in some of them.
- OpenGL gives the same: 120 new pictures a second in 1-1 and 2-4, no errors.

`bench120.py logic` shows many unequal steps after touches: a touch is seen one step earlier at 120 Hz. `notes/logic_keys.py`
is the same check without touches.

## Not checked
- Any real device, and how it feels.
- Mario vs. Luigi and download play.
- The minigames' results and records, game over and the credits one by one: they go through the same code.
- The stored item falling: only that it is drawn by the functions that are averaged.
- The whole game from start to end, the ending, Luigi in single player, and bosses fought until they lose.
- Other regions of the game.

## Memory map (USA)
| Address | What it is |
|---|---|
| 0x02004EC8, 0x02004F0C, 0x020058C0 | top of the main loop, swap, wait for the VBlank |
| 0x0204D46C | drawing phase (called at 0x0204D5EC): runs the draw function of every object of a list |
| 0x02010094 | reads the buttons (called at 0x02004F18) |
| 0x0208B668 | steps since power-on |
| 0x0203BD34 | scene (u16): 3 level, 9 world map, 13 "World x-y" |
| 0x0200696C | level loader (scene, versus, world, level; the stack: area, ...) |
| 0x02085A18, 0x02085A14, 0x02085A4C | world, level, area, from 0 |
| 0x02085A7C | player shown on this console |
| 0x0208FB38, 0x0208FB08 | draw list and its current node: next +4, object +8 |
| object | size -0xC, id +0xC (u16), position +0x60, position in the last step +0x70 (vtable 0x02039208 at +0x5C and +0x6C) |
| 0x021B69DC | the player's object. +0x264 is never set: it holds what the stack had (other objects' too) |
| objects 0x13C, 0x142 | camera of a level, of the map: target +0xD0, eye +0xE0 |
| 0x02085BE4 | layers' offsets: y, x, shake |
| 0x020CAC94, 0x020CAD18/34, 0x020CAD20/1C | tables that move layers 1 and 3 line by line: which one, and the two of each |
| 0x0208B32C | item in reserve (3 shell, 4 mini, 5 mega) |
| 0x0208FE90 | main heap |
| 0x02088F48 | fades: how open +0x5AC, what a step adds +0x5B4, state +0x5BE (0: none), kind +0x5C0 and +0x5C2 (0 light, 1 windows, 2 shape) |
| 0x020859B8 | lower screen's layers: x and y (4 words each), which are new; sent by 0x0200578C |
| 0x02023480, 0x020234F8, 0x02023C78 | minigames: main loop, its wait, its VBlank work |
| 0x0208B598, 0x0208B604 | minigames: layers' places, pointers to the copies of both screens' sprites |
| 0x0208B5F8 | minigames: 3D on both screens |
| 0x02019864 | draws a model (r0): +4 the library's object; lists of animations: joints +0x14, materials +0xC |
| an animation | +0 frame, +4 share, +8 data (frames at +4), +0x10 next |
| 0x01FF8000, 0x01FF806C | give a thread its division and root back, keep them (ITCM; not in main RAM) |
| scene object (id 3) +0x150 | the big coins' turn on the lower screen, three words; it starts from the flags at [0x020BEC08] |
| 0x0204DBE8 | the music's beat, which makes enemies hop |

## Widescreen
A folder of its own, [`../nsmb120wide`](../nsmb120wide/GAME.md), from `caves/wide.s` with `notes/build_wide.py`.

## Lessons
1. The game's divisions are not safe from interrupts: if one comes while it waits for the divider and another thread
   divides too, a wrong number is read, for one step. It happens in the original as well. `host_checks.py` counts
   divisions read too early, so such steps can be told apart. In detail: 0x01FF8000 gives the thread its numbers back,
   which starts the division again, and the thread may have already seen it ready. A camera read that way is far away for
   one picture. Now at 120 Hz it waits until they are ready (DIVWAIT), so the codes no longer have these steps.
2. The beat of the music is tied to the sound, not to the steps: two runs of the original differ. Hold it still to compare.
3. Give keys by game step, read at the top of the main loop, or the two runs get them in different steps.
4. An object bigger than what is saved can still change while it draws: the scene (0x6430 bytes) counts at +0x6414, and its
   text that falls into place counts at +0x70. The first version did not keep the second: that text fell twice as fast. A
   comparison with other random keys found it; use several seeds.
5. Check that what stands still in both real pictures does not move in the one between them: it finds shaking that a
   comparison with the neighbours' surroundings lets through.
6. The free block of the heap holds the buffers; it is checked at every step, and without room the game is the original.
7. `notes/host_checks.py` compares memory and pictures. It needs the core's test host with `notes/host_checks.diff`.
8. The count of VBlanks (0x027FFC3C) is kept by the ARM7, a little after the ARM9 wakes up: a step can end before it goes up.
9. A model drawn outside the drawing phase makes the next picture in between be left out: draw the wipe's shape with MODE 0
   and EARLY put back.
10. Matching sprites by nearest place needs few comparisons per sprite: comparing all with all took more than a VBlank.
11. Putting back what a draw function changed is wrong if it also takes away a flag from outside the object: the flag is gone
    and what it started is undone. Look at what draws once, not only at what counts.
12. "Every picture is new" does not mean that what the player looks at is smooth. Look at the pose of the one in the middle.
