# Spider-Man 3 (USA) at 120 fps (WideMelon 120)

Game ID `AQ3E C38FB991`, same ROM as `games/sm3/`. Target: WideMelon 120, whose display refreshes at 120 Hz
while the game asks for it (ARM9 register 0x04FFFA80). The codes are **generated**:
`.venv/bin/python games/sm3/notes/build_codes.py 4` writes `codes.txt` from the same commented caves and patch list as
the 60 fps code (`games/sm3/caves/*.s`), with the step factor F = 4. Never edit `codes.txt` by hand.

## Current status
- 2026-12-22: first version (765 codes, 29 parts). Measured on the Mac only: per original step in DeSmuME and in
  real time in WideMelon 120's core. **Not tried on the Retroid.**
- Walking, jumps, web swing, punches, launch, web pull and retrieve, wall jump and the threat meter compared with the
  original. Bosses, projectiles, thrown objects, later missions and minigames were scaled by reading the
  code and have not been played.

## How it works
- `games/sm3/caves/rate.s` runs after each VBlank sync. In gameplay (limiter on, game steps advancing) it writes 2 to
  0x04FFFA80; in videos, menus with the limiter off and loading (no new step in 3 loops) it writes 1. If the
  register then reads 2, an original step is made of 4 game steps; otherwise of 2.
- **Without the register** (any other emulator) it reads 0 and the same codes run at 60, exactly as the 60 fps code.
- One factor: speeds / n, accelerations / n^2, durations in steps x n, counters that count original steps
  advance in one of the n. The halves and quarters that do not divide are carried by the phase, not dropped.
- Everything else (engine, memory map, lessons, bugs also fixed at 60) is in `games/sm3/GAME.md`.

## Real time in WideMelon 120's core (Mac)
`HOST=<widemelon-120 host binary> .venv/bin/python games/sm3120/notes/host_scenes.py` (~25 s) boots the ROM, starts
a game with touches, does the first lessons and runs each scene with the same keys. Original: REFRESH=1, ARM9 x1.
60: REFRESH=1, ARM9 x2. 120: REFRESH=0 (as the game asks), ARM9 x4. In brackets, the worst difference with the original
at any moment in % of its range, after removing a constant delay of up to 0.15 s.

| Scene | Version | Game steps/s | Different images/s | At 120 Hz | Total change |
|---|---|---|---|---|---|
| walk (RIGHT 1.5 s) | original | 30.0 | 30.3 | 0 % | hero x 19716 |
| | 60 | 59.0 | 50.3 | 0 % | hero x 19486 (2.3 %) |
| | 120 | 118.0 | 84.7 | 99 % | hero x 19601 (1.7 %) |
| standing jump (X held) | original | 30.0 | 30.3 | 0 % | height 8036 |
| | 60 | 59.3 | 51.0 | 0 % | height 8012 (6.6 %) |
| | 120 | 118.3 | 82.0 | 99 % | height 8018 (7.1 %) |
| run and short jump | original | 30.0 | 30.2 | 0 % | hero x 21112, height 4620 |
| | 60 | 59.2 | 47.0 | 0 % | hero x 20882 (2.2 %), height 4620 (7.7 %) |
| | 120 | 118.5 | 74.0 | 100 % | hero x 20997 (1.7 %), height 4622 (11.1 %) |
| web swing | original | 30.0 | 32.5 | 0 % | hero x 37742, height 6203 |
| | 60 | 59.2 | 57.0 | 0 % | hero x 37742 (1.8 %), height 6203 (7.1 %) |
| | 120 | 118.5 | 109.5 | 100 % | hero x 37742 (1.8 %), height 6220 (7.3 %) |
| fight (three punches) | original | 29.8 | 25.8 | 0 % | hero x 1998, thug x 2072 |
| | 60 | 58.8 | 28.5 | 0 % | hero x 1998 (12.8 %), thug x 2080 (23.9 %) |
| | 120 | 117.8 | 49.5 | 100 % | hero x 2001 (12.8 %), thug x 2088 (21.9 %) |

- The 120 codes with the register missing give the 60 rows digit for digit in the five scenes.
- Different images are fewer than steps because the scenes include moments when nothing moves, and the hero's own
  model has 30 poses a second (baked in the ROM, as in the original).
- Cold boot with the codes on: 0 % at 120 Hz in the logos, title and menus, 100 % once playing.
- ARM9 clock: the swing and the fight run at 118 and 114 steps/s even at x1, 118 and 117 at x2.

## Per original step in DeSmuME
`games/sm3/notes/build_codes.py 2 --bench`, the same with 4, then `games/sm3120/notes/compare.py` (~30 s). DeSmuME has no
120 Hz: the bench build runs its 4 steps regardless (so there is no `tests/` folder here: the tests are those
of `games/sm3/tests`, converted). `lead` = how many original steps (1/30 s) sooner the patch answers.

| Test | Value | Peak original / 60 / 120 | End original / 60 / 120 | Lead 60 / 120 | Worst difference 60 / 120 |
|---|---|---|---|---|---|
| run_right | x | 12816 / 12816 / 12815 | same | 0 / 0.5 | 0 / 0 % |
| run_jump | x | 17432 / 17432 / 17430 | same | 0 / 0 | 2.6 / 1.4 % |
| jump (tap) | height | 1176 / 1176 / 1177 | 0 | 0 / 0.5 | 9.2 / 9.2 % |
| jump_mid | height | 3632 / 3642 / 3642 | 0 | 0 / 0.5 | 0 / 2.8 % |
| jump_hold | height | 8036 / 8012 / 8018 | 0 | 0 / 0.25 | 3.4 / 2.7 % |
| swing_start | x | 37534 (all) | 37184 (all) | 0 / 0.25 | 1.9 / 1.4 % |
| | height | 6203 / 6585 / 6676 | 0 | 0 / 0.25 | 7.5 / 9.5 % |
| swing_mid | x | 32404 (all) | 32054 (all) | 0 / 0 | 2.2 / 1.6 % |
| wall_jump | y | 8462 / 8577 / 8114 | 7565 (all) | 0 / 0.25 | 10.6 / 7.6 % |
| punch | hero x | 2618 / 2618 / 2620 | 1998 / 1998 / 2001 | 0.5 / 1.25 | 0 / 0.1 % |
| | thug x | 2072 / 2080 / 2089 | 2072 / 2080 / 2088 | 0 / 0.5 | 13.3 / 11.3 % |
| launch | thug x | 2073 / 2122 / 2086 | same | 0.5 / 0.75 | 4.4 / 3.5 % |
| | thug height | 6068 / 6131 / 6027 | 1553 / 2046 / 1875 | 0 / 0.5 | 8.1 / 9.1 % |
| | hero x | 693 (all) | 473 / 381 / 339 | 0.5 / 0.75 | 13.3 / 19.3 % |
| web_pull | thug x | 3120 (all) | 688 / 355 / 1152 | 0 / 0 | 10.7 / 14.9 % |
| web_retrieve | thug x | 2383 / 2320 / 2327 | same | 0 / 1 | 3.9 / 3.3 % |
| threat | meter | 420 (all) | 420 (all) | 1 / 0 | 0 / 0 % |
| dodge | hero x | 1776 / 2466 / 2580 | same | 0.5 / 0.75 | 39 / 45 % (see below) |

- Average of three punches from 15 start distances: hero 1971 / 2010 / 1967, thug 2069 / 1989 / 1975.
- `dodge`: the dodge itself is the same (4 steps, ~840 units). It ends sooner, RIGHT is still held, and the hero
  runs 1 to 1.5 steps more.
- Time counters (`world+0x18`, play time, game clock): 60 per 60 original steps in the three versions.

## Known differences and what was not measured
- Moves answer up to about one original step sooner. Swipes of 5-6 samples that the original missed in the punch
  lesson are recognized.
- After a launch the hero ends about 2 pixels further back; after a web pull the thug stops at another point.
- Not measured: bosses, projectiles, thrown objects, damage to the player, later missions, minigames, multiplayer,
  sound, and any play on the device. Camera shake, zoom ramp, interface fades, health bars and stuns were
  changed by reading the code.

## Lessons
- A window of a byte or a threshold is not the only thing that fails at 120: a contact box extended for
  characters at rest cut a web swing that grazed the ground, only at 120. Test each rate, not only the factor.
- DeSmuME shows errors per step; only the real emulator showed that the register, the menus and the missing
  register work.
