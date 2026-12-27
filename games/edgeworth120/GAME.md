# Ace Attorney Investigations: Miles Edgeworth (USA) at 120 pictures a second (WideMelon 120)

Game ID `C32E 04086E38`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/`: never edit it by hand.

## Current status
- 2026-12-27: the codes grew a repair: during a shake of the screen the picture behind was half a step off in its exact place. If a list
  made before this date is on a device (md5 a9735df0...), it has that fault (a few pixels, only while the screen shakes). The list with the repair: 19b5ac3d....
- 2026-12-26: the game keeps its 60 steps a second and shows a picture half way between each two: 120 pictures a second in walks, slides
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
- Labels and pages whose drawing is the same but its pieces slide: each piece on its own way.
- What the game draws with its 3D list (figures, shadows, portraits, windows) and its list of sprites, **object by object**:
  each call that asks for an object is noted with who it is (the drawing's file, or the animation) and its place, and paired
  with the call of the last step. A figure whose drawing changes while it walks still moves in one piece.
- Scroll of all the layers, the edges of the two windows that go with them, the mix of two layers.
- The picture behind (layer 3) is written by the game when the next step has begun; its task is asked one refresh earlier, or
  a shake of the screen would tear it from the rest. The shake's own task takes two random numbers a step, and it may run before the
  picture behind (then that one uses the place of the new step) or after it (then the old one): it depends on which task found
  which free slot. `back()` in caves/frame.c looks at the order, and when the shake comes first it runs it, and puts everything back.
- Pages of the lower screen written at that same moment: their next place cannot be known half way, so they take their own two
  halves, now and in the next refresh. They arrive 8 ms after the original's. `same` counts those pictures as missing. The same goes for the mix of two layers when a
  button or a portrait of the 2D layers fades: its strength is half a step behind.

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

All with the final codes, against the original, for 4 to 5 seconds of buttons in each scene.

| What | Result |
|---|---|
| Scenes opened | 139 of 139 by `scenes.py`. **131 compared**; the other 8, all of episode 5, stop by themselves when forced, in the original too |
| Memory of the game, step by step (`logic.py`) | 131 scenes, 39,278 steps, 0 unequal |
| Every picture of the original, exact (`samestep.py`) | upper screen 25,403 of 25,442, lower 25,422 of 25,442 (99.8 and 99.9 %). Looked at in the six scenes with most (33 of the 59): fades half a step behind, the first steps of a shake just after a load, a few pixels of a drawing |
| Things that move alike, displaced alike (`sweep.py`) | 130 scenes with nothing apart (up to 5 single things in the count). t3_11: pieces that the game keeps hidden at x = 288 |
| Freezes, seconds stuck at 60, lost steps (`sweep.py`) | none in 131 (t4_16 is a still picture) |
| Strokes of the stylus, 20 s (`logic.py --drag`) in 14 places: maps, talks, examination, organizer, logic, save, title | 12 with 0 unequal steps of memory. Title: the same 109 unequal as the original at another speed. Save: a load that ends one step apart, as in the original at x1, and closes. Both also have old values of the stack in pieces of the 3D list that are not in use |
| "Flashes" in long random plays, buttons and strokes, one by one (`flashes.py`) | 0 bad half ways. See below |
| Menus: organizer, logic, save, title and list of episodes; confrontation, choices, evidence received, close examination | the same checks: nothing apart in what is seen, and all exact but for slides (half a step late) and the logic screen's random particles |
| Walking, new pictures a second, upper screen | original 59; codes 92 to 96, the same at ARM9 x4, x2 and x1. Running: 116 |
| From the button to the picture (t2_07) | original 50.0 ms, codes 33.3 |
| OpenGL renderer | a walk and a shake: median difference 0.00 %, no GL errors |
| Power-on with codes at ARM9 automatic, x4 and x1; codes turned on 20 s later; soft reset; display at 60 Hz | fine; at 60 Hz it is the original |
| Emulator's widescreen | the game is not drawn for it, with or without codes: leave it off |

### Flashes of the long random plays
The bench counts a picture unlike both its neighbours while these are alike. All of them are the game's own shakes. With the same
buttons by steps and the same random numbers, five minutes of a2_11 (or 30 to 60 s of strokes):

| Run | Original | Original, ARM9 x2 | Codes | of them half way | Codes without the half ways |
|---|---|---|---|---|---|
| a2_11 buttons, seed 5 | 3 | 3 | 6 | 0 | 3 |
| a2_11 buttons, seed 6 | 69 | 69 | 84 | 0 | 69 |
| a2_11 buttons, seed 7 | 6 | 6 | 7 | 0 | 6 |
| t2_07 strokes, seed 5 | 45 | 45 | 49 | 0 | 46 |
| t3_13 strokes, seed 11 | 16 | 16 | 25 | 0 | 16 |
| a1_08 strokes, seed 11 | 23 | 23 | 31 | 0 | 23 |

So the extra ones are how they are counted: with a half way at each side the neighbours are more alike. As the bench plays it (`--free`: shakes
at random) the original itself gives 50 and then 60, or 67 and then 11, with the same seed: the count alone says nothing.

## Not checked
- **The device**: heat, sound and touch on the Retroid. Nothing here says that it works there.
- The story from start to end, and saving and loading a real game (the save screen opens and moves right).
- The insides of each confrontation and deduction: one confrontation, one rebuttal's menus and one examination were run, not all.
- Eight scenes of episode 5 (#0, 13, 17, 18, 20, 23, 27, 43): forced, they stop while opening, with no codes, because the story before them
  did not happen. t5_37 aborts at 0x0201FF24 after 130 s of random buttons **in the original too**, at the same second.
- Scenes after their first fifteen seconds or so.

## Memory map
| Address | What it is |
|---|---|
| 0x0201D048, 0x0201D130 | a step; the loop that runs inside the waits of scripts and loads (through 0x0201D2A4(n)) |
| 0x0211F514 / 0x0211F534 | steps taken / 0: the VBlank interrupt may run the loads that wait (0x0201CC58) |
| 0x02020B0C, 0x020214E4 | read the buttons; the stylus |
| 0x02019410 | after the VBlank: sprites, palettes, the 24 tasks at 0x0211FBE4 (scrolls). The 16 at 0x0211F8D8 run in the step |
| 0x02035C3C, 0x0202C6EC | two of those 16 (24 bytes each: +0 alive, +20 function; they run in order): a shake of the screen; the picture behind |
| 0x0222470C | the shake: x, y, -, -, steps left. Numbers taken at 0x0201A598 |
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
7. The bench gives buttons by refresh. When the code grew past 4 KB it took one more VBlank to load, the buttons fell in another step
   and `same` lost 11 pictures of 89 with nothing wrong. Before blaming the codes, use `notes/samestep.py`: buttons by the game's steps.
8. A crash under random buttons in a forced scene: run the original with the same seed first.
9. A check that names its columns wrong hides a fault. `samestep.py` had the two screens swapped, so the pictures of the upper screen lost in
   shakes were taken for pages of the lower one, already explained. Look at one missing picture of each kind before giving it a cause.
10. A shake of the screen has to be tested on purpose: take a state just before one, and another where its task sits after the
   picture behind's (d_shake and t3_13 with strokes here). The first repair was right in one and wrong in the other, and only the flashes told.
11. `wm.M(..., refresh=2)` is the emulator's "force 120": the original runs double with it. Power-on is tested with 0, automatic.
