# Retroid report 3 (2026-12-21): the 120 fps version in WideMelon 120

The player tested `games/wos120/` on the Retroid and saved three melonDS states (`.ml4`-`.ml6`):
4 = climbing a wall, 5 = an enemy that shoots a projectile + uppercut, 6 = a big enemy.

## Slowdowns outside the lobby
Not the codes: WideMelon 120's ARM9 clock was set to x1 for this game on the Retroid. The host core
gives 58 game steps a second at x1 and 117-118 at x2 / x4 in the same scene. Fixed by the player.

## Measuring the player's melonDS states on the Mac
DeSmuME hangs or resets on `.ml5`/`.ml6` (converted with `melon_import.py`: `r7combat.dst`,
`r7big.dst`, unusable). WideMelon 120's core built as a host program loads `.mlN` directly. The
states were saved with the 120 cheats on, so every run first writes back the original value of every
address either codes file touches (read from `nav.dst`): original = those codes alone, 60 / 120 =
those codes followed by the version's codes. Host key format `t:MASKHEX:dur` (A 1, B 2, RIGHT 10,
LEFT 20, UP 40, DOWN 80, R 100, L 200, X 400, Y 800).

Addresses in `.ml5`/`.ml6`: hero `0x022A14CC` (vx +0x18 `022A14E4`, vy +0x1C `022A14E8`), hero
physics `0x022A15D0` (x +0x44, y +0x48), hero state machine `0x022A2C3C` (state +0x14 `022A2C50`,
counter +8 `022A2C44`), health `0x022962B4`.

## Fixed (every F)
| Report | Cause | Fix |
|---|---|---|
| Rolling away after a knockdown is very fast | ground slide (state 75) braking T+0x200 (716) not scaled | speed: 716 / F (358 / 179). Decel per original step now 716 / 704 at 60 / 120 |
| Wall crawl: turning a corner is fast (state 4) | corner interpolation `0x020BF330` uses fixed 5 / 10 step lerps, end check `0x020B9C84` | all six constants x F. First corner within 3 % of the original |
| The revive minigame starts too soon | counter +0xBC (counts while health <= 0) `cmp #45` at `0x020E2934` | `steps_incl(45)`: health 0 -> minigame 1.50 / 1.52 / 1.53 s (orig / 60 / 120) |
| Swinging with UP held: the arc speeds up a lot (state 6) | rope shortening per step, rope class data `0x0212E244`+0x14 = 2048, read at `0x0205FC50` | speed / F. Trajectory within 2 % in x, peak +5-7 % |
| Uppercut, then keep hitting: Spider-Man floats (state 5) | the hero state machine's byte countdowns +0x8A..+0x94 are decremented every game step (`0x020B4320`..`0x020B4460`). +0x90 is the air attack lockout: an air attack (state 51) that ends sets +0x80 = 2 (no more air attacks) and +0x90 = 10 (`0x020C405C`); at 0 `0x020CA840` clears +0x80. At F the lockout lasted 10 / F original steps, so air attacks chained and kept him up | `caves/smtimers.s`: +0x90 counts only when G % F == 0 (hook `0x020B437C`). Gating the whole block broke the web zip up at F = 4 (`tests/webzip_up.json`: Spider-Man slid off the top), so the other countdowns are left alone |
| (same) the Y pressed during the lockout was lost | input buffer +0x28 entries have a time to live, aged every step by `0x020CF908` | same cave, the aging runs when G % F == 0 |

After the last two, `.ml5` with UP held and Y every 0.3 s gives the original's rhythm at 60
(uppercut, air attack, 10-step pause, air attack, land, ...: every transition within 0.03 s). At 120
the pause is within one original step; later the run diverges because the attack connects with the
enemy at another point (vy held at 884 while attached to it), not because of the lockout.

## Fixed, second round (2026-12-21, every F)
| Report | Cause | Fix |
|---|---|---|
| Enemies hit by the uppercut die when they land | enemy fall counter (byte +0x7E, steps falling): landing (`0x0209E2A0`) takes 0x800 / 0x1000 health at 0x12 / 0x19 steps and kills at 0x23 | `caves/falltime.s`: +1 only when G % F == 0. Health after the fall is the original's (27044 -> 21924) |
| Uppercut, then hitting upwards: Spider-Man floats | a hit in the air writes the same vy every step just before gravity (942 against 921). Divided like a speed it beats the scaled gravity | table values of that kind use `HOVER(v)` = round((v - 921) / F) + gravity per step (T+0x120, T+0x1E8, T+0x25C, E1+0xC4, E2+0x40) |
| Combat timing in general | hero (73) and enemy (93) state counters +8 compared with unscaled constants; about 30 more speeds in the tables T, E1, E2; hit pause byte +0x20 | `build_codes.py`: `steps` / `steps_incl`, countdown hooks, table entries. Entries read with two scales go through `caves/velread.s` |
| The enemy's projectile flies fast | projectile class `0x0212D8E4`: 8 steps of flight at every F | type table `0x02138C54` (0x50 bytes a type, 0-10: life, gravity, turn, speed, drag) and `caves/projectile.s` for the launch velocity |
| Orbs fly to Spider-Man too fast | pickup class `0x0212D510`, table `0x0212D13C` (gravity, pull, drag) and its countdowns +0x10C, +0x14C, +0x150, +0x158 | table + countdown hooks. Same path and same arrival as the original at 60 and 120 |
| Lobby button blinks fast | countdown of 12 steps at `0x0204E2FC` | 12 x F: 0.40 s in the three versions |
| "The revive minigame runs at 60" (the player asked for 120) | G stops in it, so the gate kept it at 30 steps a second | `caves/minigame.s`: its step runs once in F and the orbs are drawn at position + velocity x k / F in between. Rules, timer and healing are the original's |
| Crates land too close | not reproduced. The hand position of the wind-up used the unscaled counter (`0x020C6B8C`) | fixed; the flight has the original speed per step and never ends closer than the original |

Checked, right already: the lobby's tank light and monitor (same times at 30 / 60 / 120), the slide
after the deadly hit (`.ml6`: 78 / 78 / 79 thousand units in 0.5 s).

Left: enemies attack a little more often (cycle 2.3 / 2.2 / 2.1 s in `.ml5` standing still).

## Measured, no change
- **Crates land too close.** In `crate.dst` the launch happens at the same G in every version; the
  patch starts moving one game step after launch instead of one original step (a time shift only);
  flight speed and gravity match. No shortening measured (walls limit the range in that state).
  Needs a state with open space if it persists.

## Open
- Wall crawl state 9 (2 original steps) is shorter at 60 / 120; its exit was not found.
- The other enemy cooldowns: `0x020A0C0C`..`0x020A2210` set byte +0x90 / +0x89 of another class
  (enemy brains?) to 25 / 10 / 5 / 15 / 8 / 7 with `movlo`; check whether that class counts them per
  step.
- Not scaled, use unknown: counters at `0x0208FE30`, `0x02093548`, `0x020A87BC`, `0x02092F50`,
  `0x0209F918`.

## Tools of this round
- WideMelon 120's host with NDS subclassed (`ARM9Write8/16/32`) prints PC and LR of the writers of an
  address: it works on the player's `.mlN` states, where DeSmuME hangs.
- To compare an event, save a state from the original just before it and run the three versions from
  there. Objects already in flight keep the velocity of the version that launched them.
