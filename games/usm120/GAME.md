# Ultimate Spider-Man at 120 fps (WideMelon 120)

Game ID `AUSE 09CD33CA`. The codes are **generated**: `.venv/bin/python games/usm/notes/build_codes.py 4` writes
`codes.txt` from `games/usm/caves/*.s`. Never edit it by hand. Engine, memory map and lessons: `games/usm/GAME.md`.

## Current status
- One cheat, generated. Measured on a computer only, in WideMelon 120's core. Not tried on the Retroid by anybody yet, as far as is known.
- 2026-12-25: **every level of the story opened and compared** (27 of 27), menus, options, comics, saving, widescreen, ten-minute runs.
  See "Every level" and the four lists at the end. Two faults found and fixed: a step too many after long loads, and a picture that shook 1 pixel far from
  the middle of the map.
- The original already runs at 60. The logic keeps its 60 steps a second and an extra real 3D picture is drawn between
  two steps, with everything halfway: camera, models, poses, web line, tentacles, shadows, sprites. The logic is
  **not** run at 120 (kind B: 120 pictures, not 120 steps; why, in "Would the logic itself at 120 be realistic?").
- 2026-12-23: buttons are seen sooner, 17 ms on average at ARM9 x4 (first version 34, original 42-59). See "Button delay".
- 2026-12-23: **the whole game runs at 120 Hz**: menus, comic pages, pause, retry, loading. Everything that slides gets
  its in-between places. See "Menus, comics and interface".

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

## Every level
The loader takes the level from `0x02143928`. Held there while the level menu loads "the one chosen", it opens any of them without
touching the save: `notes/levels.py open`. The per-level table at `0x0211A488` has 29 entries. 0 to 26 are the story (27 titles in the table at
`0x020B5130`). 27 and 28 have no title, and the original stops with a data abort at `0x0208258C`: surely the wireless arenas.

`notes/levels.py check`: ten seconds of the same buttons, step by step (run, jump, swing, blows, webs held, pulls up), codes at x4 against the
original at x4. Memory: 622,592 words at 14 moments, a word counts when it is neither the original's now nor one step later.

| Id | Player, kind | Steps, original / 120 | Memory: looks, unequal | New pictures/s (upper, lower), original / 120 | Whole: equal, median and worst px | Halfway too far |
|---|---|---|---|---|---|---|
| 0 | Peter, fight | 603 / 603 | 14, 0 | 60, 0 / 119, 0 | 2 of 545, 2568, 30534 | 0 of 549 |
| 1 | Spider-Man | 604 / 604 | 14, 0 | 60, 0 / 120, 0 | 21 of 545, 692, 4112 | 4 of 549 |
| 2 | Venom | 601 / 601 | 14, 0 | 5, 60 / 6, 119 | 82 of 545, 659, 43709 | 0 of 585 |
| 3 | Spider-Man, indoors | 604 / 604 | 14, 0 | 60, 4 / 119, 7 | 61 of 545, 971, 18975 | 2 of 583 |
| 4 | Spider-Man, indoors | 604 / 604 | 14, 0 | 60, 4 / 119, 7 | 61 of 545, 995, 18806 | 2 of 583 |
| 5 | Spider-Man, fight | 604 / 604 | 14, 0 | 60, 0 / 119, 0 | 22 of 545, 765, 24587 | 0 of 549 |
| 6 | Spider-Man, fight | 604 / 604 | 14, 0 | 60, 0 / 120, 0 | 43 of 545, 878, 23942 | 0 of 548 |
| 7 | Spider-Man | 604 / 604 | 14, 0 | 60, 0 / 120, 0 | 19 of 545, 1051, 5093 | 0 of 549 |
| 8 | Spider-Man | 604 / 604 | 14, 4 | 60, 0 / 119, 0 | 15 of 545, 1230, 5614 | 0 of 549 |
| 9 | Spider-Man | 600 / 601 | 14, 0 | 49, 0 / 99, 0 | 192 of 545, 360, 5042 | 0 of 444 |
| 10 | Spider-Man | 604 / 604 | 14, 0 | 60, 0 / 120, 0 | 50 of 545, 442, 4764 | 0 of 539 |
| 11 | Spider-Man, fight | 604 / 604 | 14, 0 | 60, 4 / 120, 5 | 40 of 545, 1405, 12709 | 2 of 581 |
| 12 | Spider-Man, fight | 604 / 604 | 14, 0 | 60, 0 / 120, 0 | 24 of 545, 713, 3746 | 0 of 549 |
| 13 | Venom, special goal (vehicles) | 601 / 601 | 14, 1 | 4, 60 / 4, 119 | 32 of 545, 826, 40757 | 0 of 584 |
| 14 | Venom, special goal (vehicles) | 601 / 601 | 14, 0 | 5, 60 / 6, 119 | 20 of 545, 866, 35125 | 0 of 594 |
| 15 | Venom, fight | 604 / 605 | 14, 0 | 5, 60 / 9, 119 | 33 of 545, 770, 10404 | 0 of 595 |
| 16 | Spider-Man, fight | 604 / 605 | 14, 0 | 60, 4 / 119, 6 | 29 of 545, 1208, 15006 | 0 of 585 |
| 17 | Venom, indoors | 604 / 605 | 14, 0 | 0, 60 / 0, 119 | 34 of 545, 616, 2683 | 1 of 549 |
| 18 | Venom | 602 / 602 | 14, 0 | 6, 60 / 8, 118 | 31 of 545, 1325, 35671 | 0 of 599 |
| 19 | Venom, fight | 601 / 601 | 14, 0 | 5, 60 / 8, 118 | 5 of 545, 1270, 21489 | 0 of 591 |
| 20 | Venom, fight | 604 / 605 | 14, 0 | 1, 60 / 4, 119 | 0 of 545, 1138, 28205 | 0 of 558 |
| 21 | Venom | 604 / 604 | 14, 5 | 0, 60 / 0, 119 | 36 of 545, 946, 4961 | 0 of 549 |
| 22 | Peter, fight | 604 / 604 | 14, 0 | 59, 0 / 120, 0 | 41 of 545, 1125, 23511 | 0 of 549 |
| 23 | Venom, fight | 604 / 604 | 14, 2 | 2, 60 / 6, 120 | 43 of 545, 2168, 24252 | 0 of 570 |
| 24 | Spider-Man, indoors | 604 / 604 | 14, 0 | 60, 0 / 118, 0 | 45 of 545, 386, 4915 | 0 of 549 |
| 25 | Venom, indoors | 604 / 604 | 14, 0 | 2, 60 / 4, 109 | 152 of 545, 967, 11450 | 1 of 571 |
| 26 | Spider-Man, special goal (escort) and fight | 602 / 603 | 14, 0 | 60, 2 / 119, 2 | 0 of 545, 611, 18717 | 0 of 565 |

- The unequal words, 1 to 5 of them, are the cartridge cache (`0x021B25xx`), or 34 to 152 that are the bones of a character no longer drawn (left at the last pose).
- The original at x4 and at x2 leave each other in some levels (37,163 words in level 22): they are compared at the same clock.
- 9 has fewer new pictures because it loads in the middle, in the original too. 25: the player blinks after a blow with the camera still, and
  between "drawn" and "not drawn" there is nothing.
- At x2, with other buttons, the 14 even levels: steps the same or one apart at the end, 116 to 118 new pictures a second, no crash.
- The 3D is on one screen at a time in every level: upper with Spider-Man and Peter, lower with Venom, and upper too with the option "Venom on top".
- `shake` in the 27: 17 groups of about 9,500 sprites and layers that move disagree, all icons that turn or change, by 1 pixel. 3D: half under 0.02 pixels from the straight path.

## In depth, one of each kind (2026-12-25)
Peter 0, Spider-Man 1, Venom 2, a level with loads 9, bosses 11 and 22.

| Check | Places | Result |
|---|---|---|
| `rate` x4 / x2 / x1 | 0, 1, 2, 11, 22 | 119 / 117-119 / 108-116 new pictures a second (level 9, with a load: 109 / 107 / 102; the original 54) |
| `gl` (the player's renderer) | the same 6 | 119 (level 9: 103), 0 GL errors |
| `delay` of B, A, right / Y | 1, 2, 11 | 20.8 / 29.2 ms, original 50.0 |
| `random`, 60 s | seeds 1, 2, 3 in 0, 1, 2, 9; seed 1 in 11; seeds 2, 3 in 10 | the only stops are those of "quit" below; went through deaths, "retry", pause, comics, menus |
| ten minutes of random buttons from power-on (`notes/long_run.py`) | 2 seeds with the codes, 1 original | no stop: 3,250 to 3,580 steps every minute, caves unchanged |
| pause and "quit", pause and "restart" | the 27 levels, each | with the codes "restart" works in 27; "quit" ends as in the original in 27, stops included (below) |
| menus and comics (`notes/places.py`) | options, credits, erase slot, new game, the way out of 19 levels to the next comic | 120 while something moves (60 in the original) but the credits (30, below) and the options (short slides) |
| saving (`notes/saving.py`) | options changed, slot erased, power-on again | the 512 bytes are the original's, and each opens the other's save |
| emulator states | 2, 5, 24 | 358 of 359 pictures the same after loading |
| codes turned on in play | 2, 5, 24 | 114 to 120 new pictures a second |
| option "Venom on top" | 1, 2 | 119 on the upper screen |
| web line, web pull | swing in 1, 5, 12, 16, 24; scenes `swing`, `pull`, `pulls` | one picture of 1,195 further from its neighbours than they are from each other (a blink after a blow); the scenes give the figures of "Measured" |
| widescreen 16:9, OpenGL, HUD at the sides | 27 levels, 1.2 s each | no dark edge that the original does not have, life bars at the ends |
| display at 60 Hz | 0, 1, 2, 9, 11, 22 | the original's code runs, 2 to 84 of 600 pictures differ: next line |

- The original writes a character's bones while the 3D that uses them is being sent, so the picture depends on a few hundred cycles. Without codes, an
  empty loop of 100 to 1,000 turns before each step changes 27 to 92 of 600 pictures: as much as the codes do at 60 Hz (levels 0, 2, 11, 22).
- **"Quit" stops the original** in levels 3, 5, 8, 9, 11, 14, 16 and 24 when they are opened by number (data abort, mostly at `0x02065720`, adding
  two texts). With the codes, the same 8. The cause was not followed; not known if it happens in a save that got there by playing.
- "Restart" in level 26 stops the original at x4 (data abort at `0x01FFA988`), not at x2 or x1, and not with the codes at any of the three.
- The web line is thin and looks dotted in some pictures, also in the original.

## Definition of done
- [x] Places, each with a state; ten seconds in each. [x] Both screens, menus, title, texts, fades. [x] Changes between places.
- [x] `random`, 3 seeds in one of each kind. The boss had one seed. [x] Speeds in real time. [x] One press counts once, `delay` better.
- [x] Difficulty: equal memory. [x] ARM9 x4, x2, x1; display at 60 Hz. [x] Power-on, in play, save, states. [x] `gl`. [x] Ten minutes.
- [x] `codes.py check`: one cheat.

## Done
Camera, characters, web, shadows, sprites, menus, titles and comics show 120 pictures a second (B). Nothing is A: the logic takes its 60 steps. Buttons are
seen sooner.

## Coverage
27 of 27 story levels, their ways out of the pause, and all the menus but the wireless ones. Tables above.

## What stays at the original rate, and why
- The logic, 60 steps a second: "Would the logic itself at 120 be realistic?".
- Screen fades (16 levels), drawings that change instead of moving, the blinking after a blow: nothing in between.
- Credits, 30: they climb one pixel every two steps, and there is nothing between two pixels.
- Steps with a load, or too heavy for the halfway picture: only the whole one.

## Not checked
- The Retroid: real speed, how it feels, battery.
- What needs the levels to be played: their later parts, the last phases of bosses, the ending, and the comics after the 8 levels where "quit" stops.
- Saving at the end of a level (the options and "erase slot" were saved).
- 2-player wireless and its arenas (27, 28; two tries): left out on purpose, it is meant to stay at 60.
- Scenes with more than 192 models or 32 animated characters: what does not fit would move at 60.
- The stylus gestures (lift, smash) done well on purpose: only random touches and a tap.

## Lessons
- **A long load counted as two late steps**, and the codes ran one step too many after it. The original forgives one late step and runs a second one
  only after two in a row: `frame.s` keeps how late the step before was (LATE).
- **A halfway camera shakes far from the origin**: the view matrix is rounded, and the error of its turn is multiplied by the distance to the origin.
  `blend.s` puts back what the halving took. The first maps hid it: test in maps far from it.
- Before blaming the codes for a stop or a difference, run the original with the same buttons, and with a small wait.

## To do
- [ ] Try on the Retroid (any ARM9 clock from x1, x2 recommended). The codes have to be imported again.
