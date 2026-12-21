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

## Measured, no change
- **Revive minigame at 60 Hz.** Expected: G stops during the minigame, so the limiter gate drops to
  2 VBlanks and 60 Hz; its logic is not scaled and runs at the original speed.
- **Crates land too close.** In `crate.dst` the launch happens at the same G in every version; the
  patch starts moving one game step after launch instead of one original step (a time shift only);
  flight speed and gravity match. No shortening measured (walls limit the range in that state).
  Needs a state with open space if it persists.
- **Projectile of the left enemy (state 5), orbs flying to Spider-Man, particles.** The objects that
  move linearly in `.ml5` RAM dumps are scaled correctly. The purple projectile object was not found.

## Open
- Enemies hit by the uppercut die when they land (as if from a big fall). Not found yet: the
  uppercut in `.ml5` with UP held for 0.5 s did not launch an enemy (no enemy physics object rose in
  the RAM dumps). Suspect a fall-time counter or a landing speed threshold in the enemy code.
- Lobby animations (button in/out, background) run fast: not looked at.
- Wall crawl state 9 (2 original steps) is shorter at 60 / 120; its exit was not found.
- The other enemy cooldowns: `0x020A0C0C`..`0x020A2210` set byte +0x90 / +0x89 of another class
  (enemy brains?) to 25 / 10 / 5 / 15 / 8 / 7 with `movlo`; check whether that class counts them per
  step.
