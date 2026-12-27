# SpongeBob SquarePants: The Yellow Avenger (Europe) at 120 pictures a second (WideMelon 120)

Game ID `AS9X 92455D59`. Target: WideMelon 120 (register 0x04FFFA80 asks for 120 Hz). `codes.txt` is **generated** by
`notes/build_codes.py` from `caves/`: never edit it by hand. The 60 fps version (`games/spongebob60`) is the same code for 60 steps, `--60`.

## Current status
- 2026-12-26: **third version: the game itself takes 120 steps a second**, one picture each, nothing made up in between. Tried
  on the Retroid the same day: 120, with four faults (below), mended since and measured on the Mac only. The second version (30 steps, 3 pictures in between) is commit d7e77e0 and ran at 120 there.
- **The codes must be on when the game starts** (the heap is made once): turned on later, the game stays at 60 Hz until it is
  closed and opened. States saved with other codes break. Enter from the game's save.
- Native: 30 steps and 30 pictures a second. Now 120 and 120, in play, menus, texts and story.
- ARM9 on automatic (x4 at 120 Hz). With less the heavy areas run in slow motion: at x2 Kelp Forest 74 to 93 steps, others 113 or more;
  at x1 seven areas between 30 and 87.
- Without the register, or with the emulator at 60 Hz, the game is the original.
- 2026-12-26, later: on the Retroid the game stopped in the load of Rock Bottom, "An error has occurred". The caves took 128 KB of the
  heap and the load needs 129 KB of what the original has. They take 4 KB now (see "Memory for the caves"). Measured on the Mac only.
- 2026-12-26: `games/spongebob60` stopped there too; built from `steps.c` now, 4 KB as well (its `GAME.md`).
- **To mend here (found while making the 60 version): three chances are taken once in each step**, so they come up 4 times too often at
  120: `mov r1, #60` at 0x0203BFDC (electric gongs of the Jumbo Shrimp boss) and at 0x0206720C (a sound in Plankton's lab) want #240;
  `ands r0, r0, #7` at 0x02177DA0 (a light that flickers, overlay 47: guard 0x02177D9C = 0xEBFCAE7C) wants #31. Only while D.hz = 2, as
  `FAST` in `build_codes.py`. Not put in, not measured at 120. Tools: `dice.py`, `odds.py`.
- To do: try the mended codes on the Retroid; the other touch-screen games. Levels 9, 11 and 15 (Muscle Beach, Sulphur Fields) stop in
  the original too: they are not in this game. The beach is one area, "Goo Lagoon and Muscle Beach".
- `frame.c`, `stream.c`, `hooks.s` (pictures in between) are not built by anything now; the last 60 fps codes made so are in commit 67fa3ff.

## Method: 120 steps
Earlier notes said that a faster step could not be faithful. It can: nearly everything uses the time since the last step; what does not
is a short list. The limiter at one VBlank of 1/120, the clock told that a VBlank is 1/120 s, and these (`caves/steps.s`, `steps.c`):

| Hook | What went wrong at 120 | Now |
|---|---|---|
| `VB` 027E16A8, `present` 020B57B8 | the limiter counts VBlanks | one step per refresh, `D.tick` |
| clock 020A2B18, 020A2B8C, 020A2B74, 020A2BAC | time per VBlank | halved, only while D.hz = 2 (conditional codes) |
| `world` 02083C6C | physics (Verlet) made in steps of 1/30: pushes and speed limits depend on it | dt 0x222; worlds made at the other rate are converted (`retime`) |
| `FORCE` 01FFB2A0 | force * dt * dt rounded down twice | once, to the nearest |
| `HOPX`, `HOPY` 0208577C, 02085654 | a jump moves the body one step at once: 13 to 17 % lower | the other three quarters added, if the body as a whole was pushed (`hop`) |
| `turn` 020864AC | turning to a slope and back is one table entry off: walking right went left on a slope | exact |
| `WALK` 0204829C, 0204A678 | indoors 1/60 s for each step: 4 times too fast | half the time of the step |
| `TRAIL`, `UNTRAIL`, `LESS`, `MORE` | counters by steps: ribbons, landing, eyes of Kelp Forest, a boss, an enemy | one step of four (`D.beat`) |
| `LETTERS` 020790C0 | a letter waits 45 ms: two steps of 1/30, six of 1/120, so 67 against 50 ms | its time comes at 30 a second |
| `SUMS` 020C4AE4 | see lesson 10 | waits for the divider |
| `FALL` 02060250 | the picture of falling water, 64 high, moves 495 a step, seen as 17 the other way; a quarter of 495 is seen as 8, so 1.75 times too fast | a quarter of what was seen |
| `MS` 020ABC38 | animations of the scenery count whole milliseconds: 8 where a step takes 8.33 | the time from the clock |
| 0203BFDC, 0206720C, 02177DA0 (overlay 47) | chances taken once in each step, so 4 times too often: electric gongs of the Jumbo Shrimp boss, a sound in Plankton's lab, a light that flickers | a quarter as likely, only while D.hz = 2 |
| `DROP`, `DROPPED` 0209ADC8, 0209AF54 | milking: the place of a sprite is in whole pixels, so drops slower than one a step hung in the air | place kept with its fraction (`drop_to`) |
| `PULL`, `MILK`, `SPLASH` 0209AB84, 0209AC10, 0209AC24, 0209ADD8 | milking: drops, milk and sound by steps | as much as the original, drops once in four steps |

`view.c` (sky and sides of the wide picture), `sprites.c` (bars at the ends) and the darkening square are those of the second version.

## Tests of the third version (2026-12-26, on the Mac)
- Original against codes, same buttons: full jump 2.35 against 2.32, short 1.26 against 1.29, walk 1.35 against 1.36, indoors the same;
  second punch: a window of 4/60 s in both. One jump off a ledge, pressed at one moment, falls short; the original's also does at another.
- 28 areas: all counters by steps listed and compared; animations, enemies and camera the same to 1 or 2 pictures; random calls the same.
- 28 areas, 8 s of random play, all automatic: 118 to 120 steps a second, worst second 114.
- Power-on to play in 6 settings of refresh and ARM9, at 120 in the 5 that allow it. Menus, story, talk, pause, tabs, map, a door.
- Button to picture: 75 to 25 ms. Wide pictures of 6 areas: sky and bars to the ends. OpenGL: no errors, 120 pictures.
- Random play, 7 runs of 15 s: no freezes, never at 60. Pictures out of place: only the game's own white blink of an attack and a camera
  nudge of one pixel at a turn or a jump, that the original has too, of two pixels.

Seen on the Retroid, then mended (states of the player reproduced each on the Mac; `conv.py` puts new codes in a state saved with others):
| Seen | Cause | Check |
|---|---|---|
| waterfall of Jellyfish Fields too fast | `FALL` above | 8 a step of 1/30 against 7.3 (the picture moves in whole pixels) |
| crates of the Restaurant District shake and fly up | `HOPY` looked at one corner at a time: the shaking of a crate at rest passed for a jump and grew | bodies of 28 areas, 6 s without buttons: the same as the original within 0.15 (`bodies.py`) |
| with 5 or more bubbles of health, some stay in the middle of a wide picture | `sprites_wide` moved only x < 60; health goes on to x = 97. The item in the middle went right | 3, 5, 6 of 8 and 8 bubbles (`hp8.py`); indoors the emulator moves the bars whole |
| drops hang when milking jellyfish | `DROP` above | fall 16.8 against 17.0 steps of 1/30; milk 54 against 60 pulling fast, 72 against 75 slowly (`fall.py`, `milkn.py`) |

After them, again: 28 areas of random play (118 to 120, worst second 114), power-on in 6 settings, jumps, no wrong division in 6 areas.

## Second version, and the first 60 fps one: pictures in between
The logic stays at 30 steps and the pictures in between are made from the last two steps:

| refresh | 0 | 1 | 2 | 3 | 4 = 0 |
|---|---|---|---|---|---|
| work | read buttons, logic, send 1/4 | send 2/4 | send 3/4 | send the real one | next step |
| screen | the last real one | 1/4 | 2/4 | 3/4 | the real one, when the original shows it |

- `VB`: the game hears of every second VBlank only.
- `RECORD` keeps all that the game sends to the 3D engine, in pieces, one per model part, each with a key made in `NODE` from the
  scene node and the view (kept in the renderable's free halfword +0x7A). Pieces of two steps are matched by key and order.
- `stream.c` mixes the matrices. Model matrices come multiplied by the camera's, so the camera's change is taken out first.
  Level pieces use the camera matrix itself: theirs is rebuilt from the place of the eye (see lesson 1).
- Particles come as groups of squares in one piece: groups are paired by scale and texture, squares by nearness.
- `sprites.c`: sprites matched by tile, shape and nearness; layer offsets, affine layers, brightness and palette fades.
- Camera cuts (over 25 degrees or 2 units in a step) and first steps after a change have no pictures in between.
- Buttons and stylus: `LATE` waits for line 0, where the emulator renews them, if the first picture in between still fits.

Chances per step (`odds.py`, times that each came up of the chances taken; found while making the 60 fps version):
| | original | before, 120 | now, 120 |
|---|---|---|---|
| gongs, one round of them | 148 of 10104 | 649 of 40356 | 163 of 40356 |
| sound, 55 s of it | 20 of 1662 | 94 of 6640 | 33 of 6640 |
| light | 742 of 5985 in 200 s | 911 of 7200 in 60 s | 375 of 11970 in 100 s |

After it, again: Rock Bottom loads, 31 areas and 4 states of the player (118 to 120 steps, worst second 114), power-on in 6 settings.

## Memory for the caves
The game gives all its RAM to one heap at start. The heap ends 0x1000 bytes sooner (`RES`): code at 0x023DF000 (up to 0xC80 bytes, 0xC68 in
use), data at 0x023DFC80 (`D` in `sb.h`), to 0x023DFFD4. Guard for the other codes: 0x023FFDA0 = 0x023DF000. The 60 fps version has
the same places. Codes cannot write the ITCM and DTCM: `step()` patches those two sites from the table PATCHES.

**The heap is nearly full: every KB counts.** Restaurant District to Rock Bottom leaves 129 KB free in the original, in pieces of 97 KB
at most. With 128 KB taken a request of 7 KB failed and the game showed its card error (0x02091C44, called when 0x020B7990 or 0x020B79B8 get
nothing). An earlier note here said 261 KB at least: wrong, it read the size of the first blocks as the free total.

| Check (state of the player, `goto.py`, `cyc.py`, `heapw.py`) | Result |
|---|---|
| the trip, original / 128 KB taken / 4 KB taken | loads / stops, at 60 and 120 Hz / loads |
| the same door made to lead to the 34 areas of the game, save of the player | all load; least free memory 129 KB, at Rock Bottom |
| ten trips in a row between the two areas, twice | no failures, 160 KB free at least after each |
| 8 s of random play in 31 areas and 4 states of the player | 118 to 120 steps, worst second 114 |
| power-on to play in 6 settings | 120 in the 5 that allow it |

## Memory map
| Address | What it is |
|---|---|
| 0x02000834 | main loop: event 0x13 logic, 0x14 draw, wait and uploads, 0x10 clock and input, through 0x01FFE900 |
| 0x0200083C, 0x02000854 | sites of STEP and LATE |
| 0x020B57B8 | limiter and swap: site of PRESENT. 0x02171164 VBlanks per step (2), 0x0217116C count for the next step |
| [0x02170F14] + 0x14 | VBlank count of the game |
| 0x01FFF158, 0x027E16A8 | VBlank handler and its place in the table (DTCM) |
| 0x01FFF1DC | sends a list to the 3D engine: site of RECORD. Lists of models come through 0x01FFF184 (lr 0x01FFF1D4) |
| 0x020B862C | end of a renderable's constructor (0x020B8590): site of NODE |
| 0x020A56C8, 0x02171168 | draw loop; manager of the command ring |
| 0x020B7AE0 | size of the heap: site of the first code. Header at 0x021847C0: next arena, last, +0x14 size, blocks from +0x18: size with its own word, top bit = in use, 0 = end. Small requests come from arenas of 0x8020 inside it |
| 0x021711CC, 0x021711C8 | textures waiting for the VBlank |
| [0x02173574] | queue of copies for the VBlank: entries at +0xBC, count at +0x18BC |
| [0x02173620], [0x0217361C] | layer registers, main and sub: +0x20 sprite manager, +0x24 owner of a layer |
| layer owner +0x1C | its palette: +0x2C pending, +0x38 level, +0x3C source, +0x44 mode |
| 0x020C3350 | fade: level at +0x18, 0-4096 |
| 0x020C8D04, 0x020C2A6C | writers of the affine and of the other layer registers |
| 0x020A4020 | sides of the view for a camera (r0): normals seen from the camera at +0x120, turned at +0x180, 16 bytes each; site of WIDEN 0x020A4078 |
| 0x01FFF01C | is a sphere outside the view? called for things at 0x020A6920 and for the scenery at 0x020B1BBC |
| 0x020A2AF8, [0x02170F18] | clock of the game: +0x14 steps, +0x18 VBlank count, +0x1C millionths, +0x20 time of the step (0x1000 = 1 s) |
| physics world | +0x0C bodies (next at +0x9C), +0x2C dt, +0x30 1/dt; body +0x10 particles of 32 bytes (x, y, last x, last y), +0x14 count, +0x54 force, +0x94 speed limit |
| player | +0x13C body, +0x130 distance on the path, +0x208 state |
| [sound manager] + 0x20 | steps left of the music's fade (0x02099648), -1 none; loads wait for it (0x0200142C) |
| 0x020C4A90, 0x020C4AFC | give a thread its divider and square root, keep them |
| 0x0204BBB8 | health panel (r0 object, r1 most, r2 now, r3 and [sp] the bar's): 8 bubbles at +0x2C, 10 at +0xAC, 16 bytes each |
| 0x020BC230, 0x020BC20C | put a sprite somewhere (whole pixels at +0x14), ask where it is: only milking (0x0209A7B4) asks |
| 0x0209A698, milking + 0x2C, + 0x64 | a new drop; milk in the jar; the 40 drops |
| water of a fall + 0xA8, + 0xBC | how far its picture went; its speed (0x02060210) |
| 0x020F70C4 | table of levels: name, factory, overlay |
| [0x023AF960] + 0xC, + 0x10 | doors of this area, 0x18 bytes: from, trigger, level id, spawn hash (h * 33 + c), quest, silent |

## Second version (2026-12-25)
| Seen by the player | Cause | Mended in |
|---|---|---|
| a wrong character over SpongeBob for 3 pictures | bones were paired by scale alone | `match_parts`: only with the same model |
| water balls and bubbles as garbage squares | a square goes from one group to another | squares looked for in all the groups alike |
| body in strips when a jump begins | each bone mixed apart, about far points | `body`, `bone`: the first bone turns as a solid, the others follow it |
| black bars beside the sky | the sky is a 2D layer 256 or 512 wide | `sky` asks for 2D sides at 0x04FFFA84 |
| then the bars of the top stayed at 4:3 | the emulator moves them only if the game asks for no sides | `sprites_wide` |
| platforms appear at once inside the wide picture | things are left out by the 4:3 view | `widen` opens the two sides of the view |

Found in the check: letters of an area's name fell as they left (sprites left at y = 192 count as hidden now).
Checks, with the final code: 28 areas opened with a door (`bench/spongebob120/tools/door2.py`), 7 s of random play in each (`areas.py`):
120 Hz all the time, 97 to 119 different pictures a second, 30 steps; what it still flags is fast turning, but for the boss above. The
sky and the bars reach the sides in a wide picture of each of the 28. Original's pictures present: all, in 10 scenes. OpenGL: 0 %
different in 3 scenes, no errors. 3D off its path: 99 % under 0.05 px in 2 scenes. Button to picture: 75 to 29 ms. Power-on from
the list: 120 Hz. With ARM9 at x2 the Jumbo Shrimp boss gives 89 pictures; the cost is that of the first version.

## Tests of the first version (2026-12-24, on the Mac)
The same random play on the original at 60 Hz and the patch at 120, step by step.
- Room, town, menus and 20 more areas, three of them boss fights, reached by making a door lead elsewhere (test only). Final code,
  200 steps each: all real pictures the same as the original's in 18 of 24 scenes. In the other 6 they part after a load or a
  slow step: the game uses the time it took. The original at x2 against itself at x4 parts in those 6 and in 4 more.
- No flashes in those 24. All steps have their 3 pictures in between but 0-5 %, up to 27 % in one stretch of a boss fight.
- One step in a menu's load took one VBlank more than the original.
- Every in-between polygon against the straight path: 99 % within 0.9 px.
- Sprites and layers against their path: about 1 % of the moving ones over a pixel off in menus, at starts and stops.
- Button to picture: 75 ms to 29 ms. Touch: 108 to 87 ms.
- States: saved at 60 and loaded at 120, the other way round, and with the codes off: all go on.
- OpenGL: 578 to 584 different pictures of 587 in three areas, no errors. In two of them the real pictures match the original's
  (median under 0.6 % of the pixels); the third had a load, so the times do not line up.
- WideMelon's own widescreen (core only, 16:9, six areas): the 3D scenery fills the sides and nothing was seen missing. Not looked at
  in the app itself.

## Lessons for this game
1. A matrix with 12 bits of fraction and an origin 200 units away shakes: the rounding of the rotation has to be undone in the
   translation. Rebuild it from the camera's place, never mix the translations. It only showed in slow camera moves.
2. New textures arrive in the VBlank of the real picture. The pictures in between use the pieces of the last step for them.
3. Palette fades enter the copy queue only at the VBlank: read level and source from the layer's owner.
4. A loading thread can hold the main one: never write layer registers without looking at the line first.
5. Identical sprites (letters, eyes) need matching in passes, near ones first.
6. Compare with the original at the same ARM9 speed before calling a difference a fault.
7. The order of the particle groups changes from step to step with the same number of words. Mixing by place gave, now and
   then, one bubble as big as the screen in one picture. Only a second random run showed it: use several seeds.
8. All the models of an area may share one key. A thing begins where a 4x3 matrix is loaded (0x17); without that, the furniture
   turned with SpongeBob's body in the pictures in between.
9. To test an area, change the door from far away: the place it leads to is fixed when the player comes near it. Look at the
   pictures before believing 30 areas were opened: once they were all the same room.
10. **The divider and the ARM9 at x4.** The SDK gives a thread its divider back by writing it again, which starts the division again (34
    cycles of the bus). If the thread was between "it has ended" and reading, it reads too soon at x4: here -1, and for one picture
    SpongeBob and the camera were at the start of the path. Any game with threads may do this with a fast ARM9; `SUMS` mends it.
    Perhaps also the character seen for one picture beside the television. Found by looking for pictures A, B, A (`twitch.py`).
11. A counter that no test reaches is not a step's until its thread is known: 0209964C is the fade of the music, in the sound's thread.
    Slowed as if by steps, it stopped for ever and the load after "New game" hung, only with everything on automatic. Try power-on in
    all the settings after every change, the last one too.
12. A threshold for "this was pushed" must look at the whole body, never at one point of it: points of a body at rest always shake.
13. Look for places kept in whole pixels: search who reads them back to move them. Those that are only written are safe.
14. A pattern that repeats hides its speed: what is seen is the step modulo its size. Divide what is seen, not the number.
15. Test bars with all they can hold, not with what a new game has.
16. Memory taken from a heap is a fault waiting for the fullest load. Take only what is used, measure the free memory in every load by walking
    the blocks, and with a player's save: a visit through a trick door from an emptier area had passed.
17. A chance taken once in each step (`random % 60 == 0`) is as much a counter as `sub r0, r0, #1`, and no search for counters finds it. List
    who asks for random numbers and how many times, original against codes (`dice.py`): calls in every step (4 times as many at 120, twice at 60) = look at the site.
    Overlays too. And try a search on a place where the answer is known: the first search of the overlays found nothing for a wrong mask.
