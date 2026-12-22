# Spider-Man 3 (USA) at 120 fps (WideMelon 120)

Game ID `AQ3E C38FB991`, same ROM as `games/sm3/`. Target: WideMelon 120, whose display refreshes at 120 Hz
while the game asks for it (ARM9 register 0x04FFFA80). The codes are **generated**:
`.venv/bin/python games/sm3/notes/build_codes.py 4` writes `codes.txt` from the same commented caves and patch list as
the 60 fps code (`games/sm3/caves/*.s`), with the step factor F = 4. Never edit `codes.txt` by hand.

## Current status
- 2026-12-22: 1096 codes, 39 parts. Measured per original step in DeSmuME and in real time in WideMelon 120's core. The player
  tried the version before the web lines on the Retroid: it runs well, only the held web line looked jagged. The
  fix of the line is **not tried on the Retroid yet**.
- Walking, jumps, web swing, punches, launch, web pull and retrieve, wall jump, the threat meter and six boss fights
  compared with the original. The poses of the hero, the enemies and the bosses are blended between two original steps.
- Later missions load and run (16 levels opened), but nobody has played them to the end.

## How it works
- `games/sm3/caves/rate.s` runs after each VBlank sync. In gameplay (limiter on, game steps advancing) it writes 2 to
  0x04FFFA80; in videos, menus with the limiter off and loading (no new step in 3 loops) it writes 1. If the
  register then reads 2, an original step is made of 4 game steps; otherwise of 2.
- **Without the register** (any other emulator) it reads 0 and the same codes run at 60, exactly as the 60 fps code.
- One factor: speeds / n, accelerations / n^2, durations in steps x n, counters that count original steps
  advance in one of the n. The halves and quarters that do not divide are carried by the phase, not dropped.
- Poses: `games/sm3/caves/pose.s`. The characters have one baked pose per original step. A new one is reached in the n
  steps of an original step (1/4, 2/4, 3/4 and whole at 120), so whole steps show the game's own pose at the
  original's time and nothing reads ahead. Loop ends and animation changes are one more pose. A turn of the body
  of more than about 100 degrees in one pose would be held as a cut (the largest seen is 70).
- Everything else (engine, memory map, lessons, bugs also fixed at 60) is in `games/sm3/GAME.md`.

## Real time in WideMelon 120's core (Mac)
`HOST=<widemelon-120 host binary> .venv/bin/python games/sm3120/notes/host_scenes.py` (~25 s) boots the ROM, starts
a game with touches, does the first lessons and runs each scene with the same keys. Original: REFRESH=1, ARM9 x1.
60: REFRESH=1, ARM9 x2. 120: REFRESH=0 (as the game asks), ARM9 x4. In brackets, the worst difference with the original
at any moment in % of its range, after removing a constant delay of up to 0.15 s.

| Scene | Version | Game steps/s | Different images/s | At 120 Hz | Total change |
|---|---|---|---|---|---|
| walk (RIGHT 1.5 s) | original | 30.0 | 30.3 | 0 % | hero x 19716 |
| | 60 | 59.0 | 59.3 | 0 % | hero x 19486 (2.3 %) |
| | 120 | 118.0 | 117.7 | 99 % | hero x 19601 (1.7 %) |
| standing jump (X held) | original | 30.0 | 30.3 | 0 % | height 8036 |
| | 60 | 59.3 | 59.7 | 0 % | height 8012 (6.6 %) |
| | 120 | 118.3 | 118.7 | 99 % | height 8018 (7.1 %) |
| run and short jump | original | 30.0 | 30.2 | 0 % | hero x 21112, height 4620 |
| | 60 | 59.2 | 59.5 | 0 % | hero x 20882 (2.2 %), height 4620 (7.7 %) |
| | 120 | 118.5 | 118.2 | 100 % | hero x 20997 (1.7 %), height 4622 (11.1 %) |
| web swing | original | 30.0 | 32.5 | 0 % | hero x 37742, height 6203 |
| | 60 | 59.2 | 59.5 | 0 % | hero x 37742 (1.8 %), height 6203 (7.1 %) |
| | 120 | 118.5 | 118.8 | 100 % | hero x 37742 (1.8 %), height 6220 (7.3 %) |
| fight (three punches) | original | 29.8 | 25.8 | 0 % | hero x 1998, thug x 2072 |
| | 60 | 58.8 | 28.5 | 0 % | hero x 1998 (12.8 %), thug x 2080 (23.9 %) |
| | 120 | 117.8 | 54.2 | 100 % | hero x 2001 (12.8 %), thug x 2088 (21.9 %) |

- The 120 codes with the register missing give the 60 rows digit for digit in the five scenes.
- Before the poses were blended: 50 / 85 (60 / 120) different images a second in the walk, 51 / 82 in the jump, 47 / 74 in
  the run and jump, 57 / 110 in the swing. The fight has fewer than steps because much of it stands still.
- Cold boot with the codes on: 0 % at 120 Hz in the logos, title and menus, 100 % once playing.
- ARM9 clock: the swing and the fight run at 118 and 114 steps/s even at x1, 118 and 117 at x2. In three boss fights, x1 /
  x2 / x4: 116 / 119 / 119, 84 / 119 / 119 and 114 / 119 / 119, the same with and without the blended poses.

## Poses (DeSmuME)
`.venv/bin/python games/sm3120/notes/poses.py` (~20 s, after the two bench builds), with and without the blend:

| Scene, model | Whole poses identical at their last step 60 / 120 | Steps with a new pose 60 | at 120 |
|---|---|---|---|
| run_right, hero | 73 of 73 / 74 of 74 | 75 -> 148 of 148 | 76 -> 298 of 298 |
| punch, hero | 39 of 39 / 39 of 39 | 42 -> 96 of 97 | 43 -> 177 of 195 |
| punch, thug | 46 of 46 / 46 of 46 | 51 -> 97 of 97 | 51 -> 195 of 195 |
| swing_start, hero | 116 of 116 / 117 of 117 | 118 -> 235 of 235 | 120 -> 475 of 475 |

- Largest turn of a bone in one step of `punch`: 139 degrees in the original, 66 at 60, 35 at 120.
- In WideMelon 120's core, walking and swinging, every 2nd (60) or 4th (120) image is pixel-identical to the one without
  the blend and the others are new.
- Camera, position and animation time already advanced evenly (0-1 uneven steps in five scenes): the held poses were
  the only cause of the jerks.

## Web lines (DeSmuME)
`.venv/bin/python games/sm3120/notes/weblines.py` (~10 s, after the two bench builds): mean change of speed of each end from one
step to the next, in units per original step squared. Equal numbers = as even as the original.

| Test, line | Hand end: original / 60 / 120 | before | Far end: original / 60 / 120 | before |
|---|---|---|---|---|
| swing_start, held | 34 / 34 / 36 | 206 / 472 | 42 / 40 / 40 | 4625 / 8855 |
| swing_mid, held | 18 / 20 / 23 | 234 / 454 | 36 / 36 / 36 | 2483 / 4787 |
| web_pull, line to the thug | 81 / 110 / 165 | 394 / 778 | 67 / 101 / 162 | same |

- On the screen, x of the line at the top of the picture during the swing at 120: 196 198 200 | 195.5 197 198 200 | 194 before,
  195.0 195.4 195.7 196.0 195.9 195.5 195.1 194.5 now.
- Hand end against the hand of the drawn (blended) pose, bone 6: the line is ahead of it by a constant time, 2 frames
  in the original (183 units, some 4 pixels, on average), 1.5 at 60 and 1.25 at 120. Taking that time out, the largest
  distance in any step is 26 and 38 units (under 1 pixel). Left as it is: nearer than in the original.
- The hero's path is the same as before the change, step by step, in the swings and in a wall zip; so are the
  results of the test suite and of the real-time scenes.

## Boss fights
`HOST=... SAVE=<512-byte save> .venv/bin/python games/sm3120/notes/bosses.py` (~3 min): six fights, hero standing still, from
three moments, in WideMelon 120's core. Names are stage group - mission. Hits and damage are the same in the 18
starts of each version. Hit times of the first start in seconds:

| Fight | Original | 60 | 120 |
|---|---|---|---|
| 8-9 | 0.85 2.62 4.03 5.80 7.27 | 0.85 1.96 3.63 5.33 7.24 | 0.86 1.96 3.64 5.35 7.25 |
| 9-1 | 7.82 19.62 | 7.82 19.61 | 7.80 19.59 |
| 11-15 | 3.89 5.30 9.18 10.58 14.46 15.86 | 3.86 5.27 9.14 10.55 14.43 15.83 | 3.86 5.27 9.13 10.54 14.42 15.82 |
| 16-3 | 2.07 3.24 4.41 6.95 8.11 | 2.06 3.23 4.40 6.92 8.11 | 2.06 3.23 4.40 7.16 9.00 |
| 10-2 | 4.58 5.65 6.89 8.86 9.91 11.62 12.69 | 3.29 4.63 6.40 7.44 8.51 9.69 10.75 | 4.67 5.85 7.08 8.26 9.45 10.53 12.24 |
| 12-6 | 3.58 5.38 7.09 8.79 11.30 | 5.10 6.67 8.24 11.28 12.85 | 3.48 5.20 6.79 8.36 10.82 |

- The mission clock advances the same per second in the three (9-1: 598 / 598 / 597 in 20 s).
- 16-3 from ten starts with other random seeds: beaten 10 of 10 in the three, on average at 7.0 / 6.5 / 6.3 s. Before the fixes
  of thrown objects and staggers it was 10 / 4 / 10.
- 10-2 and 12-6 with 12 random seeds, 9 s: damage 8270 / 9060 / 9000 and 8720 / 7920 / 9600.
- In both, the first attack at 60 always ends differently from the original (it hits instead of missing, and the reverse).
  In 10-2 it is a charge at the limit of its reach: when the hit window opens (frame 2170) the boss is 505 units past the
  hero in the original (miss), 403 at 60 (hit) and 716 at 120 (miss). Speed and length of the charge are the same.
- Thrown objects follow the original's path and burst at the same place: 153311 and 152206 in the three versions.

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
| wall_jump | y | 8462 / 8577 / 8065 | 7565 (all, at the end of a step) | 0 / 0.25 | 10.6 / 7.6 % |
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
- Attacks at the very limit of their reach can change from hit to miss: positions differ by up to about 200 units.
- Not measured: bosses while the hero fights back, later missions to the end, minigames, multiplayer, sound, and any
  play on the device. Camera shake, zoom ramp, interface fades, health bars and stuns were changed by reading the code.

## Lessons
- A window of a byte or a threshold is not the only thing that fails at 120: a contact box extended for
  characters at rest cut a web swing that grazed the ground, only at 120. Test each rate, not only the factor.
- DeSmuME shows errors per step; only the real emulator showed that the register, the menus and the missing
  register work.
- A result can agree at 120 and fail at 60: compare every rate with the original, not with each other.
