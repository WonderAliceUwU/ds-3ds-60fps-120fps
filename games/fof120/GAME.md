# Spider-Man: Friend or Foe at 120 fps (WideMelon 120)

Game ID `YSFP 5C5398FC`, same ROM as `games/fof/`, whose `GAME.md` explains the engine, the design and the
memory map. The codes are **generated**: `.venv/bin/python games/fof/notes/build_codes.py 4` writes
`codes.txt` from the sources of the 60 fps version (`games/fof/caves/*.s`) with F = 4. Never edit it by hand.

## Current status
- 2026-12-24: 1285 codes (45 parts); menus, mini-games, loading and fades are now drawn at 120 too (see "Menus, HUD and
  fades"). Gameplay is unchanged, picture by picture in the street. Measured on the Mac only, in WideMelon 120's core and in DeSmuME.
  **Not tried on the Retroid.**
- Checked against the original: movement, fights, all special attacks, the 4 mini-games, saving, a power-on
  boot, all 44 scenes of the game (every level part and boss arena), Survival with each partner, and
  2-player wireless. Tables below. Not checked: see "Known differences" and "To do".
- Fixed on 2026-12-22 for both rates (sources in `games/fof/caves/`): a crash in Survival, and blows that
  missed. See "Current status" in `games/fof/GAME.md`.

## How it works
- The logic still runs 20 times a second, now on one pass in 6 (1 in 3 at 60 fps). Physics, animation,
  camera and rendering run on every pass with its share of the step, so there are no timers to multiply and
  no accelerations to divide: the one factor F sets the length of the tick, P = 3F/2.
- `caves/clock.s` (ARM9 code of the game) writes `0x04FFFA80`: 2 (120 Hz) while the actors have run in the
  last 16 VBlanks, or the front-end menu or a mini-game runs, or a sprite or a fade is moving; 1 (60 Hz) in videos, pauses,
  still loading screens and wireless. The main loop's period follows: 8333 or 16667 us.
- **Without 120 Hz** (the register does not read 2: another emulator, or the refresh locked at 60) every
  VBlank counts as two steps. The same codes then give 60 fps at the right speed.
- **3D in both screens** (city streets, some bosses): the DS has one 3D engine, and the game draws each screen
  on alternate frames. Each screen therefore gets 60 new images a second, not 120 (30 with the 60 fps codes,
  20 in the original). The table counts the images of the console, where one screen or the other changes.
  Levels with 3D in one screen and a map in the other get the full 120.
- ARM9 clock, images that change per second at x1 / x2 / x4: park 97 / 119 / 119, street 70 / 119 / 119.

## Menus, HUD and fades (`caves/screen.s`)
The menus use the same tasks as the levels, so they run on the same clock: logic on one pass in 6 and 3D
animation by share. Three things needed code of their own. All are shown half-way between the last two steps and
reach the original's place on the last pass before the next step.
- CAMP: the camera that flies between menu screens moved a fixed length per call.
- OBJ: the sprite lists of both screens. Nodes of the same shape are matched with the list of the step before.
- FADE: the brightness of both screens.

| Part | Original, new images/s | Now |
|---|---|---|
| Camera flights, panels opening, characters on their stand, web store | 20 | 120 |
| Light that slides along the frame (upper screen) | 20 | 120 at whole pixels: 8 px a step give 5-6 places, 100-120 |
| Fades to and from black | 20 | up to 80 (the DS has 16 levels of brightness) |
| "Loading" sign, boss health bar sliding in, small moving marks | 20 | one image per pixel moved |
| Moving sprites of the mini-games | 20 | up to 120 |
| Wireless menus and mini-games | 20 | 60 (see "wireless") |

**Left at 20, nothing half-way to draw:** the spider of the title, the hexagon icons and their lines, the ends of
the sliding light, numbers, texts and lists that change at once: each step is another picture. Menus at rest
and the pause screen are still. Videos keep their 10-12 images a second.

Checks (Mac, software and OpenGL):
- Every step of the original appears in the new run, equal pixel by pixel, within 1/60 s (main menu flight: 100 % of
  92 steps on each screen). After a load the new one is up to 0.2 s ahead, because loading is shorter.
- Layers: in every pass all moving sprites stand at the same share of their step as the 3D (828 samples, 5
  scenes, 0 out of place).
- Rate: 19.9 steps a second through 90 s of random keys and touches in 5 runs, loads and pauses included. In
  videos 10-12, like the original. No crash.
- 12 fights with the keys 1/60 s apart: the same health lost as the original in all.
- Power-on with the packed codes in OpenGL up to the first flight.

## Measured: original, 60 and 120, same keys, same time
`notes/host_scenes.py` (WideMelon 120's core on the Mac). 1 unit = 4096; the hero is about 2 tall and
runs 6 units a second. "Worst difference" is the largest distance to the original's hero at the same instant; the
original moves in jumps of 0.3 units, 20 times a second, so 0.3 or so is just its coarser steps. "120@60"
is this version's codes where 120 Hz is not available.

| Scene | Version | Different images/s | At 120 Hz | Distance (units) | Highest | Worst difference |
|---|---|---|---|---|---|---|
| walk | original | 20.3 | 0 % | 8.70 | 0.00 | — |
|  | 60 | 59.0 | 0 % | 8.70 | 0.00 | 0.10 |
|  | 120 | 116.0 | 99 % | 8.70 | 0.00 | 0.15 |
|  | 120@60 | 59.7 | 0 % | 8.70 | 0.00 | 0.10 |
| jump | original | 20.5 | 0 % | 0.00 | 3.30 | — |
|  | 60 | 57.0 | 0 % | 0.00 | 3.30 | 0.28 |
|  | 120 | 109.0 | 99 % | 0.00 | 3.30 | 0.38 |
|  | 120@60 | 57.0 | 0 % | 0.00 | 3.30 | 0.28 |
| climb | original | 20.2 | 0 % | 5.64 | 9.56 | — |
|  | 60 | 59.4 | 0 % | 5.64 | 9.56 | 0.36 |
|  | 120 | 116.8 | 99 % | 5.64 | 9.56 | 0.66 |
|  | 120@60 | 59.4 | 0 % | 5.64 | 9.56 | 0.36 |
| level5 | original | 20.3 | 0 % | 7.41 | 3.30 | — |
|  | 60 | 57.7 | 0 % | 7.41 | 3.30 | 0.50 |
|  | 120 | 113.7 | 99 % | 7.41 | 3.30 | 0.45 |
|  | 120@60 | 59.0 | 0 % | 7.41 | 3.30 | 0.50 |
| city | original | 40.0 | 0 % | 8.84 | 3.30 | — |
|  | 60 | 59.8 | 0 % | 8.84 | 3.33 | 0.72 |
|  | 120 | 119.0 | 99 % | 8.84 | 3.30 | 0.54 |
|  | 120@60 | 59.8 | 0 % | 8.84 | 3.33 | 0.72 |
| fight | original | 40.0 | 0 % | 5.25 | 0.00 | — |
|  | 60 | 60.0 | 0 % | 5.09 | 0.00 | 0.61 |
|  | 120 | 119.0 | 99 % | 5.18 | 0.00 | 0.50 |
|  | 120@60 | 60.0 | 0 % | 5.09 | 0.00 | 0.61 |
| fall | original | 40.0 | 0 % | 8.10 | 0.00 | — |
|  | 60 | 59.5 | 0 % | 8.07 | 0.00 | 1.13 |
|  | 120 | 118.0 | 98 % | 7.77 | 0.00 | 1.07 |
|  | 120@60 | 59.5 | 0 % | 8.07 | 0.00 | 1.13 |

**`fall`: 4 % shorter at 120, not slower.** The hero drops 0.9 units per original step, so 50 ms of phase is
about a unit. The path is the same, up to one step late; the original finishes the whole step in which he
touches the bottom, and the patch stops where he touches it.

Health lost in `fight` (time and amount; enemies have 40):

| Version | Enemy 1 | Enemy 2 |
|---|---|---|
| original | 1.59 s -10, 1.94 s -10, 2.42 s -20 | 1.04 s -10, 1.44 s -12, 1.94 s -14, 4.45 s -4 |
| 60 | 1.59 s -10, 1.96 s -10, 2.46 s -20 | 1.05 s -10, 1.55 s -12, 2.09 s -14, 4.50 s -4 |
| 120 | 1.61 s -10, 1.96 s -10, 2.47 s -20 | 1.06 s -10, 1.51 s -12, 2.01 s -14, 4.52 s -4 |

**The last blow (4.45 s) is the partner's**, 0.07 s later at 120. Earlier notes called it "later than 4.5 s"
only because that test stopped at 4.50 s.

With the first punch at 31 different moments the same three blows land in every version, usually within
0.1 s. Near the limit of a combo a blow can go to the next turn (0.4 s or 1 s later); at 60, with a punch in
the first 0.07 s after the codes are switched on, enemy 1 was not hit in 5 s. Longer fights drift apart.

### Special attacks
Meter filled with `notes/poke.py`. Damage and meter use are the original's in every case.

| Attack | Original | 60 | 120 |
|---|---|---|---|
| Web shot, web net: speed | 4096 per step | same | same (683 per pass) |
| Web shot, meter use at | 0.53 / 0.69 s | 0.53 / 0.67 s | 0.52 / 0.67 s |
| Web spin (-40 to the enemy) | 0.53 / 0.58 s | 0.53 / 0.64 s | 0.55 / 0.65 s |
| Partners (6, in Survival), meter use twice | 0.7-0.9, 1.9-2.1 s | within 0.1 s | within 0.1 s |

The fourth entry of the special menu did nothing without an enemy in reach, in any version.

### Mini-games, saving, wireless
- The 4 mini-games (Extras) with the same stylus moves: same digits, clock, dial and results on the same
  frames. Their logic keeps the original 20 steps a second; what moves is drawn in between.
- Saving after a boss: the 512 bytes of the save are identical in the original, 60, 120 and 120@60. The save
  loads after a power-on with these codes (coins and progress right). Web Store and the menus around it OK.
- **Wireless co-op runs at 60, on purpose.** Two consoles in one program on the Mac (LocalMP) connect, enter the
  boss fight and stay in step for 80 s: no exchange lost, clocks within 0.03 s, 60 images a second (original
  40). At 120 Hz the parent sends 120 exchanges a second instead of 60; the other console ran almost twice as
  fast as the parent, and one run ended in "Communication Error". So `clock.s` leaves the register at 1 while
  0x0210FEB4 (PXI callback 10, wireless) is set; it is cleared on leaving, and 0 in 115 one-player states.

### All scenes
Each scene loaded directly, against the original: every actor once a second, and every word of RAM that counts
at another pace. 7 s without keys in the 44 scenes (before the codes were moved to their present place), and
7 s running, jumping, punching and shooting in scenes 0-40 (after it).
- In 32 of the 41 scenes with keys no actor was ever more than 0.6 units away. The rest: scenes 4, 16, 31 and
  39 go through a door, and the shorter loading (0.2 s) shifts the same keys; 5, 25, 32 and 40 are fights that
  drift; in 12 two objects are up to 1.5 units off for a moment. The flying boss of 25 follows the original's path 0.07 s later.
- No counter at another pace, but the matrix of the last model drawn (0x02110094) and draw stamps.
- 20 s of random keys at 120 in 41 scenes and in Survival with five partners: no crash.

- Boss bombs: 2458 per step in the original, the same speed at 60 and 120, in even moves of 819 at 120.
- `games/fof/notes/rates.py` (every word of RAM, original against 120) in the park, street, boss and four more
  levels: nothing left at another pace but the display's counters, the caves' data and a pass counter that
  only repeats sounds, in the same proportion.
- DeSmuME (`tests/`, where these codes run at 60): walk, jump, climb, anim and punch_time OK.

## How the scenes were reached
No save past the start of a level was needed. States of WideMelon 120's core (in `out/`, not in git):
- By playing (100 % save): park, wall, rooftop fight, street, one boss, the first 5 levels, the menus.
- **By setting memory** (`notes/poke.py in.mln out.mln ADDRESS=VALUE`): the 44 scenes. In a state just after
  choosing a level in Free Play, 0x02148BC0 (next scene) gets a hash from the table 0x020E926C (44 words).
  The scene then loads normally, from its first point.
- The special meter: 0x02149FE0 + 0x1C x character (fx32, 100.0 = 00064000). Chosen special: byte 0x023BC012.
- End of a boss (for saving): state member of the boss of scene 32, +0xC0 = 0x02021D05, +0x820 = 0.

## Known differences
- Not ours: in the arena of scene 40 a boss knocked to the very edge (z 39.3 to 39.75, state 0x0201F5F5) can stay
  there, half fallen. The original does the same from the same places (with the codes up to 39.8). Seen twice
  in wireless with these codes, not in two runs of the original; 0 of 64 pushes in any version.
- Wireless: 60 images a second (see above).
- Sliding along a car at an angle was up to 3 % shorter.
- At 120@60 the follow camera stops about 0.2 units closer to its target than at 60.

## To do
- [ ] Try on the Retroid (ARM9 clock x2 or more).
- [ ] Whole levels played from start to end, and bosses beaten by playing (here: the first seconds of each part).
- [ ] Two consoles with different codes (one original, one patched) in wireless.
