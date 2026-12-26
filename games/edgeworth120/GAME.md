# Ace Attorney Investigations: Miles Edgeworth (USA) at 120 pictures a second (WideMelon 120)

Game ID `C32E 04086E38`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/`: never edit it by hand.

## Current status
- @DATE@: the game keeps its 60 steps a second and shows a picture half way between each two: 120 pictures a second in walks, slides
  of menus, portraits, shakes of the screen, cross fades. Measured on the Mac in WideMelon 120's core: **not tried on a device**.
- No main memory is taken: code and data are in the 28 KB of ITCM that the game leaves free.
- With the same buttons all the memory of the game is the same, step by step, as in the original (`notes/logic.py`).
- Without the register, or with the emulator set to 60 Hz, the game is the original.
- A save state made in the emulator with another version of the codes on may not work with this one: use the game's own save.

## Why the game does not take 120 steps a second
The original takes 60 steps and draws 60 pictures. Everything counts **steps**, with nothing like a step length: the scripts'
waits, the letters of the text, the animations' tables (so many steps each drawing), fades, shakes (a random place for each
step), blinks, timers. Places are whole pixels and a walk goes by a table (1, 2, 1, 2 pixels a step; running, 2, 3). With 120
steps each of these, in 139 scenes with their own scripts, would have to be told to wait twice, and the only visible gain, places
half way, is what the picture in between gives already. So: logic at 60, exact, and one more picture.

    VBlank B                    VBlank A                       VBlank B
    | buttons, step N, drawn    | the game sends step N        | caves/frame.c sends the exact step N
    | shows N-1                 | shows N, half way there      | shows N (when the original shows it)

A step that ends late shows its exact picture and nothing half way; it loses no time.

## What moves half way
- What the game draws with its 3D list (figures, shadows, portraits, windows) and its list of sprites, **object by object**:
  each call that asks for an object is noted with who it is (the drawing's file, or the animation) and its place, and paired
  with the call of the last step. A figure whose drawing changes while it walks still moves in one piece.
- Scroll of all the layers, the edges of the two windows that go with them, the mix of two layers.
- The picture behind (layer 3) is written by the game when the next step has begun; its task is asked one refresh earlier, or
  a shake of the screen would tear it from the rest.
- Pages of the lower screen written at that same moment: their next place cannot be known half way, so they take their own two
  halves, now and in the next refresh. They arrive 8 ms after the original's. `same` counts those pictures as missing.

## What stays at the original rate, and why
| What | Why |
|---|---|
| The game's logic, 60 steps | see above |
| Letters of the text, drawings of an animation, blinks | drawings one after another: nothing between two of them |
| Fades to black or white | they go one level of the hardware a step: nothing between two levels |
| Things that grow, shrink, turn or change their transparency as sprites or 3D | only places are taken half way |
| A step of one pixel | whole pixels: a walk (1.5 a step) gives about 90 new pictures a second, a run (2.5) up to 120 |
| Loads, still screens | nothing moves |

## Coverage
Scenes come from the episodes' own tables (records of 60 bytes in overlays 202-206): 139, on 39 maps. `notes/scenes.py` opens
any of them by program.

@COVERAGE@

## Not checked
@NOTCHECKED@

## Memory map
| Address | What it is |
|---|---|
| 0x0201D048, 0x0201D130 | a step; the loop that runs inside the waits of scripts and loads (through 0x0201D2A4(n)) |
| 0x0211F514 / 0x0211F534 | steps taken / 0: the VBlank interrupt may run the loads that wait (0x0201CC58) |
| 0x02020B0C, 0x020214E4 | read the buttons; the stylus |
| 0x02019410 | after the VBlank: sprites, palettes, the 24 tasks at 0x0211FBE4 (scrolls). The 16 at 0x0211F8D8 run in the step |
| 0x0202223C | sends the 3D list (68 bytes a piece from 0x0212F330, count 0x0211F550) and empties it |
| 0x02020220 | builds OAM from a list: 0x02122800 upper, 0x0212382C lower; count at +1032, 16 bytes each from +1068 |
| 0x0202F23C(layer, x, y), 0x0203C1D8 | scroll; mix of layers |
| 0x0201A598 | random numbers; seed 0x0211F51C, fed by the counter of VBlanks 0x027FFC3C (the codes give it one of 60 a second) |
| 0x02128860 | the game being played: +876 episode, +11412 the scene's record (map, size, files, characters, scripts) |
| 0x0211F594 | progress in the list of episodes; 5 opens them all |
| 0x0202A754 | loads a scene; 0x0202A6C0 its map again after the save screen. Maps: 39 rows of 12 bytes at 0x020D9ED8 |
| 0x02225200-0x02227100, 0x0222A500-0x0222AB00 | sound commands and threads' stacks: differ between two runs of the original too (`bench.skip`) |

## Code caves
| Address | Purpose |
|---|---|
| 0x01FF9400-0x02000000 | ITCM never written by the game (all zero in 464 states of every scene): code, then data |
| 0x02000000-0x02000800 | the ROM's secure area, which this game never runs or reads but for 0x02000232 and 0x02000358: loader, and one piece of the code at a time on its way to ITCM, which Action Replay codes cannot reach |

## Lessons for this game
1. The place of an animation in its list (0x021297xx, 232 bytes each) is another one in every step while walking. Used as "who is it",
   shadows moved at 120 and their figures at 60, and no check said so but the distance of the 3D to its straight path
   (99 % under 3.5 pixels; now 0.5). Look at that number, not only at groups that disagree.
2. The mark "already paired" and the mark "it moves" must not be the same one: things then move half way in one step of each two.
3. Half of a cross fade: one weight rounds down and the other up. Both down is a flash of 1/16 in every step.
4. The codes are written again in each VBlank: the loader must not count a piece as done until it has copied it.
5. Random numbers use the VBlank counter: to compare two runs, feed both with the counter of steps (`notes/sweep.py`).
6. Layers written after the picture is sent (line 195 or so) belong to the next step's work: see "What moves half way".
