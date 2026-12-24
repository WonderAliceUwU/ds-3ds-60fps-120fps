# Pokemon Black at 120 fps (WideMelon 120)

Game ID `IRBO 106820A5`, same ROM as `games/black/`. The codes are **generated**:
`.venv/bin/python games/black/notes/build_codes.py black 4` writes `codes.txt` from the same sources as the
60 fps code (`games/black/caves/field.s`, `anim.s`, `addr.s`, F = 4 instead of 2). Never edit `codes.txt`.
White 2 uses the same source (`games/white2120/`).

## Current status
- 2026-12-21: first version (724 codes, 25 parts). Measured on the Mac only, in WideMelon 120's core. **Not
  on the Retroid yet**: speed there and feel are unknown.

- 2026-12-22: second round: surfing, bridges, rain, more cities, saving, long session.
- 2026-12-22, later: Fly's feathers ran too fast (60 and 120): fixed (`games/black/GAME.md`, end). Fly now takes the
  same time as the original with ARM9 x2 at 60, 120 and 120 with ARM9 x2; the scenes measured again are equal.

- Battles at 120: optional add-on in `games/black120battle/` (2026-12-22).
- 2026-12-24: menus at 120, optional add-on in `games/black120menus/`. **These codes changed**: field.s now at 0x023DE900 and anim.s at
  0x023DE700, with slots for that folder. Use the three folders from the same build.

## How it works
- The 60 fps code never scaled the game: the field's logic stays at 30 steps a second and the pictures in
  between are interpolated. So nothing here is divided by F: no speeds, timers, encounter rolls or NPC decisions.
  F is only the number of pictures per logic step, at 1/4, 2/4, 3/4 and 4/4 of the way.
- The **main loop keeps turning 60 times a second**. At 120 Hz a turn lasts two VBlanks and the cave's
  wait (`refresh` in field.s, hooked at 0x020051A0) draws the field once more between them. Text, fades,
  sound requests, menus and events count turns of that loop, so they keep their speed without patches.

| VBlank (120 Hz) | What runs | Picture |
|---|---|---|
| 1 | main loop turn: field logic, then an extra draw | 1/4 |
| 2 | wait: extra draw | 2/4 |
| 3 | main loop turn: the game's own draw, interpolated too | 3/4 |
| 4 | wait: extra draw | 4/4 (exactly the original's picture) |

- Register 0x04FFFA80 is written every turn by `refresh`: 2 while the field ran in that turn, 1 otherwise. Only
  if it reads 2. If it does not (another emulator, or WideMelon 120 locked to 60), the cave draws 2/4 and 4/4,
  the same as the 60 fps code.
- Soft reset (L+R+START+SELECT) removes the cave, so `refresh` goes back to 60 Hz when it sees those keys.
- An extra draw that does not fit before the next VBlank is skipped (one picture repeats, no slowdown).
- Memory: field.s at 0x023DE900 (0x023DEC00 at F = 2), variables 0x023DFC70-0x023DFC83 added.

## Measured (WideMelon 120's core)
`HOST=<host binary> .venv/bin/python games/black120/notes/host_scenes.py black`. Same keys at the same times.
Images/s is the average of the scene, pauses included; while moving without a pause it is 119
(18 s of walking in the grass: 41 original, 60 with the 60 fps code, 119 here).

| Scene | Version | End x, z (tiles) | Worst difference | Different images/s | At 120 Hz | Same picture as the original |
|---|---|---|---|---|---|---|
| route1 | original | 786.50, 730.50 | — | 47 | 0 % | — |
|  | 60 | 786.50, 730.50 | 0.12 | 53 | 0 % | 10 of 20 |
|  | 120 | 786.50, 730.50 | 0.19 | 98 | 99 % | 10 of 40 |
|  | 120, ARM9 x2 | 786.50, 730.50 | 0.19 | 98 | 99 % | — |
|  | 120 code, no 120 Hz | 786.50, 730.50 | 0.12 | 53 | 0 % | — |
| grass | original | 789.50, 722.50 | — | 42 | 0 % | — |
|  | 60 | 789.50, 722.50 | 0.06 | 45 | 0 % | 10 of 20 |
|  | 120 | 789.50, 722.50 | 0.09 | 78 | 96 % | 10 of 40 |
|  | 120, ARM9 x2 | 789.50, 722.50 | 0.12 | 78 | 96 % | — |
|  | 120 code, no 120 Hz | 789.50, 722.50 | 0.06 | 45 | 0 % | — |
| bike | original | 793.50, 724.50 | — | 51 | 0 % | — |
|  | 60 | 793.50, 724.50 | 0.50 | 50 | 0 % | 10 of 20 |
|  | 120 | 793.50, 724.50 | 0.50 | 96 | 100 % | 10 of 40 |
|  | 120, ARM9 x2 | 793.50, 724.50 | 0.50 | 94 | 100 % | — |
|  | 120 code, no 120 Hz | 793.50, 724.50 | 0.50 | 50 | 0 % | — |
| city | original | 70.59, 66.23 | — | 42 | 0 % | — |
|  | 60 | 70.59, 66.23 | 0.12 | 59 | 0 % | 10 of 20 |
|  | 120 | 70.59, 66.23 | 0.17 | 114 | 100 % | 10 of 40 |
|  | 120, ARM9 x2 | 70.59, 66.23 | 0.22 | 114 | 99 % | — |
|  | 120 code, no 120 Hz | 70.59, 66.23 | 0.12 | 59 | 0 % | — |
| idle | original | 66.35, 67.83 | — | 42 | 0 % | — |
|  | 60 | 66.35, 67.83 | 0.00 | 31 | 0 % | 20 of 20 |
|  | 120 | 66.35, 67.83 | 0.00 | 42 | 99 % | 40 of 40 |
|  | 120, ARM9 x2 | 66.35, 67.83 | 0.00 | 42 | 99 % | — |
|  | 120 code, no 120 Hz | 66.35, 67.83 | 0.00 | 31 | 0 % | — |

- route1: walk and run; grass: walk into the tall grass; bike: ride on Route 1; city: a large city
  at night; idle: same city, standing still.
- Same end position and route always. The worst difference is at most one logic step (0.125 tiles
  walking, 0.25 running, 0.5 on the bicycle), as at 60: the original step is compared with an interpolated one.
- Standing still every picture is one of the original's: no flicker, water at its own speed. Moving, one picture
  in four is exactly the original's and the others are different ones in between. On the bicycle the scroll is
  1.9-2.1 px on every picture.
- Wild battle on Route 1: same step, same Pokemon (14.43 s original, 14.38 at 60, 14.33 at 120: the wait
  is only the shorter loading). The battle overlay's memory is untouched, battle at 60 Hz, then RUN and walk again
  at 120. Loading is slightly faster because the emulated ARM9 is faster.
- Also compared: menu and party screen, stairs and the event below, the soft reset, the intro flyover,
  and the gift-box cutscene (262 clock values in all three; it runs at 60 Hz with the 60 fps smoothing).
- Delivered form (guard, block writes) from power-on: title and menus at 60 Hz, field at 120.
- Without the register (DeSmuME): the 7 tests of `games/black/tests/` pass (`tests/` here are copies).
- 0x023DE000-0x023DFFFF is zero without codes in the field, a city and a battle.

## Measured, second round (2026-12-22)
Places the test games had not reached are entered with `games/white2120/notes/make_save.py`: it edits a save
(map, position), and the game itself loads it with CONTINUE. All the places in the table
were reached that way.
`host_scenes.py black surf skyarrow village tubeline rain driftveil nimbasa`; 120 Hz in 99-100 % of the frames.

| Scene | Original images/s | 60 | 120 | 120, ARM9 x2 | Worst difference (tiles) 60 / 120 / x2 | Same picture 60, 120 |
|---|---|---|---|---|---|---|
| surf | 35 | 37 | 47 | 47 | 0.12 / 0.00 / 0.19 | 19 of 20, 38 of 40 |
| skyarrow | 42 | 58 | 116 | 116 | 0.25 / 0.25 / 0.25 | 10 of 20, 10 of 40 |
| village | 34 | 44 | 80 | 80 | 0.12 / 0.19 / 0.25 | 14 of 20, 23 of 40 |
| tubeline | 44 | 54 | 104 | 104 | 0.06 / 0.09 / 0.12 | 10 of 20, 10 of 40 |
| rain | 47 | 56 | 108 | 108 | 0.00 / 0.00 / 0.09 | 10 of 20, 10 of 40 |
| driftveil | 30 | 52 | 100 | 100 | 0.12 / 0.25 / 0.25 | 10 of 20, 10 of 40 |
| nimbasa | 41 | 54 | 105 | 106 | 0.12 / 0.25 / 0.56 | 10 of 20, 10 of 40 |

- Nothing is skipped with the ARM9 at x2 either, so the extra draws have room to spare in the cities tried.
- nimbasa, x2: a tile further at the end because of the test's keys, not of the codes. When a direction and B change
  in the same frame, whether the first step still runs depends on that frame being odd or even, in the original too
  (it alternates with the frame of the release: 0.11 s / 0.26 s for the first tile).
- No main loop turn is lost after the first one (turn counter 0x020AA1A0: same total as the original).
- Surf: the prompt, the cut-in, getting on and off match the original's times. The wild battle on the water starts at the
  same step with the same Pokemon, battle overlay untouched, back in the field at 120.
- Rain, standing still: every picture is one of the original's. On the water a few of the pictures in between are
  new ones, since the Pokemon bobs up and down.
- Saving at 120 Hz: both copies valid; the only different bytes are one second of play time and its checksums.
- Long session: 7 min 20 s of walking, doors and menu in a city: same final position, 4 warps, no hang.

## Not checked
- The Retroid. Wireless (nothing to connect to in the test program).
- Sessions of hours.
- Other cutscenes with their own overlays: they stay at the game's own rate by design. The ones late in the story need a
  save just before them.
