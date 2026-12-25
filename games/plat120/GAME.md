# Pokemon Platinum (USA) at 120 fps (WideMelon 120)

Game ID `CPUE D074D1B3`, same ROM as `games/plat/` (engine, memory map and the 60 fps history are there).
Target: WideMelon 120 (`docs/refresh-120hz.md` in its repo), whose display can refresh at 120 Hz while the game asks for it.
The codes are **generated**: `.venv/bin/python games/plat/notes/build_codes.py 4` writes `codes.txt` from
`games/plat/caves/*.s` with the step factor F = 4. Never edit `codes.txt` by hand. The same script with 2 gives
the 60 fps codes, byte for byte the ones from before it existed (`build_codes.py 2 --check`).

## Current status
- 2026-12-21: first version (572 codes, 21 guarded parts, plus the extra "Fast HP and EXP bars"). **Overworld only**.
  Measured on the Mac in WideMelon 120's core; **not tried on a device**.
- 2026-12-22, second round (728 codes, 26 parts): bicycle, surfing, slopes, weather, Poketch, trainers, large
  cities, fast bars and long sessions measured. Three things were wrong and are fixed:
  - Poketch: its sprites (digits, buttons, icons) were drawn one image in 4. They are drawn every step now, with
    their animation clock at the original rate (`caves/throttle120.s`, pktick).
  - A jump that crosses a change of rate went on 4 times too slowly (stepping ashore after surfing: 1 s instead
    of 0.25, and 3 tiles behind). Same for uneven walks and walks on the spot (`caves/cross120.s`).
  - Large cities ran at half speed with the ARM9 at x2. Now they fall back to the original 30 (`caves/load120.s`).
- 2026-12-22, third round (877 codes, 32 parts), with an advanced save (8 badges). Two more things were wrong:
  - Special moves (walks and jumps along any axis in late places, a small hop, going up and down in the air) ran 4
    times too fast (`caves/wall120.s`). Now all 156 movement actions last and end as in the original
    (`notes/host_actions.py`).
  - One image was lost at the end of every tile where the scene is heavy (5 % slower running in cities with that save,
    even at ARM9 x4): the game reads the data of the same two items from the card, 5 KB, at every tile. They are
    kept in RAM now (`caves/itemcache120.s`). Pastoria, Canalave and Oreburgh hold 120 at x2 too since then.
- 2026-12-24, fourth round: **menus, dialogue, opening, title, transitions and battles** (see "Outside the free
  overworld"). The logic stays at 30 steps a second and three pictures are drawn in between. The overworld is as before.
- 2026-12-24, fifth round, three things found while doing the same for SoulSilver (3718 codes, 128 parts, plus the extra):
  - **Hang** when the codes are switched on in the middle of a game. Reproduced: data abort at 0x02017730, 1 of 168 times, with
    the ARM9 at x1. The VBlank hook was several words at the handler's entry, and codes are written during the VBlank, when the
    handler may be running. It is one aligned word further in now (VBL in `menuhooks.s`): 0 of 168.
  - **A Pokemon's summary** stayed at 30: it writes the swap register itself (0x0209179E) and not through the usual function.
    In between now (SUMMARY in `menuhooks.s`, `SITES`). Its condition page also draws a shape of its own, so there it stays at 30.
  - **Sprites that a menu clears by itself** in the middle of a step: in SoulSilver the old ones stayed on screen. Here the
    situation happens at many changes of menu, but **no visible trace could be reproduced** (42 random runs of 24 s in seven
    screens give the same pictures with and without the fix). The fix (`whose` in `layers.c`) is in as a precaution.
- 2026-12-25, sixth round, brought from SoulSilver (4730 codes, 1 cheat, plus the extra). On a computer only:
  - **The 3D map, characters, camera and effects at 120 in events, behind dialogue and menus** (`caves/fieldscene.c`).
  - **Evolution** at 120 (its two swap requests, in `SITES`).
  - Two old faults found on the way: the **waves of the screen before some battles** showed broken pictures (`lines_again` in `menu.c`),
    and in the odd place of overlay 9 the **pieces that whirl** showed in one picture of four and turned 4 times too fast
    (`whirl` in `fieldscene.c`, its sprite list in `throttle120.s`).
- Without the emulator's register, or with the emulator set to 60 Hz, the game stays exactly like the original
  (same positions and same pixels after booting and walking with the codes on).

## Outside the free overworld (`caves/menu.c`, `layers.c`, `scene3d.c`, `menuhooks.s`)
A step of the original lasts two VBlanks. At 120 Hz it lasts four, and the game hears of every second one, so its
logic, text speed, difficulty and random numbers do not change. When the logic of a step ends, what its end will show is
already known: refreshes 1, 2 and 3 show the last step on its way there (1/4, 2/4, 3/4) and refresh 4 is the game's own.

- **Sprites**: the list about to be sent (0x021C3C08, 0x021C4148) is matched with the one on screen. Long jumps count as
  movement only if they go on, so a cursor that jumps still jumps. Drawings and palettes change with the real picture.
- **Layers**: scroll, turn and scale from BgConfig. Bg_SetOffset writes the register in the middle of the step; it now
  waits for the end, except when an interrupt calls it (those are per-line effects).
- **Battle buttons** sliding in (task 0x0226BA89, line interrupt 0x0226BB95): their block gets the middle values.
- **Fades** (master brightness): the next value is not known, so they go on as they came, never past the ends.
- **Curtain between menus** (line interrupt 0x0200F61D, table at +0xC0 of its block): 8 lines a refresh instead of 32 a step.
- **3D**: only scenes listed in `SITES` (scene3d.c), by who asks for the swap 0x020241BC: battle, the two halves of the
  opening, title, a Pokemon's summary, evolution, the map. The Pokemon sprite manager is copied (0x340 bytes); the live blocks of the particle library are copied
  and exchanged with memory while an in-between picture is drawn, then put back. The real picture is drawn from the
  copies, so it is exact. The title model's bone animation needs the library's interpolation flags (+8 of the JAC, bits
  0-1), set only while drawing.
- **The map** has one drawing function, 0x021D15F4, called from 0x021D13AC (patched through `table120.s`). What it reads and the rest of the
  step changes is only the camera, the characters' flat drawings (4 lists at 0x021C0774) and the effects (field system +0x40): they are kept as drawn,
  exchanged with memory for each picture in between, the game's own function is run again, and they are put back. The places of what moves are put on
  the way from the last step's. A cut of the camera is not crossed. The place with a camera of its own (overlay 9) is drawn as always in events.
- **Lines**: an effect copied line by line by DMA is started again in the refreshes the game does not hear.
- **Any other 3D scene**: drawn as always; its swap waits for refresh 3 so that it changes together with the 2D side.

What stays at 30 because there is nothing half-way, or on purpose: letters appearing, animation frames, 1-pixel moves,
cursor jumps, palette changes, the condition page of a Pokemon's summary, and events in the place of overlay 9. A map where nothing moves gains nothing:
the same picture is drawn again. Hatching, trades and contests: each has scenes and an order of drawing of its own, and no save reaches them.

### Measured (2026-12-24, computer, core and OpenGL)
Same keys at the same times, original at 60 Hz against these codes, both at ARM9 x4.
| Check | Result |
|---|---|
| Steps a second, seven screens | as the original |
| Pictures of the original found exactly in the codes' run | battle turn, title, card, Pokedex, party: all. Whole menu tour (30 s): 313 of 329; opening: a few missing, one frame's drawing against its place; bag 7, first battle seconds: letters caught half drawn, battle background one refresh apart |
| Battle intro, movement per refresh | platforms and trainers 2 px together (8 a step in the original), background 1 px |
| Pictures shown for one refresh by mistake | none in six scenes |
| Random keys, 9 runs of 12 to 30 s (battle, bag, party) | same final picture in 6; the others differ by 10 to 2048 pixels, and only the party one was looked into: it is an animation, which later gives the original's picture |
| OpenGL: battle intro, battle, title | every picture of the original appears, 0.000 % different |
| ARM9 x4, x2, x1 in battle | same end, no late picture |
| Codes on at a fixed 60 Hz, soft reset, cold boot | as the original; back at 120 with 30 steps a second |
| Overworld: walk, run, turns, ledge, lake | as before |
| 156 movement actions, doors, Jubilife, Hearthome, Veilstone, Sunyshore (advanced save) at x4 | as before |
| Random keys, three runs of 4 minutes (advanced save, two battles) | no hang (longest still picture 2.5 s), never stuck at 60, no late picture |

Fifth round, only what the three fixes can touch:
| Check | Result |
|---|---|
| Codes of before against these, 17 scenes (battle, title, opening, menus, overworld), 12809 refreshes | not one picture differs |
| Summary, different pictures in the second a Pokemon moves, original / before / now | 25 / 33 / 59 |
| Summary, 8 s through its pages | 95 of 105 of the original's pictures found exactly, the others differ by 1 to 601 pixels while a page or Pokemon changes; no picture shown by mistake |
| Codes switched on in the middle of the game, 168 times (x4, x2, x1) | goes on every time |
| Random touches, 18 runs of 8 s in nine screens | same number of touches in the same places in all; same end in 15, and the other 3 are the Poketch's wandering drawing and two battles one step apart |
| ARM9 x4, x2, x1, fixed 60 Hz, soft reset, cold boot, delivered form | as in the fourth round |
| OpenGL: summary, battle, title | every picture of the original appears, 0.000 % different |
| Random keys, two runs of 100 s | no hang, never at 60, no late picture |

Seen, not fixed (it was so before too): where a script of the story starts again on every step and holds the player (the
made state "sunyshore", without the story's flags), one step in two is taken for a free one and the game goes at 48 steps a
second instead of 30 (80 before). Not seen with a real save.

### Measured (2026-12-25, computer, ARM9 x4 unless said)
Events: states saved in the original just before the busiest second of an event, 4 s with A. "Before" is the fifth round.
| Check | Result |
|---|---|
| 15 events (trainer, doors, climb, slides, gyms, weather, water, ledge): place at the end | the original's in all, no late picture |
| Different pictures a second, busiest quarter, original / before / now | climb 52 / 120 / 120, trainer 32 / 32 / 100, slides 32 / 36 / 120, bridge 32 / 32 / 120, water gym 32 / 36 / 120, door 32 / 100 / 120 |
| Unevenness of the 3D from picture to picture, median, before / now | trainer 1.22 / 0.02 px, slides 1.53 / 0.01, climb 2.62 / 0.02 |
| Pictures wrong for one refresh, both screens, 4 s from 70 states | four states left, 2 to 12 each: a Pokemon's real shake as it comes out and a walking trainer's 1-pixel bob |
| Waves before a battle | 24 wrong pictures before, 0 now |
| Pieces that whirl in the odd place: turn in a quarter of a second, original / before / now | 1820 / 6918 / 1821 at most; 84 pictures without them / 0 |
| Evolution, whole | 413 of 413 pictures of the original found exactly; 33 one-refresh pictures, all its real shake |
| Double battle (made from a trainer's, party of one so two places are empty, in the original too), start and a turn | 407 of 492 and 304 of 304 found; the same as before this round (sliding background) |
| Free overworld, 5 s in 53 places, against the codes of before | same path in all. Pictures differ only in events, the odd place and, with weather, in one line of the screen where the layer's cut falls |
| Menus and tour, eight runs, against the codes of before | not one picture differs |
| Lines of the 263 of a refresh to draw the map again, x4 / x2 / x1 | up to 97 / 186 / 239; late pictures only at x1 (19 in 5 s in one) |
| Codes switched on in the middle, 180 times (x4, x2, x1) | goes on every time |
| Random keys, 7 runs of 80 s | no hang, never at 60, no late picture |
| OpenGL, seven scenes | up to 120 a second, no errors; nearest picture 0.00 % different in the median (city 0.20 %) |
| Fixed 60 Hz, soft reset, cold boot, battle at x4, x2, x1 | as before |

## How it works
- **Gate** (`caves/gate120.s`): one step per VBlank at 120 Hz when the field map runs, there is no field task and
  register 0x04FFFA80 reads 2. It writes 2 there, 1 everywhere else. FLAG (0x023DF0F0) = 1 while at 120, STEP
  (0x023DF0F3) counts steps.
- **Motion** runs every step, cut in F: walks, uneven walks (bicycle), jumps, camera height, animation clocks.
- **Waits** (NPC pauses, movement delays) keep their original numbers and count only when STEP % F = 0.
- **Everything else** (other tasks, fades, sound fades, weather, map name banner, light changes, effects that
  only count) runs once every F steps with FLAG cleared (`caves/throttle120.s`), so it does what it did, random
  rolls included. Key presses of the steps in between are kept for it.
- **No rounding**: walk distances are multiples of 0x800 and the uneven tables divide exactly by 4; the camera's
  height gives out its remainder in the last of the 4 parts.
- **A walk that crosses a change of rate** (a dialogue starts while a character is half way through a step) is
  converted on the way, in both directions (`caves/field120.s`, walk). Before that, that step took 0.86 s
  instead of 0.27 and held the dialogue back.
- **Jumps, uneven walks, walks on the spot** that cross a change of rate: F steps in one when it goes on at 30,
  one in F when it goes on at 120 (`caves/cross120.s`).
- **Load fallback** (`caves/load120.s`): if 6 of the last 16 steps at 120 overran, the game goes to its original 30
  (right speed) for 2 s and tries again, then 4 s, up to 34 s. Each try lasts about 0.1 s and costs less than that.

## Measured (`notes/host_scenes.py`, same keys at the same times)
Original: 30, ARM9 x1. 60: the 60 fps codes, ARM9 x2. 120: these codes, ARM9 x4. Gap: worst distance to the
original at the same moment, in tiles (a walking step of the original is 0.12, a running one 0.25).

| Scene | Ends (original / 60 / 120) | Stops at, s | Worst gap 60 / 120 | Images a second |
|---|---|---|---|---|
| walk | same tile | 3.79 / 3.81 / 3.81 | 0.12 / 0.09 | 30 / 60 / 120 |
| run | same tile | 4.70 / 4.75 / 4.72 | 0.38 / 0.19 | 30 / 60 / 118 |
| turns (short taps) | same tile | 3.83 / 3.84 / 3.84 | 0.06 / 0.06 | 24 / 52 / 86 |
| ledge | same tile | 1.20 / 0.94 / 1.20 | 1.00 / 0.09 | 30 / 56 / 120 |
| lake (grass) | same tile | 3.98 / 3.98 / 3.99 | 0.12 / 0.12 | 30 / 60 / 120 |
| stairs, walking | same tile | 3.44 / 3.44 / 3.44 | 0.06 / 0.09 | 32 / 60 / 120 |
| stairs, running | same tile | 2.57 / 2.57 / 2.57 | 0.12 / 0.19 | 32 / 60 / 120 |
| bicycle, slow gear | same tile | 3.11 / 3.11 / 3.11 | **7.00** / 0.41 | 32 / 60 / 120 |
| bicycle, fast gear | same tile at 120, not at 60 | 3.28 / 3.28 / 3.28 | **3.50** / 0.62 | 32 / 60 / 120 |
| bicycle down a long slope | same tile | 1.70 / 1.59 / 1.70 | **2.75** / 0.75 | 30 / 60 / 120 |
| mud slope, slow gear (slides back) | same tile | 1.79 / 2.11 / 1.77 | **2.00** / 0.45 | 60 / 60 / 120 |
| mud slope, fast gear | same tile at 120, not at 60 | 1.74 / 1.50 / 1.76 | **2.50** / 0.62 | 60 / 60 / 120 |
| surf | same tile | 1.52 / 1.52 / 1.53 | 0.25 / 0.25 | 42 / 60 / 120 |
| surf to the beach, step ashore | same tile | 2.77 / 2.74 / 2.77 | 0.25 / 0.25 | 32 / 60 / 120 |
| deep snow, blizzard | same tile | 4.76 / 4.76 / 4.76 | 0.06 / 0.06 | 60 / 60 / 120 |
| rain | same tile | 2.19 / 2.21 / 2.21 | 0.12 / 0.06 | 32 / 60 / 120 |
| sandstorm | same tile at 120, not at 60 | 2.44 / 2.17 / 2.44 | 2.00 / 0.19 | 60 / 60 / 120 |
| falling ash, stairs | same tile | 1.37 / 1.40 / 1.41 | 0.19 / 0.14 | 60 / 60 / 120 |
| fog | same tile | 2.02 / 2.04 / 2.04 | 0.12 / 0.06 | 42 / 60 / 120 |

| slide on ice | same tile | 4.91 / 4.91 / 4.91 | 0.12 / 0.19 | 30 / 60 / 120 |
| deep mud: sink, struggle, get out | same tile | 5.78 / 5.78 / 5.78 | 0.06 / 0.12 | 22 / 34 / 66 |
| bicycle, jump off a ramp | same tile | 3.59 / 3.46 / 3.60 | **4.50** / 0.25 | 30 / 58 / 120 |
| bicycle, narrow bridge | same tile | 4.15 / 3.99 / 4.14 | **2.50** / 0.38 | 32 / 60 / 120 |
| very tall grass | same tile | 3.23 / 3.24 / 3.24 | 0.12 / 0.19 | 30 / 60 / 120 |
| waterfall, up and down | same tile | 13.32 / 13.32 / 13.29 | 0.12 / 0.06 | 56 / 60 / 120 |
| rock climb | same tile | 11.08 / 11.08 / 11.07 | **1.50** / 0.25 | 48 / 60 / 120 |
| lifts (gym) | same tile | 2.32 / 2.34 / 2.34 | 0.06 / 0.03 | 30 / 60 / 120 |
| moving gears (gym) | same tile | 2.71 / 2.71 / 2.71 | 1.00 / 1.00 (a height of 1, one step apart) | 32 / 60 / 120 |
| button that moves the water (gym) | same tile | 0.84 / 0.84 / 0.84 | 0.06 / 0.09 | 32 / 52 / 92 |
| arrow floor | still moving at the end | - | **9.06** / 0.12 | 32 / 60 / 120 |
| Sunyshore | same tile | 4.31 / 4.33 / 4.30 | 0.25 / 0.31 | 30 / 60 / 120 |

The bicycle's steps in the original are up to half a tile long, hence its larger gaps at 120. (Weather
layers move in the middle of an image, which is probably why the original counts more than 30.)

Images a second are different images in the busiest half second. Events (`host_scenes.py moves`):

| What | Original | 60 | 120 |
|---|---|---|---|
| Step through a door, made by the game | 0.23 s | 0.51 s | 0.23 s |
| Step out of the house, made by the game | 0.23 s | 0.50 s | 0.24 s |
| Wandering character's step while a sign is read | 0.27 s | not comparable (it moved earlier) | 0.26 s |
| Trainer sees the player: starts to walk | 4.33 s | 4.56 s | 4.34 s |
| The trainer's 2 tiles | 0.50 s | 1.04 s | 0.50 s |

From the "!" to the battle the pictures at 120 are the original's, pixel by pixel, in all the samples from 2 to 13 s.

**Large cities** (7 s running around, overworld share at 120 Hz; positions follow the original unless a character
blocks the way at a different moment):

| City | ARM9 x4 | ARM9 x2 |
|---|---|---|
| Jubilife, Hearthome, Veilstone, Sunyshore, Eterna | 120 | falls back to 30, original speed |
| Pastoria, Canalave, Oreburgh | 120 | 120 |

At x4 a city never fell back in these runs. The emulator's automatic speed is x4 at 120 Hz.
Jubilife, Hearthome, Veilstone and Sunyshore were run with the advanced save too, with the same result at both speeds.
With the fallback, the tries at 120 can leave the player up to 3 tiles away from the original with the same keys.
Characters who wander, 25 s in Oreburgh, Jubilife and Pastoria with the player still: 263 tiles walked in the
original, 389 at 60, 264 at 120. Which way each one goes changes, so they may block the way at other moments.

**Weather**, standing still, against the original: rain, ash and fog are the same pictures; snow and sand differ
in what the moving layers show within one image (the original has the same cut, for 1/60 s, here 1/120).

**Poketch**: the 25 apps in turn, same pictures as the original (one shows a sprite that wanders at random).
Calculator used while walking: same. Stopwatch: stops at the same time
within 1/100 s (while running, its display is up to 0.07 s ahead of the original's, as at 60).

**Fast HP and EXP bars** with these codes, same hit: the bar takes 0.27 s in the original and at 120 without the
extra, 0.13 s with it. EXP bar, 58 pixels: 1.93 s in the original and at 120, two pixels a step instead of one with the extra.

**Long sessions**: three runs of 10 minutes with random keys (walking, running, A, B, menu) at ARM9 x4, from
Twinleaf, Jubilife (by bicycle, soon in a trainer battle and mostly there) and Veilstone: routes, a lake, buildings, menus and battles. No hang, the picture never stood
still for more than 2 s. Not compared with the original.
Three more of 8 minutes with the advanced save, from Hearthome, Victory Road and Sunyshore: buildings, a gym, menus and
battles, no hang (4 s without a change once, indoors against a wall).

Also checked, one-off:
- Random rolls: 18 in 4.7 s of walking, as in the original (37 at 60). Wild encounter: at the same roll number
  (the 28th) in the three versions. The moment can differ: a key change just before or after the end of a tile
  changes the route, and then everything after it.
- Counters in RAM that go up by one per tile: the same totals.
- Idle and moving screenshots: same pixels as the original at almost every sample (water, flowers, NPCs), the
  rest is where between two steps the character is.
- Route from Twinleaf to Route 201 with its banner, event and dialogue; menu; warps; a wild battle up to its
  command menu.
- Power-on boot with the delivered (guarded, packed) form.
- ARM9 speed in small places: x4 full rate, x2 about 110 images a second and the same timing. x1 is not enough.

## Scenes reached without a save
Two of the battery files only reach the first routes. For the rest (`PLACES` in `notes/host_scenes.py`) the game enters a
house in Twinleaf and, while the screen is black, the door's destination is changed in RAM to any map and tile;
gear, bicycle or surfing and the Poketch with all its apps are set the same way. The game loads the map itself, but
the story flags, the party (one Pokemon) and the bag are those of the beginning. All scenes from "stairs" on, the
trainer, the cities, the Poketch and the weather were reached this way.

The scenes from "ice" on (`LATE`) and the names ending in 2 do the same from the advanced save, leaving Victory Road:
real flags, party of 6 and bag, but the player is put there. The special moves were not seen in their own places: each
action was written in the player's object.

## Not checked
- Double battles with four Pokemon, long move animations with several particle systems at once, hatching, contests, the
  Battle Frontier, trades: not reached with these saves. If the particles do not fit in the copy, that step is drawn as always.
- On a device: everything (heat, 120 Hz screen, touch).
- The late places that use the special moves, as the story shows them: the maps load, but their platforms only appear
  during those events. Walking in one of them and the moves themselves were checked. It needs a save from that moment.
- Events of the story other than those of the first routes.
- Fishing, honey trees, Strength, Rock Smash, Fly, getting on the bicycle from the bag: not run.
- The Underground and link play.

## Tests
No `tests/*.json`: the bench (DeSmuME) has no 0x04FFFA80, so there the codes leave the game at 30.
`notes/host_scenes.py` and `notes/host_actions.py` are the tests: they need the host build of WideMelon 120's core and
the battery files.

## Lessons (120)
- An address in an overlay's space belongs to other code when another overlay is loaded. A task of overlay 9 let through by its address alone made a rock
  climb stop half way. Look at the code there too, and compare paths in many places after touching those lists.
- The words of `throttle120.s` must end before 0x023DF6A0 (`cross120.s`): nothing checks it. A longer one was overwritten and events never began.
- A name used in a C file and in `menuhooks.s` clashes silently: the last one wins.
- Looking for pictures that differ from both neighbours while these are alike finds what the count of different pictures hides (it goes up with garbage).
- Two emulator objects alive at once in one process gave false differences: run one after the other.
- A cave that delays a register write must let interrupts through: line effects call the same function.
- Moving a model's position without its bones makes it shake; look for the animation's own interpolation flag first.
- Codes are written during the VBlank: hook an interrupt handler with one aligned word, never at its entry, and try switching the
  codes on at many moments with the ARM9 at x1 too.
- A value extrapolated for a fade must be rounded towards the last one, or it steps back at the next.

## Code caves
| Address | Source | Patched site |
|---|---|---|
| 0x023DF060 / 0x023DF200 | `anim.s`, `anim3d.s` (shared) | as at 60 |
| 0x023DF100, 0x023DF340 | `overlay.s`, `mapprop.s` (shared) | as at 60 |
| 0x023D9000-0x023DCC27 (limit 0x023DED00) | `menu.c`, `layers.c`, `scene3d.c`, `fieldscene.c`, `menuhooks.s` | 0x02017730, 0x0209179E, 0x02000DCE, 0x02000DE0, 0x02000DEE, 0x0201919E, 0x0201C2B8, 0x0201469C, 0x02007768, 0x0201CA74, 0x020241BC |
| 0x023C0000-0x023D8673 | their variables and copies (not written by the codes) | |
| 0x023DF260, 0x023DED00 | `gate120.s`, `load120.s` | 0x02000DC4 |
| 0x023DF6A0 | `cross120.s` | 0x02065C76, 0x02065EA0, 0x02065C98, 0x02066560 |
| 0x023DFD60 | `wall120.s` | 0x020668EC, 0x02067068, 0x02066764, 0x02066368, 0x020663DC |
| 0x023DFEA0 | `itemcache120.s` | 0x020069A8 |
| 0x023DEE00-0x023DEF3F | cache of itemcache120.s (not written by the codes) | |
| 0x023DF400 | `throttle120.s` | 0x0201CDFC, 0x0207154A, 0x02000D8C, 0x02000DFA, 0x02000DFE, 0x02000E0C |
| 0x023DF800 | `field120.s` | 0x020659D2, 0x020662D2, 0x02064704, 0x020645F2, 0x02064A42, 0x02065E1C, 0x02065E30, 0x02065F18, 0x02066534, 0x02066574, 0x02020250, ov5 0x021F51F0, 0x021F634A |
| 0x023DFB00-0x023DFB53 | variables of field120.s and throttle120.s (not written by the codes) | |
| 0x023DFC00 | `table120.s`: patches of overlays 5 and 25 (Poketch, 0x02255636) | |
| 0x023DF0F8-0x023DF0FD | load fallback's state (not written by the codes) | |

The guard word is 0x02000DF4 (0x02000DF8, the one of the 60 fps codes, is patched here).

## To do
- [ ] The player tries it on the Retroid (processor speed on automatic)
- [ ] The "Not checked" list
- [ ] Hatching, trades: add their swap to `SITES` with a save from there
