# Pokemon White 2 at 120 fps (WideMelon 120)

Game ID `IRDO 012AF769`. **Generated**: `.venv/bin/python games/black/notes/build_codes.py white2 4`, from
`games/black/caves/field.s` with White 2's addresses (`games/white2/caves/addr.s`). How it works, the table of
VBlanks and the behaviour without the 120 Hz register: `games/black120/GAME.md`.

## Current status
- 2026-12-21: first version (561 codes, 19 parts). Measured on the Mac only. **Not on the Retroid yet.**
- 2026-12-22: second round: wild battles, bicycle, surfing, cities, bridges, weather, menus, saving, soft reset, two
  later scenes, long session. No fault found, codes unchanged.
- `codes.py export` not run yet (shared files), as in black120.
- Only new address against the 60 fps code: buffer swap 0x02049AE4 (Thumb, from the main loop 0x02005176).

## Measured (WideMelon 120's core)
`HOST=<host binary> .venv/bin/python games/black120/notes/host_scenes.py white2` (new game from boot).
Images/s is the average of the scene, pauses included.

| Scene | Version | End x, z (tiles) | Worst difference | Different images/s | At 120 Hz | Same picture as the original |
|---|---|---|---|---|---|---|
| bedroom | original | 12.50, 7.50 | — | 24 | 0 % | — |
|  | 60 | 12.50, 7.50 | 0.00 | 43 | 0 % | 10 of 20 |
|  | 120 | 12.50, 7.50 | 0.00 | 80 | 100 % | 10 of 40 |
|  | 120, ARM9 x2 | 12.50, 7.50 | 0.09 | 80 | 100 % | — |
|  | 120 code, no 120 Hz | 12.50, 7.50 | 0.00 | 43 | 0 % | — |
| outside | original | 43.50, 751.50 | — | 30 | 0 % | — |
|  | 60 | 43.50, 751.50 | 0.00 | 50 | 0 % | 10 of 20 |
|  | 120 | 43.50, 751.50 | 0.00 | 90 | 100 % | 10 of 40 |
|  | 120, ARM9 x2 | 43.50, 751.50 | 0.00 | 90 | 100 % | — |
|  | 120 code, no 120 Hz | 43.50, 751.50 | 0.00 | 50 | 0 % | — |
| idle | original | 43.50, 751.50 | — | 30 | 0 % | — |
|  | 60 | 43.50, 751.50 | 0.00 | 30 | 0 % | 20 of 20 |
|  | 120 | 43.50, 751.50 | 0.00 | 30 | 100 % | 40 of 40 |
|  | 120, ARM9 x2 | 43.50, 751.50 | 0.00 | 30 | 100 % | — |
|  | 120 code, no 120 Hz | 43.50, 751.50 | 0.00 | 30 | 0 % | — |

- First trainer battle (also the first check of field -> battle for the 60 fps code): 19.87 s original,
  19.71 at 60, 19.61 at 120. The words where the field's tables were (0x021CA020, 0x021CA024, 0x021C9F28) are
  the original's in the battle at both rates. Battle at 60 Hz. After it the field and the next event run again.
- The long dialogue before that battle matches letter by letter in the pictures compared.
- 0x023DE000-0x023DFFFF is zero without codes in the field and in the battle.

## Measured, second round (2026-12-22)
Places the test games had not reached are entered with `games/white2120/notes/make_save.py`: it edits a save
(map, position, a team, the bicycle, badges), and the game itself loads it with CONTINUE. **Every place in the table was
reached that way**: the story flags are those of the start, so people and events there may not be the usual ones.
Zone numbers are in `host_scenes.py`. 120 Hz in 99-100 % of the frames.

| Scene | Original images/s | 60 | 120 | 120, ARM9 x2 | Worst difference (tiles) 60 / 120 / x2 | Same picture 60, 120 |
|---|---|---|---|---|---|---|
| grass | 35 | 58 | 114 | 114 | 0.06 / 0.12 / 0.12 | 10 of 20, 10 of 40 |
| bike | 28 | 43 | 77 | 77 | 0.25 / 0.50 / 0.50 | 10 of 20, 10 of 40 |
| surf | 33 | 52 | 96 | 93 | 0.25 / 0.25 / 0.25 | 20 of 20, 40 of 40 |
| castelia | 30 | 56 | 109 | 109 | 0.27 / 0.27 / 0.40 | 0 of 20, 0 of 40 |
| nimbasa | 30 | 59 | 118 | 118 | 0.12 / 0.12 / 0.12 | 10 of 20, 10 of 40 |
| driftveil | 29 | 57 | 114 | 114 | 0.06 / 0.09 / 0.12 | 10 of 20, 10 of 40 |
| opelucid | 27 | 54 | 106 | 106 | 0.12 / 0.12 / 0.12 | 10 of 20, 10 of 40 |
| undella | 31 | 52 | 94 | 94 | 0.06 / 0.05 / 0.12 | 10 of 20, 10 of 40 |
| skyarrow | 29 | 58 | 115 | 115 | 0.10 / 0.17 / 0.17 | 10 of 20, 10 of 40 |
| village | 19 | 36 | 68 | 68 | 0.06 / 0.09 / 0.09 | 13 of 20, 19 of 40 |
| tubeline | 27 | 54 | 106 | 106 | 0.06 / 0.12 / 0.12 | 10 of 20, 10 of 40 |
| rain | 30 | 50 | 89 | 87 | 0.06 / 0.12 / 0.12 | 10 of 20, 10 of 40 |
| ash | 20 | 37 | 71 | 71 | 0.06 / 0.00 / 0.06 | 10 of 20, 10 of 40 |
| forest | 30 | 50 | 89 | 89 | 0.06 / 0.09 / 0.12 | 10 of 20, 10 of 40 |

- castelia, 0 equal pictures: a few hundred pixels of the moving water. **The original without codes does the same with
  the ARM9 at x2**, so it is the emulator's faster loading. Standing still, 40 of 40.
- surf, 40 of 40: the pictures were taken after the player had stopped at the shore. Moving: 24 consecutive pictures,
  all different, one in four equal to the original's.
- Standing still in the rain, ash, falling leaves and by the sea: every picture is one of the original's.
- Wild battle on Route 19: same step, same Pokemon (7.27 s original, 7.20 at 60, 7.13 at 120: shorter loading). RUN, back
  in the field at 30.99 / 30.92 / 30.90 s. The battle overlay's memory is untouched.
- Menus: menu, party, back, save. Same pictures at the same times.
- Saving: the cartridge's save is byte for byte the original's at 60, 120 and 120 with ARM9 x2.
- Soft reset in the middle of a walk, title, CONTINUE, walk: same times; 60 Hz until the field.
- Later scenes, played with the game's own events: the catching lesson on Route 19 (walks, scripted battle, 105 s: battle
  from 14.27 / 14.22 / 14.14 s to 63.57 / 63.53 / 63.52 s), the meeting at the end of Route 19 and the entrance to the
  next town, and the closed tunnel's attendant. Dialogue and scripted characters in step.
  In that town the people who wander at random take other paths than at x1; the original at ARM9 x2 takes those same ones.
- Long session: 5 min 50 s of walking, doors and menus in a city: same final position, no hang.

### Making the save
`out/white2120/center.sav` (not in git): new game, first battle (route in `games/white2/GAME.md`), B through the dialogue
until the walk to the Pokemon Center ends, X, SAVE. Take the save out of the host's state: it is the 0x80000 bytes that
start 0x19404 before the last but one appearance of the player's name (0x1028FAE in the build used).

## Not covered (compared with Black)
- **The 60 fps patch does not have it either:** `anim.s` (smooth 3D animation of the cutscene where the
  first partner is picked). Its arm9 addresses have not been looked for in White 2. It plays as in the original.
- **Not tried:** the Retroid; wireless; sessions of hours; story scenes after the second town, as
  their events need the real story flags (a save of the player further on would do); drawbridge and
  inside of the undersea tunnel (the edited position lands outside the path or behind a closed event).
