# New Super Mario Bros. (USA): widescreen levels (WideMelon 120)

State: feasibility, only 1-1. `codes.txt` is **generated** by `../nsmb120/notes/build_wide.py` from `../nsmb120/caves/wide.s`:
never edit it by hand. It rewrites no word of the 120 codes and goes after them, or alone at 60.

## How it works
WideMelon draws the sides if the game writes to `0x04FFFA84` (WideMelon's `docs/refresh-120hz.md`). In a level shown on the
upper screen, with room there, W_STEP writes it once a step. An Action Replay line can't: the ARM7 does those writes.

| What | How |
|---|---|
| Layers | The game keeps 128 pixels to the left and at least 337 to the right of its camera in the maps. 43 and 299 are used, or 86 and 342 at the ends of a level. The loader is as it was |
| Sprites | The six functions that put them on a screen left out those past 256: now 44 pixels further at each side |
| What an object draws | 0x0209AD1C asks if it is off the screen, only to draw: W_OUT widens that box |
| 3D | The emulator's wider view fits the layers; nothing to do |
| Ends of the level | W_LAYERS: what is drawn has a camera of its own, the game's held so that the sides stop at the ends too. Up to 43 pixels away from the game's at the ends, the same anywhere else. Layers, sprites and 3D follow it, the two layers behind at their own pace. The game never sees it. A place narrower than 342 pixels stays 4:3 |

Waking up, sleeping and going away use the game's camera and are not touched: an object is made 48 pixels past the right
edge (304, and the wide picture ends at 299), so it comes in from outside; it goes to sleep 80 pixels past the edges.

## Memory
Code at 0x023FA000, data at 0x023FBF00: main memory that belongs to the ARM7 and that it never asks for. The ARM9 may not touch
it (region 2 of its protection, 128 KB from 0x023E0000), so GATE (0x02002DF0, 0x02002FF0) makes that region 64 KB.
Four of the patched words are in the program of the levels (from 0x02098000 on); the map and the menus load theirs over it, so
those codes check first that the original word is there. Without that the game stops on leaving a level.

| Address | What |
|---|---|
| 0x020CAF20 | camera x of the level (20.12), 0x10 a player; +4 and -4 the layers behind |
| 0x020CAE1C | the same in whole pixels, for the logic |
| 0x020CAE60, 0x020CAE64 | left and right end of the place, 8 a player |
| 0x02085AB4 | camera x used only to draw sprites |
| 0x02085BF4 | where the four layers go, x; y at 0x02085BE4 |

## Checks, in 1-1 (`../nsmb120/notes/wide_bench.py`)
- All of RAM at every step, buttons only, 12 s, against the original, seeds 7, 33, 5 and 12, with the 120 codes and alone at 60: equal
  but for what is drawn and where from. What is left: 0x02089180 in seed 33, 0x2B000 away, a matrix of something drawn; and one
  word for one step in seed 5 at 60, where the original also differs from itself for one step, in other words.
- 120 new pictures a second at x4, x2 and x1.
- Layers, sprites and 3D against each other in the pictures in between: the same result with and without the wide picture,
  at the start, running and at the end (0 groups that disagree, 5 in the longest run, the same 5 without it).
- OpenGL pictures at the start, running and at the end. With no room at the sides, every picture is as in the original.

## Not done yet
- All other levels; places that change their ends (the drawn camera then walks there, not seen yet); levels that go round.
- Counters at the ends of the wide picture. Wipes and fades at the sides.
- At the ends of a level the drawn camera is up to 43 pixels ahead of the game's: something made there could appear up to 38
  pixels inside the picture. To the left, objects are made 32 pixels past the edge: 11 inside. Neither was seen in 1-1.
