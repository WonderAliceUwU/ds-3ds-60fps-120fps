# New Super Mario Bros. (USA): widescreen levels (WideMelon 120)

State: every kind of level, looked at by program on a computer; not played. `codes.txt` is **generated** by `../nsmb120/notes/build_wide.py` from `../nsmb120/caves/wide.s`:
never edit it by hand. It rewrites no word of the 120 codes and goes after them, or alone at 60.

## How it works
WideMelon draws the sides if the game writes to `0x04FFFA84` (WideMelon's `docs/refresh-120hz.md`). In a level shown on the
upper screen, W_STEP notes how much room there is and W_LAYERS asks for it once a step, if the place is wide enough. An Action Replay line can't: the ARM7 does those writes.

| What | How |
|---|---|
| Layers | The game keeps 128 pixels to the left and at least 337 to the right of its camera in the maps. 43 and 299 are used, or 86 and 342 at the ends of a level. The loader is as it was |
| Sprites | The six functions that put them on a screen left out those past 256: now 44 pixels further at each side |
| What an object draws | 0x0209AD1C asks if it is off the screen, only to draw: W_OUT widens that box |
| 3D | The emulator's wider view fits the layers. In places that stay 4:3 it would still show at the sides: W_BARS covers them with two black rectangles |
| Ends of the level | W_LAYERS: what is drawn has a camera of its own, the game's held so that the sides stop at the ends too. Up to 43 pixels away from the game's at the ends, the same anywhere else. Layers, sprites and 3D follow it, the two layers behind at their own pace. The game never sees it. A place narrower than 342 pixels stays 4:3, and one that goes round (every 256 pixels: the sides would repeat the middle) |
| Layers moved line by line | The game's tables for each line are moved with the drawn camera, and sent from memory when they change |
| Far backgrounds | Their pictures are 512 pixels wide, and a few do not join with themselves. They are shifted so that the picture starts at the left end of the level at column 0, as in the original |
| Water, lava, poison | A surface 446 pixels long that began at the left edge of the original screen: W_FLUID starts it at the left edge of the wide one |
| Counters | W_COINS and W_TIME: coins at the left end, time at the right one, where the picture is wide |
| Words at the end of a level | W_SIGN: they wait farther out, in proportion; they waited 136 pixels to the left, where the wide picture shows them |
| Wipes | The shapes are 3D and already reach the sides. The curtains of pipes were 288 pixels: W_CURTAIN makes them 360 |

Waking up, sleeping and going away use the game's camera and are not touched: an object is made 48 pixels past the right
edge (304, and the wide picture ends at 299), so it comes in from outside; it goes to sleep 80 pixels past the edges.

## Memory
Code at 0x023FA000, data at 0x023FBF00: main memory that belongs to the ARM7 and that it never asks for. The ARM9 may not touch
it (region 2 of its protection, 128 KB from 0x023E0000), so GATE (0x02002DF0, 0x02002FF0) makes that region 64 KB.
The patched words from 0x02098000 on are in the program of the levels; the map and the menus load theirs over it, so
those codes check first that the original word is there. Without that the game stops on leaving a level.

| Address | What |
|---|---|
| 0x020CAF20 | camera x of the level (20.12), 0x10 a player; +4 and -4 the layers behind |
| 0x020CAE1C | the same in whole pixels, for the logic |
| 0x020CAE60, 0x020CAE64 | left and right end of the place, 8 a player |
| 0x02085AB4 | camera x used only to draw sprites |
| 0x02085BF4 | where the four layers go, x; y at 0x02085BE4 |
| 0x02014A3C | the way in, W_STEP: a literal of 0x02014A30, which the main loop and LATER of the 120 codes both call |
| 0x020A3710 | draws the counters, once a picture; W_BARS goes in there |
| 0x02013BC0 | every shape of a wipe passes here, from the game and from the 120 codes; r1 kind (8, 9 curtains), r2 size |
| 0x02088F48 | the wipes: +0x5AC how open, +0x5BE state, +0x5C0 kind |
| 0x02165BF0 | draws a fluid's surface: 224 points, 2 pixels apart, from [object + 0x440] |

A hook in the main loop itself (0x02004F1C) is not enough: with the 120 codes most steps go through LATER instead. The
camera's own function runs once a step, not once a picture: what is added to the 3D there is missing in every other picture.

## Coverage
177 places opened by program, about 10 s each at most, no level played through: 118 wide, 37 that stay 4:3 for being narrow
or going round, 21 played on the lower screen, which keeps its width, and 1.6.1, which goes back to the map at once.

## Checks (`../nsmb120/notes/wide_bench.py`, places from `wide_places.py`)
- Memory at every step, same buttons, 300 steps in each of the 177 places at 60 against the original: the player at the same
  place in all, 61 without one word unequal; in the rest, only words written while drawing (matrices, the outline, points of
  curves, animation of effects). An earlier run of 500 steps gave the same; 4.9.1 lost one step there, for drawing more.
- With the 120 codes, 1200 steps: equal in 0.0.0, 0.5.0, 2.6.0, 3.5.0 and 5.1.0; in 0.7.2 one step, that the
  original has too when compared with itself (`--self 2`); in 6.1.1 0x02089180, 0x2B000 away: the drawn camera in a matrix.
- 24 pictures in a row at 120 in the 177 places: no side that comes and goes, none lit in a place that is 4:3.
- Shaking, walking, jumping and turning back in 16 places of all kinds, groups that disagree with / without the wide picture:
  0.3.0 14/14, 1.6.0 6/5, 7.4.0 15/9 (with a fifth more sprites in view), 3.5.0 0/1, and 0/0 in the other twelve. They are of the
  same kind: one pixel, in one picture.
- Wipes with and without the 120 codes: death, start, goal, door and pipe; and the ten kinds forced by program.
- The lower screen, touched, is equal pixel by pixel in 12 places, and the player stays at the same place: the drawn camera
  does not reach it.
- 120 new pictures a second at x4, x2 and x1, but where the original does not reach 60 either (3.5.0, 4.3.0, 5.1.1: twice the
  original's).

## Figures that come into view inside the picture
Right for 17 s and left for 12 s in the wide places: 34 in the right strip and 6 in the left one over 151,000 pixels of
way. Ten are the small flag of the goal, as in the original. The rest are mostly small fish of a generator and a few enemies
about 30 pixels inside. When objects are made was not touched, so that the game is as hard as it was.

## What stays
- The cut in the far hills of 1-1 is in the original's art: it is 256 pixels apart and the original shows it elsewhere.
- In 4.7.2 and 6.7.1 the end of the picture may show in the last 27 to 43 pixels at the right. 6.7.1 has an empty strip at its left.
- Places that are 4:3 turn from wide to black sides at once.

## Not checked
- Levels played from start to end, and on a device.
- The reserve item (it could not be set by program), and coming back out of a pipe that goes up.
- Places that change their ends while one plays.
- The right end of about 30 places, behind walls that the program does not pass.
