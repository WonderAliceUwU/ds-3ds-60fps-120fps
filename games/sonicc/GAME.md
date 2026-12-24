# Sonic Chronicles - The Dark Brotherhood at 120 fps

Internal ROM name `SONICCHRON`, game ID `YWSE ACB0DF12` (USA). Codes in `codes.txt`, written by `notes/build.py`
from `caves/*.s`. Target: WideMelon 120 (`docs/refresh-120hz.md` there), not plain melonDS.

## Current status
- **Battles, POW moves, chases, field, menus, dialogs, title and transitions measured against the original** on a
  computer with WideMelon 120's core (2026-12-24). 209 codes, 8 parts. Not checked on the Retroid yet.
- Speeds, touch windows and results are the original's (tables below). Checked with OpenGL and from a cold boot too.
- Everything measured is from the start of the game (first zone and its battles). Later zones: not reached.

### Pictures a second (lower screen, original -> 120 Hz)
| Scene | Original | Now | Note |
|---|---|---|---|
| Field, standing / walking | 30 / 30 | 120 / 101-119 | |
| Battle, choosing a move | 20-45 | 118-120 | characters move between their own frames |
| Attacks and POW moves | 29-60 | about 118 | |
| Chase | 53-59 | 115-117 | |
| Victory screen | 20 | 118-120 | |
| Corner menu opening, curtains between screens | 30-55 | 90-120 | |
| Chao garden | 29-40 | 99-120 | |
| Menu and POW shop backgrounds | 22-25 | 22-25 | slide 1 pixel at a time: nothing half-way to draw |
| Dialog backgrounds | 9-17 | 9-17 | same |
| Intro and tutorial videos | 15-31 | 15-31 | recorded pictures |

Two-dimensional icon animations stay at 60 at most: the library moves them by whole 1/60 frames, each a drawing.
One corner of a later part of the first zone runs at about 70 steps a second: the DS's 3D hardware is full there
(about 72 with only the 120 Hz request); the speed is right.

### Against the original
| What | Result |
|---|---|
| POW tap (Axe Kick), a touch every 33 ms | good from 700 to 933 ms after the circle, to 967 at 120 (one test further); it lasts 0.99 s in both |
| POW drag, grid of starts and lengths | 17 good of the grid in the original, 19 at 60 with a fast ARM9, 19 at 120 (the hand can be taken about 30 ms later, let go a little earlier) |
| Fastball, Whirlwind | every circle lives and starts within 0.03 s; whole move within 0.06 s |
| Battle, same 20 touches | same pictures, 40 ms late after 22 s |
| Chase, same 24 touches | same pictures, 25 ms late after 15 s |
| Menus, curtains, start of a battle, victory | same pictures within 0.1 s of 60 Hz with a fast ARM9 (they load faster than at x1) |
| Fades | 16 levels at 60 a second, as the original (twice as fast before the fix); no level in between exists |
| Victory sequence | 74 counts, as the original (140 before the fix) |
| Walking, 24 routes | ends 0-3 pixels from the original's (one 10, also at 60 with a fast ARM9) |

## Engine
- No frame limiter: the main loop waits one VBlank per step (`OS_WaitVBlankIntr`, Thumb, 0x020D96FC).
- Nearly everything moves by the ms between steps (0x02109B90), so it already runs at any rate.
- ms are whole: the clock runs at 0.957 of real time at 60 and at 120 steps a second, and 0.987 at the original's 30
  in the field. Left alone: it is within the game's own range.
- What did not follow the time, and is fixed here:
  - **Steps counted as time**: 0x02003F6C gives steps / 30 as "seconds" (POW moves); victory (state 12 of
    0x0203C644) the title menu (0x0209B8E4) and the fades to black (0x020C3CFC) count steps.
  - **Collisions in blocks** of 0x4000 (4 pixels): an 8 ms step enters a wall a little and the next is put back:
    1.2 pixels of shaking for ever. A step of 16 ms or more does not.
  - **Animations in whole frames** of about 33 ms (0x0205A21C), and textures that slide the same way (the ground in
    chases, which moved in jerks at 120).
- Not a rate problem but **the game's own bug**: with a fast ARM9 the video player reads the size of the next packet
  before the card has delivered it and hangs (new game, first tutorial: 6 of 6 at x2 and x4, once at x1).
- Chao trading by wireless counts steps too, so the codes ask for 60 Hz while wireless is on. Not tested with two consoles.

## Memory map
| Address | What it is |
|---|---|
| 0x020D96FC | `OS_WaitVBlankIntr` (Thumb) |
| 0x02109B60 | clock: +4 steps, +0x10-1C time factors, +0x30 ms of the step, +0x34 total ms, +0x3C 30 ms frames of the step |
| 0x02003EFC / 0x02003F6C | updates the clock / steps as seconds |
| 0x021AC784 | list of POW circles: node +4 next, +8 item; item +4 status, +8 type (0 tap, 1 drag, 2 smash), +0x44 step time |
| 0x0205A21C | moves one animation: +8 ms left, +0xC speed, +0x10 loops, +0x2C library object (frame, fx32) |
| 0x020CE3E4 / 0x020CF98C | library: joints / texture slide of a frame |
| 0x02034B08 | moves the character: r0 = character (+0x34 position object, +0x140 target), r1 = ms |
| 0x0200CF64 | collision of a step |
| 0x021B6FD0 | PXI callback 10: set while wireless is on |

## Code caves (free memory in use)
| Address | File | Sites |
|---|---|---|
| 0x023DB000-2F | refresh.s: ask for 120 Hz | 0x020D9704 |
| 0x023DB040-5B | video.s: wait for the card in videos | 0x020C7B44 |
| 0x023DB060-0FF | clock.s: REAL steps and their ms | 0x02003F00, 04, 1C, 4C |
| 0x023DB100-15F | steps.s: victory, title menu, fades | 0x0203C790, 0x0203CC80, 0x0209B8E8, 0x020C3D00 |
| 0x023DB160-27F | anim.s: animations between frames | 0x0205A3F8, 0x020CF998, 0x020CF9A4 |
| 0x023DB280-34F | walk.s: steady walking | 0x020348CC, D0 |
| 0x023DBF00-4B | data | |

Above the MAIN arena (which ends at 0x023D6000). The original neither reads nor writes 0x023DB000-0x023DBFFF in 29
scenes: boot, title, intro, dialogs, field, battles, POW moves, chase, POW shop and every menu (watchpoint, 2026-12-24).

## To do
- [ ] Check on the Retroid with WideMelon 120 (player).
- [ ] Later zones, and a "smash" POW move (its hits are one per touch and its time is in ms, but none was reached).
- [ ] The third battle tutorial hung once in the original at x1: the video fix should cover it.

## Lessons for this game
1. A single AR write to 0x04FFFA80 does nothing: melonDS's AR engine writes through the ARM7 bus
   (`AREngine.cpp`, `ARM7Write32`), and the 120 Hz register only exists on the ARM9 side.
2. "Moves by real time" is not enough at 120: look for step counters (scan RAM for words that move by 1 in every
   step), whole-frame animations, and collisions that need a step of some size.
3. Counting new pictures missed the shaking. What found it: how often picture n+2 is nearer to n than n+1 is, walking
   in several directions and *into walls*, and how even the change between pictures is (the chase's ground).
4. The logic keeps the original's step and only the drawing is split: walls behave as before and the end is the same.
5. A menu that seems slow may slide by whole pixels: try shifts of 1 pixel between pictures before looking for code.
