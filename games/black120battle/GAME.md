# Pokemon Black: battles at 120 fps (WideMelon 120)

Optional add-on to `games/black120/` (same ROM, game ID `IRBO 106820A5`): delivered inside its cheat (`"joins"` in game.json). **Generated** by
`.venv/bin/python games/black/notes/build_battle.py black` from `games/black/caves/battle.s` and `addr.s`; never edit
`codes.txt`. White 2 (`games/white2120battle/`) uses the same source. Rebuild it after any change in `field.s`: it
jumps into that cave.

## Current status
- 2026-12-24: rebuilt for the menus folder (`games/black120menus/`): the overworld, battles and menus folders must come from the
  same build. With that folder the 2D of the touch screen goes half way too.
- 2026-12-22: first version (641 codes, 22 parts; White 2: 708, 24 parts). Measured on the Mac only, in WideMelon 120's
  core. **Not on the Retroid yet**: speed there and feel are unknown. `codes.py export` not run (shared files).

## How it works
- The original battle steps **and** draws 60 times a second. Its logic is not touched: the main loop still turns 60
  times a second, and at 120 Hz a turn lasts two VBlanks. In its turn the battle draws the picture half way between the
  previous step and the new one; in the middle of the main loop's wait the cave draws the new step itself. No
  look-ahead: a step is seen half a turn (8 ms) later.
- So order of turns, damage, random numbers, texts, animation length, sound requests and button presses need no patch.
- Half way: camera, background animation (sky, water), Pokemon and trainer sprites (place, size, rotation, shadow),
  particles, and the places of the 2D sprites on both screens (health boxes, balls, cursor). All of it is put back
  before the logic runs again.
- Entry: every battle comes from the field. `b_entry_draw` takes the field's draw entry, only when it holds the
  overworld cave's value, and hooks the main loop's wait (0x020051A0). That wait patches the draw block of the battle
  overlay, only over its two original words. Nothing is written to a table while an overlay loads (that once froze a
  battle on its first move).
- Without register 0x04FFFA80 (another emulator, or 120 Hz off) the battle draws as in the original.
- L+R+START+SELECT in a battle goes back to 60 Hz before the game resets.
- Memory: cave 0x023D8000 (limit 0x023DA000), variables 0x023DA000-0x023DBFFF, particles 0x023D0000 (600 of 48 bytes).
  All zero without codes in every state of both games that was checked.

## Traps found
- **After a turn that ran past its VBlank there must be no second picture.** Its buffer swap is still pending, so a second
  draw waits for the next VBlank and leaves the loop half a turn out of step for good. The upload of a move's
  particle textures only runs if VCOUNT is 192-200 (White 2 0x021E65DC), so it never ran and the battle waited forever.
- A sprite's flags (MCSS +0x140: hidden, alpha...) must keep the previous value in the half-way picture, because the
  palettes on screen are still the previous step's. Otherwise a sprite that blinks shows one black picture.
- Random numbers depend on when things happen: ARM9 x2 and x4 give different battles in the original too. Compare
  only runs with the same ARM9 speed.

## What stays at 60, and why
- Pokemon sprite drawings and particle textures: they are drawings, at their own rate.
- Filling of the health and experience bars: painted in tiles, a pixel at a time. (The boxes' slides are at 120.)
- Texts, fades, colour flashes and the touch screen's background: 2D registers and palettes written once per step.
- The first picture after a slow turn (loading): repeated instead of drawn.

## Measured (WideMelon 120's core)
| What | Result |
|---|---|
| Different pictures while the camera or a move is moving | 26-30 in a quarter of a second; 13-15 at 60 |
| The 60 pictures inside the 120 run | Black 40 of 40 (one 0.01 off), with a new one between each two; White 2 38 of 40 in a move: the first has particles, the other was a slow turn |
| Camera in a turn, Black, same ARM9 speed | same path; 24 of 25 values seen (the other falls between two samples, at 60 with ARM9 x2 too) |
| Battle turns a second | 60 at ARM9 x4 and x2, as at 60 |
| Second picture skipped during a turn of battle | 0 of about 1125 turns, 8 moves, x4 and x2 |
| Longest draw, of the 263 lines of a picture | one against one: 31 (x4), 54 (x2); double and triple: 66 (x4), 118 (x2) |
| White 2: steps of the move animations | same order; at most 17 ms apart from the run at 60 |
| White 2: trainer double and triple, start to first menu | 0.1-0.2 s earlier in 17 s (loading loses fewer pictures) |

Black: wild battle from the field, two turns, run away, field again; a whole trainer double up to losing two
Pokemon (sent out again from the menu). Also, against the run at 60: switching, a ball from the bag, a rotation
battle with level up, and a triple battle up to choosing its orders (no whole turn). White 2 is in its GAME.md.

- Triple battle, as its order menu opens: the game itself drops for a moment to 41-44 turns a second at 60; at 120 it is
  48-50, with about 16 second pictures a second. Never more than 60 turns.
- How those were reached, in Route 7 (zone 337, stored as 348, at 117, 0, 259): story flags (save block 0x20100,
  from +0x27C) cleared so the trainer fights again, experience one point below the next level. Black puts a
  rotation trainer there; for the triple, a temporary ROM copy with byte 2 of trainer 607 (a/0/9/2) set to 2.

## Not verified
- The Retroid. Wireless, online and Battle Subway battles. A triple battle's turns in Black (a whole one was played in
  White 2, same source). Sound was not compared sample by sample.
