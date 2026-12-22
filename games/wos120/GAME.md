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

## How it works
- Same patch as the 60 fps one with F = 4 instead of 2: speeds / 4, accelerations / 16, step
  limits x 4 (or `4(N+1)-1` where the 60 fps code had `2N+1`), countdowns counted one step in 4
  (G % 4 == 0), camera accel / 16 dithered with G % 16, smooth-move n x 4, animation time delta
  `>> 14`.
- Limiter gate (`caves/limiter.s`): 1 VBlank while G advances, 2 once G stalls (menus, comic,
  pause), as at 60. The revive minigame stalls G too but asks for 1 (`caves/minigame.s`). At F = 4 the
  gate also writes WideMelon 120's register 0x04FFFA80: 2 (120 Hz) with 1 VBlank, 1 (60 Hz) with 2
  VBlanks, so gameplay runs 120 steps a second and the rest keeps the original 30. The register is
  ARM9-only: the cave writes it, not an AR code.
- **Only in WideMelon 120.** In another emulator the register does nothing: gameplay would run 60
  steps a second with 120 fps physics, i.e. at half speed. Use the 60 FPS code there.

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
- From power-on with the 120 codes: title, profile menu and comic 0-4 % of frames at 120 Hz (G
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
- Other enemy types, bosses, menus and pause in gameplay, long sessions, saving.
- The cave area 0x02370400-0x02370C97 is inside the MAIN arena (0x0214F420-0x023E0000) but zero
  in every bench state, like the 60 fps caves; not watched over a long session.

## Known issues (also in game.json)
- Open issues of the 60 fps code apply (short-press wall jump lower, intro shadows fast: now ~4x).
- Jumps from the ground ~5 % higher; enemies jump ~2 original steps early; a thrown crate leaves the
  hands ~1/40 s early.
