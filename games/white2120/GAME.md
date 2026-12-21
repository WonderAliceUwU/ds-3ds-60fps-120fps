# Pokemon White 2 at 120 fps (WideMelon 120)

Game ID `IRDO 012AF769`. **Generated**: `.venv/bin/python games/black/notes/build_codes.py white2 4`, from
`games/black/caves/field.s` with White 2's addresses (`games/white2/caves/addr.s`). How it works, the table of
VBlanks and the behaviour without the 120 Hz register: `games/black120/GAME.md`.

## Current status
- 2026-12-21: first version (561 codes, 19 parts). Measured on the Mac only. **Not on the Retroid yet.**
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

## Not covered (compared with Black)
- **The 60 fps patch does not have it either:** `anim.s` (smooth 3D animation of the cutscene where the
  first partner is picked). Its arm9 addresses have not been looked for in White 2. It plays as in the original.
- **Covered by the same code but not tried** (no save that far): wild encounters, bicycle, large cities (time for
  the extra draws), surfing, later cutscenes, soft reset, menus. A save further in the story would allow it.
