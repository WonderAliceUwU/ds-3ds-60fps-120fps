# Pokemon Mystery Dungeon - Explorers of Sky (USA) at 120 fps and in widescreen (WideMelon 120)

Internal ROM name `POKEDUN SORA`, game ID `C2SE 51B02F4C`. `codes.txt` here (120 fps) and in `../eos120wide` (widescreen) are
**generated** by `notes/build_codes.py` from `caves/`: never edit them by hand.

## Current status
- 120 fps codes and widescreen codes complete and measured on a computer. Neither has been played on the Retroid yet.
- Next: the player's test on the Retroid; what comes out of it.

## How it works
The original already takes 60 steps a second, so this is **method B**: the 60 steps stay, and a picture half way is added between two.
Why not 120 steps: a dungeon is a game of turns whose walks, waits and animations count whole frames; the scripts of the story do too; and
positions are whole pixels, one per step when walking. There is no speed to halve.

At 120 Hz a step lasts two VBlanks (`caves/frame.c`, `caves/hooks.s`):
- **A**: the game's own handler. It sends step N; sprites, scrolls and the 3D list go half way from N-1 to N.
- **B**: only ours. It writes the exact positions of N. The game's handler does not run, so everything that counts VBlanks stays at 60.
- A step that is late is woken up at B and shown exact, as in the original.

What moves is paired with itself one step before (sprite: same tile, shape and palette; 3D piece: same type and texture). Up to 4 pixels
a step may begin to move; more only if it moved much the same the step before. So nothing slides when it is really somewhere else.
Map scrolls jump back 24 pixels when the map is drawn again: that is taken away before halving.

At 60 Hz (another display, another emulator) the codes do nothing: every picture is the original's.

## Widescreen
`caves/wide.c`, `caves/widehooks.s`. Register 0x04FFFA84 of WideMelon 120, 43 pixels at each side, 342 x 192, on the upper screen only.
- **The screens are swapped** (POWCNT bit 15) in towns, story and dungeons: the scene is drawn by the main engine, on the lower screen in the
  original. Not in logos, title and demos (byte 0x02324FA4), nor in the scenes with background 185 (0x022AB0E2): questions, names and
  others that are touched.
- **Ground maps**: 12 columns of blocks were drawn; now 16. The camera stops 43 pixels before the ends of a map.
- **Dungeon maps**: 45 columns of tiles from 6 before the camera (33 were drawn), and the same for the columns and rows that come in, and for
  the squares marked on the floor. The dark outside the light is made of 3D rectangles from 0 to 256: now from -48 to 304.
- **Sprites** were left out beyond -64 and 256: now -112 and 300.
- **Texts** (background 1) have a map as wide as the screen, which would be seen again at the sides: it is made twice as wide, the second half
  empty, in 2 KB of video memory (0x0600D000) that the game leaves free. Windows are 3D and stay in the middle.
- **Skies, clouds, haze**: pictures of 256 that were put away at the old edge; now at the new one, and a sky of 5 columns goes round.
- **Scenes that go dark or light** with a plain rectangle 256 wide: 352.

A 4:3 display, or no room: the screens are not swapped and the pictures are the original's.

## Coverage
All of it opened by program (`notes/places.py`), with the codes as they go in the cheat list. "Exact" = that picture of the original, pixel
by pixel, is among those of the codes.

| Place | Checks | Result |
|---|---|---|
| Ground maps: 430 levels opened, about 3 s each walking to the four sides | steps, exact pictures, widescreen | 147 have a map of their own: 147 with the original's steps (one, 2 more), wide in all; 12,884 of 12,921 pictures exact (all of them in 142); 23,174 pictures against 12,921 |
| Dungeons: 180 opened, about 5 s each walking, fighting, menu | the same | 177 open: steps equal in 167, 1 to 3 more in 10; wide in all but 173, which is black in the original too. All pictures exact in 105. In the other 72, 10,828 of 15,689; the original with itself at another ARM9 speed gives 3,848 there: fights and dice depend on the exact moment |
| Town, two dungeons, guild (states) | all of RAM at every 60th step, same buttons, 600 steps | equal but for sound and pointers of the stack; fewer differences than the original with itself at another ARM9 speed |
| Town, dungeon, guild, beach, title, menu | `same` | 142 of 142, 153 of 153, 92 of 92; menu 15 of 15; title 50 of 52. Beach 88 of 140, the original with itself at another ARM9 speed 6 of 122 |
| Town, dungeon | `shake` | 727 sprites and layers in the pictures in between, none out of its group |
| Town, dungeon | ARM9 x4, x2, x1; 60 Hz display | the original's steps (1 apart at most); at 60 Hz every picture is the original's |
| Town, dungeon | `gl` | 0.00 % of the pixels differ, no GL error |
| Town running, dungeon menu | `delay` | 33.3 -> 20.8 ms, 83.3 -> 62.5 ms |
| Town, dungeon | `random`, 3 seeds of 25 s each | steps as the original, no flash that the original lacks |
| Town, dungeons, both folders in widescreen | random buttons | 3 runs of 300 s on the final list, 6 of 200-300 s before the weather: no stop, refresh 120 all the time, leaving a dungeon included |
| Power-on to the first questions, codes on; codes turned on in the middle of play | pictures looked at | right |
| Windows, menus, message log, dialogue, fades, bosses, weather in widescreen | OpenGL pictures looked at (`notes/pictures.py`) | right |

## What stays at the original rate, and why
- The game's steps: 60 a second (see "How it works").
- **Walking**, in towns and dungeons: one pixel a step. The DS's layers and sprites have whole pixels and the emulator draws them at 1x, so
  there is no place between two. Running in towns (4 pixels a step) does double. Positions of half a pixel would need a change in the emulator.
- Frames of animation of the sprites, letters that appear one by one, palettes: there is nothing between two.

## Not checked
- The Retroid.
- 283 ground levels that load no map by themselves: the script of the story chooses the background. They use the same engine and maps.
- Dungeons 54, 173, 175 and 176 do not open this way, with the codes off.
- Saving and loading in the game, reset, wireless, minigames one by one.
- Shops, bank, storage and the board of jobs, one by one; the keyboard for names and passwords in the middle of a game.

## Memory map (USA)
| Address | What it is |
|---|---|
| 0x023A7080-0x023E0000 | free: nothing of the game reads or writes there in 3 x 60 s of random buttons (hook) |
| 0x023A8000 / 0x023AA000 | 120 codes / their data (`hz`, `odd`, `mix`, `dirty3`...) |
| 0x023B9000 / 0x023BA000 | widescreen codes / their data |
| 0x020AEF7C | block of the frame: +9 waits for VBlank, +0x20 VBlanks, +0x1C line 0, +0x34 thread queue (0x02079940 wakes it) |
| 0x022E9258, 0x0234C1D8, 0x022BE3CC, 0x022DC5B0 | a step's end in overlays 11 (ground), 29 (dungeon), 0, 34 |
| 0x0201DDFC, 0x0201E5B0, 0x0201E71C, 0x0201E544 | 3D: send, draw the list, swap, begin |
| 0x020AFC80 | 3D list: +0 count, +2 most (128), +0x40 pointer; pieces of 52 bytes: +0 type 0 rectangle, 1 quad, 2 textured quad, 3 sprite |
| 0x0201F1D4 | asks for a piece; by type 0x0201F05C, 0x0201EE.., 0x0201ED88, 0x0201F10C |
| 0x0200B364, 0x0200B66C | scroll of a text background, copy of sprites to OAM |
| [0x02324CC0] | ground: +0x200 camera, +528 map (+2 first, +4 layers, +6 goes round, +8/+12 size in blocks of 3 x 3, +16/+20 most of the camera) |
| 0x02324FA0 | ground's requests: +4 logos/title/demo, +8 level to load, +10 level, +28 what is asked |
| 0x022AB0E2 | background on show (185: questions; 186: views of the story) |
| [0x02353538] | dungeon: + 540 + 106496: camera (+8, +10), redraw (+44) |
| 0x02336F4C, 0x0233711C, 0x023372A4, 0x02337428 | dungeon: whole map, column, row, squares of the floor |
| 0x022ED184, 0x02338AC4 | dungeon: the dark, the weather |

## `bench` in game.json
`skip`: 0x0228AF00-0x0229C000 and 0x022B7300-0x022BC000 are the sound (sequences and buffers, ahead by the 1 or 2 ticks of the start);
0x020AEF28, 0x020AEF90 and 0x023FFC3C are counters of VBlanks and lines. `lead` 1: the codes gain one step until they are in.

## Lessons
- **An overlay is loaded over another from its first word up, in 0.3 s.** The guard of a code has to be below the words it changes, and
  near. Above, the codes write into the new overlay while it comes in: the game stopped on leaving a dungeon, 80 s into a random run.
  `build_codes.py` now refuses such a guard.
- `tools/wm.py` never frees a machine. A sweep in one process took 23 GB; six of them restarted an 8 GB computer twice. One process per place.
- Test from power-on: logos and title use the maps of the ground too, and were swapped.
- In widescreen the software core draws the 3D (windows, texts' frames, the dark) as wide as 342 squeezed: look at 3D in OpenGL only.
- What ends at 256 is seen only in some places: dark, weather, clouds and fades were four different pieces of code.

## Scripts (from the repository's root)
`notes/build_codes.py` (codes; `--check`, `--labels`), `notes/places.py` (open, compare, table), `notes/pictures.py` (wide, OpenGL).
