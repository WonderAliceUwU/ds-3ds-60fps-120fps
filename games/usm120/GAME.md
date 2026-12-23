# Ultimate Spider-Man at 120 fps (WideMelon 120)

Game ID `AUSE 09CD33CA`. The codes are **generated**: `.venv/bin/python games/usm/notes/build_codes.py 4` writes
`codes.txt` from `games/usm/caves/*.s`. Never edit it by hand. Engine, memory map and lessons: `games/usm/GAME.md`.

## Current status
- 1444 codes (46 parts). Measured on a computer only, in WideMelon 120's core. The version before this one (0480dd7) is on
  the Retroid since 2026-12-23, no word about it yet.
- The original already runs at 60. The logic keeps its 60 steps a second and an extra real 3D picture is drawn between
  two steps, with everything halfway: camera, models, poses, web line, tentacles, shadows, sprites. The logic is
  **not** run at 120.
- 2026-12-23: buttons are seen sooner, 17 ms on average at ARM9 x4 (first version 34, original 42-59). See "Button delay".
- 2026-12-23: **the whole game runs at 120 Hz**: menus, comic pages, pause, retry, loading. Everything that slides gets
  its in-between places. See "Menus, comics and interface".
- Checked: the 4 levels a 17 % save opens (football field, suburb, park as Venom, Chinatown). Everything else in "Not checked".

## How it works
- `0x04FFFA80` gets 2 in every step, if it reads 2 and there is no wireless play. Every step, because a save state does not
  keep the refresh rate.
- A step has two refreshes. S is the VBlank at which it starts:

| | S | S+1 | S+2 |
|---|---|---|---|
| work | logic, draw lists, halfway picture | whole picture | buttons, next step |
| screen | the step before | halfway | whole |

- The original sends a step's 3D at the start of the next one, so it shows a step two refreshes (of 60) after reading its
  buttons. Here STEP does not send. `blend.s` puts the lists halfway, sends them and restores every word before the first
  VBlank, and the whole lists go in the second refresh.
- **Late buttons**: the emulator renews the buttons when a refresh starts, 71 scanlines after the VBlank that starts a
  step. When the steps of late leave enough time, the code sleeps until then and only then reads them.
- **Not enough time** for the halfway picture: only the whole one, by the second VBlank. If it happens often (ARM9 at
  x1) the order changes to the one of the first version (whole picture of the step before, then halfway) until 2 seconds
  of steps in a row would have had time.
- Things that jump (a cut, a turn of about 50 degrees or a move of 0x1800 in one step, sprites: see below) are not mixed.
- **Without 120 Hz** the register does not read 2 and the game runs as the original, at 60.

## Menus, comics and interface
All of it is sprites, the backgrounds never scroll. `sprites.s` follows each sprite by the object that draws it.

| What | Original | Now |
|---|---|---|
| logos, comic panels | moves 60 times a second | 120, half the way each |
| menu entries, pages coming in, "game paused", icons flying in | 30 times a second | 120, a quarter of the way each |
| big titles across the screen (films of 30 pictures a second) | 5-6 pixels every 33 ms | 1-2 pixels every 8 ms |
| labels over the 3D scene | 60 | 120, halfway like the 3D |
| 3D character of the "retry" screen | 60 | 120 |

- **Stays as it was, there is nothing in between**: screen fades (16 levels, one a step, the hardware has no more); drawings that
  change instead of moving, at 30 a second: the character swinging in on the title screen, explosions, meters, spinning icons.
- A title shifted between two of its pictures lacks up to 3 pixels at the edge of the screen, for 8 ms at a time.
- A menu animation ends 8 to 16 ms later than before (it starts at the same time). Buttons in menus show after 17 ms, before 42.
- The game waits for the VBlank in loops of its own (fades between pages): there each wait is two at 120 Hz.
- `notes/menus.py` measures it: 119 different sprite pictures a second while something moves (30 and 60 before), titles
  move 1 or 2 pixels in each picture. Fades start at the same time, loads take the same or up to 0.5 s less.
- Memory in menus (`notes/same_state.py`, 470 steps through menus, loads and pause): 1-15 words of 622,592 differ, old stack
  contents. In the pause menu 12, then about 350: the original spends one step more or less loading it, and its clocks keep that step.

## Button delay
`notes/latency.py`: ms from the press to the start of the first picture where any pixel changes, mean of 8 phases of the
press. At 120 that picture is the halfway one, the whole one comes 8.4 ms later.

| Button | Original x1 | Original x4 | First version x4 | Now x4 | Now x2 | Now x1 |
|---|---|---|---|---|---|---|
| jump | 42.3 | 42.3 | 34.0 | **17.3** | 17.3 | 25.6 |
| attack (fight) | 59.1 | 42.3 | 34.0 | **17.3** | 25.6 | 32.9 |
| web swing | 42.3 | 42.3 | 34.0 | **17.3** | 25.6 | 25.6 |
| change of direction | 42.3 | 42.3 | 34.0 | **17.3** | 17.3 | 25.6 |
| start running | 59.1 | 42.3 | 34.0 | **17.3** | 17.3 | 25.6 |
| web shot (Y) | 42.3 | 42.3 | 34.0 | **25.6** | 25.6 | 25.6 |
| stylus, tap on the lightning | 59.1 | 59.1 | 42.3 | **34.0** | 34.0 | 42.3 |
| menu, down | 42.3 | | | **17.3** | | |

- 25.6 is the new order alone, 17.3 with the late buttons too. A step with late buttons and one without can follow each
  other: 65-100 % of the steps read late at x4, 16-82 % at x2 (least in fights), none at x1.
- X, Y and the stylus are read by the ARM7 at the VBlank, so waiting does not help them. When A and Y are pressed in the
  same refresh the game may see A one step (1/60 s) before Y.
- The first change is small in some originals (jump at x1: 6 pixels): it writes the pose while it is being sent.
- Lower still would need the logic at 120, see below.

## Measured
**Logic** (`notes/same_state.py`): the game's heap (622,592 words) at the same instant between two steps, same buttons, up
to step 360, at x4, x2 and x1 against the original at x2. Jump, web swing, wall, two levels with random buttons: 0 words
differ. The others:
- walk and Chinatown, 150-180 words: the bones of one character, which the game computes when it sends its 3D. It is sent
  within the step now, so they are ahead by exactly one step. The same values, only for drawing, 0 at step 360 of Chinatown.
- fight, park: 1-9 words. The one traced is a slot of the cartridge cache. 0 again at step 360 of the fight.
- The original at x1 is late now and then and leaves the others, and at x4 differs in 260 words after a load.

**Webbed enemies that fly** (reported by the player: web an enemy, press up, it flies away). It is a move of the original, the
"web pull" of the game's own hints (hold Y to web, up while webbing). The codes do not change it:
- Same buttons in the original, 0480dd7 and 8c11599: up alone, with A, B or Y, left, down after webbing, webbing twice, blows after
  the fall, from the air, indoors with one enemy and in a street with several (12 runs of random webs, pulls, jumps and blows),
  and three boss fights (these only with 8c11599). The only words that differ are the bones the game computes while sending (previous list), one step
  ahead (or left at their last pose when it is no longer drawn), and 1-8 loose ones, cartridge cache where traced. One run differed in about 700 against the original at x2: so did the original at x4. At
  the same speed, 0.
- The flight: it starts 13 steps after the press, rises 4004 units (about 2.4 times the height of the enemy's root standing), the
  highest 20 steps after the press, and is back on the floor 33 steps after it (0.55 s), 4578 units away,
  on the other side of the player. The same figures in the original and here. The picture shows it one step sooner, as everything else.
- The enemy gets up, takes blows, is beaten and the level goes on. At steps 300, 400 and 480 of two such fights 2-4 words
  differ, no enemy data seen among them. Same enemies left at the end, also in the street.
- Before this, no comparison had webbed or thrown an enemy on purpose (only random Y presses).

**Pictures** (`notes/host_scenes.py`): original at ARM9 x1, this at x4. "Whole": pictures that must be the original's: equal
pixel by pixel, then median and worst number of different pixels (of 49,152). "Halfway": distance to the neighbours over the
distance between them, and pictures further from one neighbour than these are from each other.

| Scene | Steps/s, original / 120 | Different images/s | At 120 Hz | Whole | Halfway |
|---|---|---|---|---|---|
| walk: run right | 59.8 / 59.5 | 60.0 / 119.0 | 100 % | 1 of 56, 4946, 7425 | 0.67, 0 of 59 |
| jump: run and jump | 59.8 / 59.5 | 60.0 / 118.8 | 100 % | 12 of 56, 36, 145 | 0.72, 0 of 59 |
| swing: web swing | 59.8 / 59.5 | 60.0 / 118.5 | 100 % | 37 of 56, 0, 174 | 0.77, 0 of 59 |
| wall: climb a wall | 59.8 / 59.6 | 60.0 / 119.2 | 100 % | 51 of 116, 18, 507 | 0.63, 1 of 119 |
| venom: tentacles, jumps | 59.2 / 59.6 | 59.8 / 118.8 | 100 % | 64 of 86, 0, 1270 | 0.58, 0 of 89 |
| fight: football field: blows | 59.0 / 59.5 | 59.5 / 118.8 | 100 % | 50 of 86, 0, 1629 | 0.62, 0 of 89 |
| pull: web an enemy, pull it up | 59.8 / 59.5 | 60.0 / 119.2 | 100 % | 58 of 74, 0, 870 | 0.66, 0 of 77 |
| pulls: jump, web and pull enemies | 59.8 / 59.6 | 60.0 / 118.2 | 100 % | 125 of 206, 0, 668 | 0.62, 1 of 209 |

- The step rate reads 0.3 lower at 120 only because the sum starts one step in. Over 55 s: 3,290 steps, 59.8 a second.
- The whole pictures that differ: sprites and labels (in the original one step ahead of the 3D, now with it), textures that
  change every step or so (rings around things to lift, the flash of a blow: one step apart from the 3D, same duration),
  and the web line. Random buttons in the 4 levels: no wrong texture seen.
- Different images a second at x2: 117-119. At x1: 112-117 (the first version: 115 in the fight).
- Inside each halfway picture (blocks of 24x24 pixels followed from one picture to the next, 4 levels): of the blocks that
  can be followed without doubt, about 550, all are halfway. No layer lags behind another.
- Sound at 120: no gaps, same loudness second by second. Without the register: 166 of 180 pictures are the original's
  pixel by pixel.
- Random keys, 40 to 70 s each: 8 runs with the interpreter at x4 and x2, 1 at x1, 5 with the JIT (x4, x2, x1), without a
  freeze. This version: 8 runs of 40 s, 4 with each, at x4, without a freeze. They went through deaths, "retry", the menu and entering levels again. Boot from power-on works.

## Would the logic itself at 120 be realistic?
Not worth it. Nothing in this game scales with time: every speed, acceleration, timer, script, animation, camera filter and
enemy decision counts steps of 1/60 s, and there is no common factor to change (Spider-Man 3 has one, a getter with 142 calls,
and it still needed dozens of separate fixes). It would mean finding and rescaling several hundred places among 3,700
functions, level by level, with saves of the whole game to check them: several times the work of Spider-Man 3. The result would no longer be the
original's word by word, so the comparison that found every bug here would be lost. The gain: the press would wait 4 ms on
average instead of 8 for the next step, 13 ms instead of 17.

## Not checked
- The Retroid: real speed, how it feels, battery.
- Any level after the first 17 % of the game, the fight with Rhino itself, most bosses, races, and the ending. A later save would open them.
- 2-player wireless: it stays at 60 and is left out on purpose. Saving with the codes on, and sessions longer than two minutes.
- Full scenes with more than 192 models or 32 animated characters: what does not fit would move at 60 instead of 120.
- The bottom screen's touch gestures (lift, smash) were seen on screen, but not carried out. Only a tap was timed.

- Pulling an enemy right against a wall, and boss grabs: only what the random runs met.

## To do
- [ ] Try on the Retroid (any ARM9 clock from x1, x2 recommended).
- [ ] The comic pages of later levels.
- [ ] Later levels, with a save further on.
