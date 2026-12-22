# Spider-Man: Friend or Foe at 120 fps (WideMelon 120)

Game ID `YSFP 5C5398FC`, same ROM as `games/fof/`, whose `GAME.md` explains the engine, the design and the
memory map. The codes are **generated**: `.venv/bin/python games/fof/notes/build_codes.py 4` writes
`codes.txt` from the sources of the 60 fps version (`games/fof/caves/*.s`) with F = 4. Never edit it by hand.

## Current status
- 2026-12-22: first version, 739 codes (27 parts with block writes, each guarded). Measured on the Mac only,
  in WideMelon 120's core and in DeSmuME. **Not tried on the Retroid.**
- Checked: walk, jump, wall climb, fall, street fight, partner, character swap, boss level with its bombs,
  camera, pause, menus, a video, the start of 5 Free Play levels, and 60 s of random keys in three levels.
- Not found or not tested: web attacks, minigames, multiplayer, most levels past their start, saving.

## How it works
- The logic still runs 20 times a second, now on one pass in 6 (1 in 3 at 60 fps). Physics, animation,
  camera and rendering run on every pass with its share of the step, so there are no timers to multiply and
  no accelerations to divide: the one factor F sets the length of the tick, P = 3F/2.
- `caves/clock.s` (ARM9 code of the game) writes `0x04FFFA80`: 2 (120 Hz) while the actors have run in the
  last 16 VBlanks, 1 (60 Hz) in menus and videos. The main loop's period follows: 8333 or 16667 us.
- **Without 120 Hz** (the register does not read 2: another emulator, or the refresh locked at 60) every
  VBlank counts as two steps. The same codes then give 60 fps at the right speed.
- **3D in both screens** (city streets, some bosses): the DS has one 3D engine, and the game draws each screen
  on alternate frames. Each screen therefore gets 60 new images a second, not 120 (30 with the 60 fps codes,
  20 in the original). The table counts the images of the console, where one screen or the other changes.
  Levels with 3D in one screen and a map in the other get the full 120.
- ARM9 clock, images that change per second at x1 / x2 / x4: park 97 / 119 / 119, street 70 / 119 / 119.

## Measured: original, 60 and 120, same keys, same time
`notes/host_scenes.py` (WideMelon 120's core on the Mac). 1 unit = 4096; the hero is about 2 tall and
runs 6 units a second. "Worst difference" is the largest distance to the original's hero at the same instant; the
original moves in jumps of 0.3 units, 20 times a second, so 0.3 or so is just its coarser steps. "120@60"
is this version's codes where 120 Hz is not available.

| Scene | Version | Different images/s | At 120 Hz | Distance (units) | Highest | Worst difference |
|---|---|---|---|---|---|---|
| walk | original | 20.3 | 0 % | 8.70 | 0.00 | — |
|  | 60 | 59.3 | 0 % | 8.70 | 0.00 | 0.10 |
|  | 120 | 116.7 | 99 % | 8.70 | 0.00 | 0.15 |
|  | 120@60 | 60.0 | 0 % | 8.70 | 0.00 | 0.10 |
| jump | original | 20.5 | 0 % | 0.00 | 3.30 | — |
|  | 60 | 57.5 | 0 % | 0.00 | 3.30 | 0.28 |
|  | 120 | 110.5 | 99 % | 0.00 | 3.30 | 0.38 |
|  | 120@60 | 57.5 | 0 % | 0.00 | 3.30 | 0.28 |
| climb | original | 20.2 | 0 % | 5.64 | 9.56 | — |
|  | 60 | 59.4 | 0 % | 5.64 | 9.55 | 0.36 |
|  | 120 | 116.8 | 100 % | 5.64 | 9.55 | 0.67 |
|  | 120@60 | 59.4 | 0 % | 5.64 | 9.55 | 0.36 |
| level5 | original | 20.3 | 0 % | 7.41 | 3.30 | — |
|  | 60 | 58.0 | 0 % | 7.41 | 3.30 | 0.50 |
|  | 120 | 114.3 | 99 % | 7.41 | 3.30 | 0.45 |
|  | 120@60 | 59.3 | 0 % | 7.41 | 3.30 | 0.50 |
| city | original | 40.0 | 0 % | 8.84 | 3.30 | — |
|  | 60 | 60.0 | 0 % | 8.84 | 3.27 | 0.70 |
|  | 120 | 119.4 | 100 % | 8.84 | 3.30 | 0.45 |
|  | 120@60 | 60.0 | 0 % | 8.84 | 3.27 | 0.70 |
| fight | original | 40.2 | 0 % | 2.80 | 0.00 | — |
|  | 60 | 60.0 | 0 % | 3.19 | 0.00 | 0.86 |
|  | 120 | 119.3 | 100 % | 3.03 | 0.00 | 0.53 |
|  | 120@60 | 60.0 | 0 % | 3.19 | 0.00 | 0.86 |
| fall | original | 40.0 | 0 % | 8.10 | 0.00 | — |
|  | 60 | 60.0 | 0 % | 7.80 | 0.00 | 1.41 |
|  | 120 | 118.5 | 99 % | 7.77 | 0.00 | 1.23 |
|  | 120@60 | 60.0 | 0 % | 7.80 | 0.00 | 1.41 |

In `fall` the hero drops 18 units a second or more, so 50 ms of phase is about a unit; he comes back to the
platform at the same moment in all of them.

Health lost in `fight` (time and amount; enemies have 40):

| Version | Enemy 1 | Enemy 2 |
|---|---|---|
| original | 1.59 s -10, 1.94 s -10, 2.42 s -20 | 1.04 s -10, 1.44 s -12, 1.94 s -14, 4.45 s -4 |
| 60 | 1.60 s -10, 1.94 s -10, 2.44 s -20 | 1.00 s -10, 1.50 s -12, 2.04 s -14, 4.45 s -4 |
| 120 | 1.60 s -10, 1.96 s -10, 2.46 s -20 | 1.05 s -10, 1.50 s -12, 2.01 s -14 (last blow later than 4.5 s) |

Longer fights drift apart: a blow lands a little further on, and enemies choose something else from there.
In 10 s both enemies fell in every version, one of them after 3.6 s, 4 s and 5.2 s (original, 60, 120).

- Boss bombs: 2458 per step in the original, the same speed at 60 and 120, in even moves of 819 at 120.
- `games/fof/notes/rates.py` (every word of RAM, original against 120) in the park, street, boss and four more
  levels: nothing left at another pace but the display's counters, the caves' data and a pass counter that
  only repeats sounds, in the same proportion.
- DeSmuME (`tests/`, where these codes run at 60): walk, jump and climb OK. `punch_time` is a known FAIL
  (see `games/fof/GAME.md`); `anim` and it were not rerun with F = 4.

## Known differences
- Sliding along a car at an angle was up to 3 % shorter.
- At 120@60 the follow camera stops about 0.2 units closer to its target than at 60.

## To do
- [ ] Try on the Retroid (ARM9 clock x2 or more).
- [ ] Web attacks, minigames and the levels past their start.
