# Ultimate Spider-Man at 120 fps (WideMelon 120)

Game ID `AUSE 09CD33CA`. The codes are **generated**: `.venv/bin/python games/usm/notes/build_codes.py 4` writes
`codes.txt` from `games/usm/caves/*.s`. Never edit it by hand. Engine, memory map and lessons: `games/usm/GAME.md`.

## Current status
- 739 codes (24 parts). Measured on a computer only, in WideMelon 120's core. **Not tried on the Retroid.**
- The original already runs at 60. The logic keeps its 60 steps a second and an extra real 3D picture is drawn between
  two steps, with everything halfway: camera, models, poses, web line, tentacles, shadows, sprites. The logic is
  **not** run at 120, and the buttons are read at 60.
- Checked: the 4 levels a 17 % save opens (football field, suburb, park as Venom, Chinatown). Everything else in "Not checked".

## How it works
- `0x04FFFA80` gets 2 while a level is being drawn (camera list not empty) and only if it reads 2. Otherwise 1: menus,
  comics, loading. The "retry" screen has a 3D character and stays at 120.
- First refresh: the game's own step. Second: `blend.s` puts the lists halfway, sends them, and restores every word.
- Things that jump (a cut, a turn of about 50 degrees or a move of 0x1800 in one step, sprites over 24 pixels) are not mixed.
- If a step takes longer than its two refreshes, the extra picture is left out. A whole step missing: the game's own
  undrawn step makes up for it.
- **Without 120 Hz** the register does not read 2 and the game runs as the original, at 60.

## Measured, same keys on the same game steps
`notes/host_scenes.py`: original at ARM9 x1, this at x4. "Memory": words of the game's heap (614,400) that differ after
150 steps, at the best of 12 consecutive steps. "Whole": pictures that must be the original's: equal pixel by pixel, then median and
worst number of different pixels (of 49,152). "Halfway": distance to the neighbours over the distance between them, and pictures
further from one neighbour than these are from each other.

| Scene | Steps/s, original / 120 | Different images/s | At 120 Hz | Memory | Whole | Halfway |
|---|---|---|---|---|---|---|
| walk: run right | 59.8 / 59.5 | 60.0 / 118.8 | 100 % | 0 | 5 of 56, 3790, 6138 | 0.67, 0 of 59 |
| jump: run and jump | 59.8 / 59.5 | 60.0 / 118.8 | 100 % | 0 | 12 of 56, 36, 145 | 0.72, 0 of 59 |
| swing: web swing | 59.8 / 59.5 | 60.0 / 118.5 | 100 % | 24 | 37 of 56, 0, 174 | 0.77, 0 of 59 |
| wall: climb a wall | 59.8 / 59.6 | 60.0 / 119.0 | 100 % | 0 | 71 of 115, 0, 368 | 0.63, 1 of 118 |
| venom: tentacles, jumps | 59.2 / 59.6 | 59.8 / 119.0 | 100 % | 0 | 81 of 86, 0, 88 | 0.59, 0 of 89 |
| fight: football field: blows | 59.0 / 59.5 | 59.5 / 118.5 | 100 % | 61 | 73 of 86, 0, 892 | 0.63, 3 of 89 |

- The step rate reads 0.3 lower at 120 only because the sum starts one step in. Over 55 s: 3,290 steps, 59.8 a second.
- The 24 words of the swing and 61 of the fight were not traced one by one. At other steps of the fight, up to 300, the
  difference is 0, so the logic does not drift apart.
- The whole pictures that differ: the goal pointer and other sprites (they lead the 3D by half a step, by one in the
  original), the rings around things to lift (their texture changes one step apart), and the web line, up to 187
  pixels. In the original the web line can already be the next step's while the rest is not.
- Web line, column where it leaves the top of the screen, whole and halfway in turn: 171, 163, 160, 156, 152, 149, 145, 143.
- ARM9 clock, different images a second at x1 / x2: swing 118.0 / 118.5, park 117.6 / 118.8, fight 114.8 / 118.5.
- Without the register, same picture as the original: fight 90 of 90, swing 78 of 90, park 85 of 90 (worst: 187 pixels of 98,304).
- Random keys with the final codes: 12 runs of 55 s and 4 of 30 s over the four levels, at x1, x2 and x4, without a freeze.
  They went through deaths, the "retry" screen, the menu and entering levels again. A
  mission's time limit ran out at the same moment as in the original.
- Boot from power-on with the codes on: menus at 60 Hz, the level at 120.

## Not checked
- The Retroid: real speed, how it feels, battery.
- Any level after the first 17 % of the game, the fight with Rhino itself, most bosses, races, and the ending. A later save would open them.
- 2-player wireless (it is made to stay at 60), saving with the codes on, and sessions longer than two minutes.
- Full scenes with more than 192 models or 32 animated characters: what does not fit would move at 60 instead of 120.
- The bottom screen's touch gestures (lift, smash) were seen on screen, but not carried out.

## To do
- [ ] Try on the Retroid (any ARM9 clock from x1, x2 recommended).
- [ ] Later levels, with a save further on.
