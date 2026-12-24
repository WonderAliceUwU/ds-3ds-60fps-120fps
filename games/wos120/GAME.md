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

## How it works
- Same patch as the 60 fps one with F = 4 instead of 2: speeds / 4, accelerations / 16, step
  limits x 4 (or `4(N+1)-1` where the 60 fps code had `2N+1`), countdowns counted one step in 4
  (G % 4 == 0), camera accel / 16 dithered with G % 16, smooth-move n x 4, animation time delta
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

| Test | 60 fps (F = 2) | 120 fps (F = 4) |
|---|---|---|
| crate_throw | cx 21.8 %, cy 5.0 % | cx 32.6 %, cy 11.0 % (release ~3/4 step early, was 1/2) |
| dodge | x 0 %, 18 handler runs (9 x 2) | x 0 %, 36 handler runs (9 x 4) |
| enemy_jump | ex 6.1 %, ey 13.7 % (was ex 11.9 % before the enemy fixes) | ex 9.5 %, ey 26.5 % (jumps ~2 original steps early; was 1) |
| intro_web | cam 1.8 % | cam 2.5 % |
| run_jump | x 3.5 %, y 16.2 % | x 4.2 %, y 19.1 % |
| smoke_title | stays at 30 | stays at 30 |
| stand_jump | x 2.9 %, y 12.5 % | x 3.4 %, y 14.6 % (peak +5 %, see below) |
| symfloor_jump | x 1.8 %, y 10.2 % | x 3.0 %, y 11.1 % |
| symfloor_run | x 1.2 % | x 2.2 % |
| symwall_jumps | x 20.2 %, y 39.9 % | x 20.2 %, y 171.8 % (wall contacts diverge; max heights below) |
| symwall_long | x 20.9 %, y 47.8 % | x 20.2 %, y 32.6 % |
| walk_tutorial | x 3.6 % | x 6.2 % |
| wallrun | x 13.5 %, y 10.6 % | x 13.8 %, y 10.0 % |
| webzip_up | x 0 %, y 7.6 % | x 0 %, y 8.7 % |
| yoyo | x 1.7 %, state 0 %, cam 9.2 % | x 2.5 %, state 0 %, cam 19.8 % (camera settles 15 units off) |
| yoyo_ceiling | x 22.0 %, y 4.4 % | x 22.3 %, y 8.4 % |
| yoyo_descend | x 3.7 %, y 16.6 % | x 4.2 %, y 16.5 % |
| yoyo_swing | x 4.1 %, y 7.1 % | x 4.6 %, y 13.0 % |

Symbiote wall, max height (relative to the start) over 240 original steps, holding RIGHT and B held
H steps every P: original / 60 / 120 (thousands): P12 H9 103/112/95, P16 H12 90/102/107, P24 H20
110/112/95, P10 H7 90/94/108, P20 H15 106/109/106, P6 H3 90/24/21 (the short-press wall jump issue
of the 60 fps code, same at 120). With P8 H4 the 120 version walks into a collectible (the game
pauses on its message) after ~110 original steps; the original and the 60 fps code do not reach it in
600 steps. The trajectories on that wall are chaotic (each contact shifts by a fraction of a step).

Jumps from the ground peak ~5 % higher than the original (60 fps: ~3.4 %): the game adds gravity
after moving, so with smaller steps the arc is closer to a continuous one. Expected peak difference
v0/2 x (1 - 1/F) per original step; correcting it would mean changing every impulse.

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
- Swing: 60 and 120 both swing higher than the original (later swings ~15 % more height); T+0x90 at
  0, 3 or 8 changes nothing measurable. Same behaviour as the 60 fps code the player has played.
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
Special: T+0x90 (swing acceleration, 122) is 12 in the 60 fps code (not 30.5): 120 keeps that
real-time value, 12 x 4 / 16 = 3. Friction 2^-1/4 = 0.840896 -> 3444/4096 = 0.84082 (truncated
towards zero like the divider). Enemy ramp step / 16 rounds down, at least 1. The yoyo hang counter
counts every other step, so the hang can end up to half an original step late.

## Not checked
- Anything on the Retroid (performance at 120 Hz, feel).
- Real time in the host: the wall run, enemies and combat, the crate, the yoyo, the symbiote levels
  (no route to them from a fresh profile yet); those are covered per step in DeSmuME only.
- Other enemy types, bosses, long sessions, saving.
- The cave area 0x02370400-0x02370C97 is inside the MAIN arena (0x0214F420-0x023E0000) but zero
  in every bench state, like the 60 fps caves; not watched over a long session.

## Known issues (also in game.json)
- Open issues of the 60 fps code apply (short-press wall jump lower, intro shadows fast: now ~4x).
- Jumps from the ground ~5 % higher; enemies jump ~2 original steps early; a thrown crate leaves the
  hands ~1/40 s early.

## Lessons
- A test that asks "is every 120 picture like one of the original" punishes the in-between ones. Ask the
  opposite: is every picture of the original there, in order and on time.
- Start-up code is a good place for a big cave if the codes wait for it to have run.
- Things that count main loops and not G (lower screen, fades) are missed when only the hero is measured.
