# New Super Mario Bros. (USA) at 120 pictures a second (WideMelon 120)

Game ID `A2DE 77DAD131`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-23: 876 codes, exported as 27 parts of block writes (that form was compared too, in 12 levels). Levels (all worlds, bosses' rooms, every power-up) and the world map draw 120
  different pictures a second while something moves across the screen. Measured on the Mac in WideMelon 120's core only:
  **not tried on a device**.
- The game itself is untouched: 60 steps a second, as the original. The same buttons give the same game, step by step.
- Still at 60: title, file select, menus, minigames, the lower screen, fades, the "World x-y" screen and Mario vs. Luigi;
  and inside a level: characters' poses, animated tiles, the shape of small effects.
- Without the register, or with the emulator set to 60 Hz, the game is the original.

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

In three levels each picture of the original appeared 8.4 to 16.7 ms earlier in the 120 version, never later.

## How it works
- `caves/frame.s`, RENDER replaces the call to the main loop's drawing phase, which runs the draw function of every object
  in a list. It is run twice. What an object changes in itself while it draws is saved and put back after the first time.
- `caves/interp.s` averages where the game's drawing meets a few common functions, not object by object: 6 functions that
  add sprites, 2 that draw a model, the camera, the layers' offsets and the tables that move a layer line by line. A
  record of the last step is kept by (object, how many it has drawn). Platforms and the like send their faces themselves:
  their place is averaged before they draw (ACTOR).
- What moved too far (a warp), is new, or changed kind is drawn as it is.
- Layers and sprites only move by whole pixels, so the camera in between is up to half a pixel away from the middle.
  Models follow the same rule (HALF): what stands still in the world goes with the camera, what moves with it goes half
  way on the screen. Without it, anything the camera follows shakes by a pixel.
- If the step has no time left for two drawings before the VBlank, the one in between is left out.
- If an object draws outside the drawing phase (a new one, in its first step), the one in between is left out too.

## Measured (WideMelon 120's core on the Mac)
"Equal" = all of RAM at the top of the main loop, at every step, with the same random buttons, except sound buffers, the
draw list, buffers of what is sent to the screen, and this patch. 144 places: the 96 first areas the level loader accepts
for 8 worlds x 12, 42 further areas (bosses' rooms, underground and bonus rooms) and the 6 power-up states.

| What | Result |
|---|---|
| ARM9 x4, 144 places, 3 s | equal but for 15 runs, one or two steps each, all of them right after a division read too early (lesson 1): 25900 steps |
| ARM9 x2, the same | equal but for 9 runs, for the same reason: 25920 steps |
| ARM9 x1, 2.5 s | equal, 21600 steps |
| Codes on without 120 Hz, x4, 2 s | equal but for 2 runs, for the same reason: 17280 steps; pictures equal too (12 levels) |
| The original at x4 against itself at x2 | 5 runs of 144 differ, for the same reason (10 with other buttons) |
| Steps with a division read too early | original 8 of 21557, with the codes 12 of 21559 |
| Mega mushroom in three levels, 8 s, x4 and x2 | equal, 2874 steps |
| Real pictures against the original's, 144 places, half a second each | all 4320 the same, pixel by pixel |
| The same with the mega mushroom, going through a pipe and a door, pause, map to level | the same; on the map, waves differ by up to 218 pixels |
| Pictures in between, 3648: pixels unlike anything near them in both neighbours | at most 14 of 49152 |
| ... still parts that change in the picture in between | none to speak of, except the drifting mist of three areas of world 7 and 8, whose dots shift by a pixel |
| Steps with a picture in between, at x2 | 99-100 % everywhere |
| The same at x1 | 98-100 % in 126 of 145 places; 12 levels and 7 other areas 25-96 %; the map 0 % |
| Random buttons for 120 s, five starts, x1, x2 and x4: deaths, map, entering levels | steps within 10 of the original's 6250-6620, same longest stop (1.34 s or less), sound 48003 samples a second against 48006 |
| From power-on: title, file select, map, level | 60 Hz, 60, 120, 120 |

Different pictures a second, ARM9 x2:

| Scene | Original | 120 |
|---|---|---|
| Title and file select | 3-46 (they move little) | the same |
| World map, still / walking | 60 / 60 | 64-88 / 104-120 |
| Level, running / standing | 60 / 60 | 116-120 / 71 |

(Standing still, only what is animated changes, and that is made 60 times a second.)

## Not checked
- Any real device, and how it feels.
- Mario vs. Luigi and download play: they are meant to stay as the original, by a condition that was never run.
- The whole game from start to end, the ending, Luigi in single player, and bosses fought until they lose.
- Other regions of the game.

## Memory map (USA)
| Address | What it is |
|---|---|
| 0x02004EC8, 0x02004F0C, 0x020058C0 | top of the main loop, swap, wait for the VBlank |
| 0x0204D46C | drawing phase (called at 0x0204D5EC): runs the draw function of every object of a list |
| 0x0208B668 | steps since power-on |
| 0x0203BD34 | scene (u16): 3 level, 9 world map, 13 "World x-y" |
| 0x0200696C | level loader (scene, versus, world, level; the stack: area, ...) |
| 0x02085A18, 0x02085A14, 0x02085A4C | world, level, area, from 0 |
| 0x02085A7C | player shown on this console |
| 0x0208FB38, 0x0208FB08 | draw list and its current node: next +4, object +8 |
| object | size -0xC, id +0xC (u16), position +0x60, position in the last step +0x70 (vtable 0x02039208 at +0x5C and +0x6C) |
| 0x021B69DC | the player's object. +0x264 is never set: it holds what the stack had |
| objects 0x13C, 0x142 | camera of a level, of the map: target +0xD0, eye +0xE0 |
| 0x02085BE4 | layers' offsets: y, x, shake |
| 0x020CAC94, 0x020CAD18/34, 0x020CAD20/1C | tables that move layers 1 and 3 line by line: which one, and the two of each |
| 0x0208B32C | item in reserve (3 shell, 4 mini, 5 mega) |
| 0x0208FE90 | main heap |
| 0x02088F48+0x5BE | not 0 during a fade |
| 0x0204DBE8 | the music's beat, which makes enemies hop |

## Lessons
1. The game's divisions are not safe from interrupts: if one comes while it waits for the divider and another thread
   divides too, a wrong number is read, for one step. It happens in the original as well. `host_checks.py` counts
   divisions read too early, so such steps can be told apart.
2. The beat of the music is tied to the sound, not to the steps: two runs of the original differ. Hold it still to compare.
3. Give keys by game step, read at the top of the main loop, or the two runs get them in different steps.
4. An object bigger than what is saved can still change while it draws: the scene's own (0x6430 bytes) counts at +0x6414.
5. Check that what stands still in both real pictures does not move in the one between them: it finds shaking that a
   comparison with the neighbours' surroundings lets through.
6. The free block of the heap holds the buffers; it is checked at every step, and without room the game is the original.
7. `notes/host_checks.py` compares memory and pictures. It needs the core's test host with `notes/host_checks.diff`.
