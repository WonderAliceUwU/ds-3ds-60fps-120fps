# Spider-Man: Web of Shadows (USA) at 120 fps (WideMelon 120)

Game ID `CS5E 87DEB62E`, same ROM as `games/wos/`. Target: WideMelon 120 (`widemelon-120`,
`docs/refresh-120hz.md`), whose display can refresh at 120 Hz while the game asks for it.
The codes are **generated**: `.venv/bin/python games/wos/notes/build_codes.py 4` writes `codes.txt`
from the 60 fps sources (`games/wos/caves/*.s`, patch list in `games/wos/notes/build_codes.py`) with
the step factor F = 4. Never edit `codes.txt` by hand. The 60 fps code (`games/wos/`, F = 2, folder
"60 FPS") is unchanged; this one goes in the "120 FPS" folder of the same game.

## Current status
- 2026-12-21: first version (324 codes, 15 parts with block writes). Measured on the Mac only: per
  game step in DeSmuME (`tests/`, original step k against patched step 4k) and in real time in
  WideMelon 120's core (`notes/host_scenes.py`). Not on the Retroid yet.
- 2026-12-21: the player's first test on the Retroid (`games/wos/notes/retroid_bugs_3.md`). The
  slowdowns were WideMelon 120's ARM9 clock at x1 (x2 or more is needed). Six fixes at every F
  (slide braking, wall crawl corners, revive delay, rope shortening, air attack lockout and
  input buffer).
- 2026-12-21, second round (773 codes): uppercut, combat timers, projectiles, orbs, lobby button and
  the revive minigame at 120. Measured in WideMelon 120's core. Pending the player's check.
- 2026-12-22: on a Retroid Pocket Duo in its normal performance mode, standing still, the counter reads 120 with
  WideMelon 120's 2D on another core (113 without). Busier scenes are not measured there.
- 2026-12-24: title, menus, pause, comics, fades and the lower screen in play at 120 (1646 codes; see "Menus and
  texts"). Measured in WideMelon 120's core on the Mac, software and OpenGL. Not on the Retroid yet. **Needs the
  one-cheat delivery** (`tools/codes.py` of branch `one-cheat`): the new block sits inside one condition longer than 18
  lines, so the older `codes.py check`, `xml` and `export` stop with "a conditional block is longer than one part".
  `cheats/` and README are not regenerated yet for that reason.
- 2026-12-25: play compared with the original again and corrected at 60 and 120 (2176 codes at F = 4, 1348 at F = 2): web swings, jumps,
  wall jumps, crates, camera, enemies' waits and combat, homing shots. All 75 rooms opened by program. Tables below; the causes are in
  `games/wos/GAME.md`, "Shorter steps". Mac only, not on the Retroid yet. `cheats/` and README not regenerated.
- 2026-12-25, difficulty (2272 codes at F = 4, 1454 at F = 2): enemies' lunges, attacks out of a run, wall crawling, reinforcements and shots
  compared one by one and corrected. Boss and shots rooms now deal the original's damage ("Is it as hard as the original?"). Mac only.

## How it works
- Same patch as the 60 fps one with F = 4 instead of 2: speeds / 4, accelerations / 16, step
  limits x 4 (or `4(N+1)-1` where the 60 fps code had `2N+1`), countdowns counted one step in 4
  (G % 4 == 0), the camera run once per original step and shown in quarters, smooth-move n x 4, animation time delta
  `>> 14`.
- Main loop wait (`caves/screen.c`, `frame`; the 60 fps code uses `caves/limiter.s`): 1 VBlank while G
  advances, 4 once G stalls for 3 loops (menus, comic, pause), always at 120 Hz (WideMelon 120's register
  0x04FFFA80 = 2). So gameplay runs 120 steps a second, the rest keeps the original 30 and shows 4 pictures a step.
  The revive minigame stalls G too but writes PREVG to keep 1 (`caves/minigame.s`). The register is ARM9-only: the
  cave writes it, not an AR code. If it does not read 2 (display at 60 Hz) a menu step takes 2 VBlanks.
- **Only in WideMelon 120.** In another emulator the register does nothing: gameplay would run 60
  steps a second with 120 fps physics, i.e. at half speed. Use the 60 FPS code there.

### Menus and texts (`caves/screen.c`, stubs in `caves/screenhooks.s`)
The logic of these screens stays at 30 steps a second. Each step is shown in 4 pictures: 1/4, 2/4 and 3/4 of the
way from the last step, then the step itself. So they come up to 3/120 s after the logic; the original waits too.

| What moves | Original | At 120 |
|---|---|---|
| Fades (master brightness, both screens) | 2 of 16 a step | every level, 1 of 16 each 1/60 s: the DS has no finer one |
| Glowing web and title palettes | new colours each step | mixed in quarters |
| Sliding panels (powers detail, 16 px a step) | 30 a second | 4 px a picture |
| Comics: 3 planes of tiles drawn by the 3D engine, 1-3 px a step | 30 a second | drawn again for every picture, quarter pixels |
| Lower screen in play (map, texts, glow, its fades) | 30 steps a second | was 4 times too fast; now 30 steps and the quarters |

Nothing in between to draw, left as they are: the web background (half a pixel a step), cursors and highlights (they
jump), texts (appear at once), the volume knobs (they follow the stylus sample of each step), the picture frozen behind
the pause. The last step into full black or white is set at once, because the game may start loading behind it.

- **Place:** 0x02112000-0x021193B3, part of the static initialisers, which run once at power-on. The block is under
  `5213D87C 00000004`: the last initialiser puts that 4 there. The data starts at 0x02113800. The heap the SDK gives the
  ARM7 (0x023F91BC-0x023FF000) is also unused but the MPU does not let code run there (prefetch abort).
- **Comics:** a tile column that comes in reuses the memory of the one that leaves. The upload is held back (`Held`)
  until the plane has crossed to the new column, and `tile_find` still finds the old one until then.
- **Colours:** bit 15 of a colour is not shown, but it is copied from the new step so real pictures are equal bit by bit.
- **Brightness:** the game reads the level back from the register; `bright_get` gives it its own value instead.

| Address | What |
|---|---|
| `020067BC`, `020067CC` | wait of the main loop: first look, and after each other VBlank |
| `0201C1D4`, `0201C330`, `0201AD94`, word `0201BFF0` | comics: position, tile lookup, tile upload, draw a plane |
| `0200501C`, `02005054`, `020051DC` | brightness: set, read, one fade step |
| `0200463C` | glowing palettes (class `02004658`) |
| `020D2CE4` -> `020D41D8` | root of the lower screen in play |
| `0213FE24`, `0213FE28` | VBlanks of this loop; those of the last one (kept at 2) |
| `0213FFB8` + i x 0x38 | the 8 layers: +8 x, +0xC y (20.12) |

Checks (Mac, 2026-12-24; one fixed list):
- Every value of brightness, palettes, layers and sprites of the original is also there at 120, in order: title,
  profile menu, pause, options, volume, powers, map and objectives. Exceptions: the 14 right before a full fade, and a
  few colours around a scene change.
- Comics: every picture of the original is there bit by bit. The planes move in equal quarters that begin in the same
  picture, so they do not shake against each other; no holes at the borders.
- Lower screen in play over 5 s: drift 76 -> 75, map fade 16/60 s -> 16/60 s (4/60 s before this version).
- Play against the codes before this version: equal pictures and positions in 4 of 5 runs. In the fifth (`nav`) the
  hero is one step ahead for 0.6 s while the lower screen changes text (one less dropped step), then equal again.
- Random keys, stylus and save states, 33,300 frames (at 60 a second) in 15 runs, also with the display at 60 Hz,
  ARM9 x1 and x2, and states saved with the older codes: no abort, nothing frozen. Nothing else writes in the block.
- OpenGL: no errors; the original's pictures are there in title, comic, pause and powers.
- As the single packed cheat (1075 lines): the same, also from power-on. The 60 fps codes are byte-identical.

Different from the original: black screens while a comic scene loads are about 0.27 s shorter.
Not measured: life bar and combo counter while fighting (no enemy in the clean states; the codes do not touch them),
menus after a level, saving.

**Also in the 60 fps codes, not fixed:** the lower screen in play goes 2 times too fast there (same cause).

### Patches added with this version
| Site | What | Why |
|---|---|---|
| `020CE6A4` + `020CE6B0 cmp #200` (F = 4 only, `caves/hang120.s`) | yoyo hang counter (web-move +0x88) counts every other step, limit 200 | the counter is a byte: 100 x 4 = 400 does not fit (the hang never ended) |
| `0209ED18`, `0209ED60` -> `b` (`caves/enemymove.s`, every F) | enemy speed ramps (vx, vy): target / F, step / F^2 (at least 1), not for the hero | the 60 fps code had not scaled them; its chase cave only worked because 2048 + 2048 lands on 4096 again. At F = 4 enemies ran 2x and never braked |
| `020742C4` (every F) | ground friction vx / 2 per step -> vx * 2^(-1/F) (2896/4096 at F = 2, 3444/4096 at F = 4) | braking was F times too fast |
| `020986DC` (every F) | enemy walk speed after landing ([0x021329B8]+0x24 = 0x400) / F | it walked F times too fast |

The last three were ported to the 60 fps code too (2026-12-21, at the player's request).

## Tests (DeSmuME, per game step)
`tests/` are copies of `games/wos/tests/` with `"factor": 4`, frames x 2 (so the patch covers the same
game time) and the states of `games/wos/states/`. Worst point-by-point difference against the
original (fraction of the range of movement); the 60 fps column is `games/wos/tests/` today.

"Before" is the version of 2026-12-24. Same bench, same states.

| Test | 60 before | 60 now | 120 before | 120 now |
|---|---|---|---|---|
| crate_throw | cx 21.8, cy 5.0 | cx 0.9, cy 9.4 | cx 32.6, cy 11.0 | cx 1.3, cy 14.0 |
| dodge | x 0 | x 0 | x 0 | x 0 |
| enemy_jump | ex 6.1, ey 13.7 | ex 2.4, ey 6.7 | ex 9.5, ey 26.5 | ex 6.0, ey 16.3 |
| intro_web | cam 1.8 | cam 0.4 | cam 2.5 | cam 0.8 |
| run_jump | x 3.5, y 16.2 | x 2.0, y 10.8 | x 4.2, y 19.1 | x 2.0, y 10.8 |
| stand_jump | x 2.9, y 12.5 | x 1.8, y 6.0 | x 3.4, y 14.6 | x 1.7, y 9.2 |
| symfloor_jump | x 1.8, y 10.2 | x 2.4, y **14.6** | x 3.0, y 11.1 | x 2.8, y 11.2 |
| symfloor_run | x 1.2 | x **1.8** | x 2.2 | x **3.9** |
| symwall_jumps | x 20.2, y 39.9 | x 20.2, y 38.4 | x 20.2, y 171.8 | x 21.0, y 156.6 |
| symwall_long | x 20.9, y 47.8 | x 20.9, y 43.2 | x 20.2, y 32.6 | x 20.9, y **43.9** |
| walk_tutorial | x 3.6 | x 1.5 | x 6.2 | x 2.2 |
| wallrun | x 13.5, y 10.6 | x 13.0, y 11.4 | x 13.8, y 10.0 | x 13.0, y 9.7 |
| webzip_up | y 7.6 | y 8.3 | y 8.7 | y 8.4 |
| yoyo | x 1.7, cam 9.2 | x 1.7, cam **12.2** | x 2.5, cam 19.8 | x 2.5, cam 6.1 |
| yoyo_ceiling | x 22.0, y 4.4 | x 10.0, y 1.6 | x 22.3, y 8.4 | x 8.4, y 2.4 |
| yoyo_descend | x 3.7, y 16.6 | x 3.0, y 16.6 | x 4.2, y 16.5 | x 3.1, y 16.5 |
| yoyo_swing | x 4.1, y 7.1 | x 3.3, y 5.4 | x 4.6, y 13.0 | x 3.3, y **16.6** |

Percent of the range of movement at the worst moment; what remains is mostly half a step of time at a fast moment. Bold: more than half
a point worse than before (cy of the crate too). smoke_title stays at 30, as it should.

| Measure | Original | 60 before | 60 now | 120 before | 120 now |
|---|---|---|---|---|---|
| Standing jump, highest (4096 = 1) | 110664 | 114496 | 110798 | 115290 | 110709 |
| Short press jump | 42399 | | 42408 | | 42378 |
| Web swings, highest of 8 in a row (three starts) | 170 / 161 / 162 | | 171 / 158 / 162 | | 172 / 158 / 161 |
| Short wall jumps P6 H3 (thousands) | 90 | 24 | 107 | 21 | 90 |
| P12 H9, P16 H12, P24 H20 | 102, 90, 109 | 112, 102, 112 | 106, 95, 106 | 95, 107, 95 | 107, 97, 104 |
| P10 H7, P20 H15 | 90, 106 | 90, 109 | 90, 106 | 94, 108 | 90, 98 |
| Chasing enemy's hits, step | 94, 160, 232, 361 | | 93.5, 159, 231, 334.5 | 84, 141, 204, 298 | 92.3, 158, 230, 333.3 |
| Big enemy's hits, step | 68, 144 | | 67.5, 143 | 61.5, 131.5 | 66.8, 142.5 |
| Homing shot, lowest point under its start | 11.45 | 11.99 | 11.48 | 12.11 | 11.48 |

The 4th hit of the chasing enemy comes earlier because it stands at the edge of its walk / jump distance (24.0 units; 23.9 against 24.5).
Damage per hit is the same number in these scenes.

### Is it as hard as the original? (WideMelon 120's core)
`bench/wos120/tools/hard.py` (table: `hardtab.py`): 8 seeds a room, 12 s each, the hero stands still. The fight starts with no attack and no shot in
the air, and every random choice gets the same number in the three versions, by decision and not by step. Damage taken per fight, in game units:

| Room | Original (spread) | 60 | 120 |
|---|---|---|---|
| Boss | 10787 (1712) | 10853 (+0.6 %) | 11078 (+2.7 %) |
| Shots | 44350 (2710) | 44350 (0 %) | 45270 (+2.1 %) |

- Boss's room, hits by size (2061 / 1846 / 775): 31 / 5 / 17 in the original, 29 / 5 / 23 at 60, 31 / 5 / 20 at 120.
- Shots: 48 / 48 / 49 % hit; same speed (2.00 px a step) and the same way to the hero within about 0.4 px.
- Eight more rooms, same test: -12 to +7 % standing still, inside the original's spread except the first room (+6.6 %; there a stray shot of the
  enemies hits one of them in the original and not here). With a fixed script of attacks the spread is as big as the damage, so 8 seeds
  decide nothing: 18 of 20 comparisons are inside; outside are one room at 60 with -55 % and one at 60 with +42 %, opposite signs.
- The "12-19 % less damage" and the boss's "two strongest hits" of the test before this one were partly the test: it held the health above its maximum,
  and the game cut it back as if it were a hit. What was real (shots, enemies' lunges, attacks out of a run) is corrected; see the 60 fps notes.

### Rooms
`bench/wos120/tools/rooms_open.py` starts a new game from the menu with another room id: all 75 (0x00-0x4A) open. `rooms.py` plays the
same 300 steps in each, original / 60 / 120: within 20 units of the original all the way in 55 rooms at 60 and 44 at 120; within 6 units
for the first 60 steps in 59 and 57. The rest separate at an edge or a wall, where half a step decides (lands or slips), and then the
same keys do other things. 119-120 steps a second in play; less mostly where the script goes through doors. The sweep found two faults of this
version, fixed: the hero fell through the wall of the save rooms, and a black picture after some doors.

## Real time in WideMelon 120's core (Mac)
`HOST=<widemelon-120 host binary> .venv/bin/python games/wos120/notes/host_scenes.py` boots the
ROM, plays through the menus and the opening comic with keys and saves its own melonDS states (hero
standing still) in `out/wos120/`. Original: REFRESH=1, ARM9 x1. 60: REFRESH=1, ARM9 x2. 120:
REFRESH=0 (as the game asks), ARM9 x4. Differences are worst at the same time, as a fraction of the
original's range of movement.

| Scene | Version | Game steps/s | At 120 Hz | x vs original | y vs original |
|---|---|---|---|---|---|
| walk (tutorial, to the wall) | original | 29.3 | 0 % | | |
| | 60 | 58.7 | 0 % | 6.5 % | |
| | 120 | 117.7 | 99 % | 4.7 % | |
| jump (run, stop, jump onto the ledge, fall off) | original | 29.5 | 0 % | | |
| | 60 | 58.5 | 0 % | 4.1 % | 29.4 % |
| | 120 | 117.8 | 100 % | 2.6 % | 11.6 % |
| zip (short jump, RIGHT+UP+A: web, zip, wall, climb, fall) | original | 29.4 | 0 % | | |
| | 60 | 58.6 | 0 % | 2.5 % | 13.1 % |
| | 120 | 118.0 | 100 % | 2.5 % | 16.3 % |
| swing (run, jump, hold B) | original | 30.0 | 0 % | | |
| | 60 | 59.8 | 0 % | 14.9 % | 47.2 % |
| | 120 | 119.4 | 100 % | 17.0 % | 57.5 % |

- Different images a second: 118-120 at 120 Hz. The original also shows ~58 different images a second
  at 60 Hz although it steps 30 times: something on screen changes every VBlank, so game steps a
  second is the useful number.
- Zip: the action states change at the same times as the original within 1-2 original steps (jump
  2.00 s, shoot web 2.13/2.17, zip 2.27/2.30, wall 2.30/2.33).
- This table is of 2026-12-21. The swing (higher than the original then) is fixed: see the measures above.
- (Before the menus were done, 2026-12-21.) From power-on with the 120 codes: title, profile menu and comic 0-4 % of frames at 120 Hz (G
  stalls), the 3D intro and the tutorial 119 steps a second at 100 % 120 Hz, reaching "Press + to
  move" at the same time as the original (~74 s).
- ARM9 x2 at 120 Hz in the zip scene: 116.8 steps a second (x4: 118).

## Rounding (values that do not divide exactly at F = 4)
Rule: nearest, halves up. 921/16 gravity literals (4 sites) 57.56 -> 58; T+0x18 2457.5 -> 2458;
T+0x4C 102.25 -> 102; T+0x5C 25.56 -> 26; T+0x8C 3686.25 -> 3686; T+0x98 153.5 -> 154; T+0x9C
204.75 -> 205; T+0xBC 614.25 -> 614; T+0x110 3276.75 -> 3277; T+0x150 409.5 -> 410; T+0x158 204.75 ->
205; T+0x204 and T+0x214 102.25 -> 102; T+0x220 2764.75 -> 2765; T+0x264 1945.5 -> 1946; T+0x278
25.56 -> 26; prop gravity 922/16 57.63 -> 58; prop drag 123/16 7.69 -> 8; 0213CA94 204.75 -> 205.
Special: T+0x90 (swing acceleration, 122) is 122 / F^2 since the missing brake of the rope is there. Friction 2^-1/4 = 0.840896 -> 3444/4096 = 0.84082 (truncated
towards zero like the divider). Enemy ramp step / 16 rounds down, at least 1. The yoyo hang counter
counts every other step, so the hang can end up to half an original step late.

## What does not match, and why
- Contacts with walls and edges shift by up to one small step, so long chains (symwall_jumps; the 20 rooms at 60 and 31 at 120 that pass 20 units) end elsewhere.
- Enemies' jumps: 6 % / 16 % off at the worst moment at 120, about one small step early.
- Random choices are asked at other moments, so a long fight is not the same fight.
- The lower screen in the 60 fps codes still goes 2 times too fast (not in this one).

## Not checked
- Anything on the Retroid since 2026-12-22 (performance, feel).
- Of the bosses only one, and only its attacks on a hero that stands still; the end of its fight no. Three other boss classes were not found in any room at load.
- Enemies that appear only after a story event; symbiote waterfall animation; saving.
- Difficulty with the hero fighting back: only 8 seeds a room, too few to decide (above). A bigger test was started and stopped.
- Rooms are opened at their first door, 10 s each; what is far inside was not visited.
- Random keys in a room opened by program can end in a black screen (data abort 0x020360C4). The original does it too (2 of 8 seeds; 60: 3; 120: 2),
  so it is the way in, not the codes. From normal play (3 seeds, 50 s each) it does not happen.

## Definition of done (METHOD-120, section 5)
- [x] Places by program: 75 of 75 rooms, title, menus, pause, comics, revive minigame. Rate and way of the hero in all of them.
- [x] Random keys, 3 seeds in play and in a room; both screens; block of code intact, nobody else writes in it.
- [x] Display at 60 Hz, ARM9 x2, states saved with the codes of 2026-12-24: random keys, 33 s each, no stop.
- [x] Speeds, waits, damage per hit; OpenGL in play and menu; `codes.py check`.
- [ ] A 10-minute run in one go; a whole boss fight; the Retroid.

## Lessons
- A test that asks "is every 120 picture like one of the original" punishes the in-between ones. Ask the
  opposite: is every picture of the original there, in order and on time.
- Start-up code is a good place for a big cave if the codes wait for it to have run.
- Things that count main loops and not G (lower screen, fades) are missed when only the hero is measured.
- After dividing the waits, sweep every room again: two faults of the last round (a wall, a camera) showed only through a door.
- Ten starts of one fight are one sample. Say how many independent ones there are before calling a difference a bias.
- A test that holds a value above the game's own maximum measures the test: the clamp looked like the boss's strongest hits.
