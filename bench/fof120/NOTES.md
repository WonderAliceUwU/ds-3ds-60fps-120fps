# fof-120 hand-over (9912095, branch fof-120, worktree ds-60fps-fof120; not pushed or merged)
- Step 1 proof: 18c05d7 (F=2 byte identical to the delivered codes). Later commits change F=2 on purpose (bugs of both rates).
- After merging, someone must run tools/codes.py export (or xml for games/fof and games/fof120): cheats/, README table and master.xml were NOT regenerated here, so the public 60 fps page is still the old one.
- Reusable: games/fof/notes/rates.py compares the pace of every RAM word, original vs patch (finds forgotten counters). Only ROM/SAVE paths and code paths are game specific.
- Lessons: deliver collision events only on the pass before a logic tick; spread moves of actors without physics; if 0x04FFFA80 does not read 2, count each VBlank as 2 steps, so F=4 codes give correct 60 fps anywhere.
- Engine draws 3D on both screens in alternate frames in city/boss levels: 60 new images/s per screen at 120.
- Not tested: Retroid, web attacks, minigames, multiplayer, most levels past their start, saving.

## Update 2026-12-22 (second round, branch fof-120)
- The first version (commit 9912095) and the published 60 fps codes are superseded: they crashed in Survival (codes sat in the game's heap). After merging, regenerate `cheats/` and `master.xml` with `tools/codes.py xml` for games/fof AND games/fof120.
- Lessons for other games: (1) "zero in every dump" is not free memory; start-up code (.init static initializers) is a safe cave. (2) Do not nest a game.json "guard" around codes that have their own 5xxxxxxx...D0: melonDS turns them on again and the game can crash at power-on. (3) The start condition must be a word with a meaning (here a PXI callback), checked in DeSmuME and melonDS. (4) With wireless on, do not ask for 120 Hz: the parent sends one exchange per VBlank and the other console runs too fast.
- WideMelon 120, for whoever owns it: local wireless with a game at 120 Hz loses the step between consoles (Wifi.cpp run-ahead). Not a fault of one game; other games' 120 codes should leave 0x04FFFA80 at 1 in wireless.

## Update 2026-12-24 (menus stage, branch fof-120, 041b767)
- Menus, mini-games, loading signs and fades now drawn at 120 (60 codes too: same sources). After merging run `tools/codes.py xml` for games/fof AND games/fof120.
- What worked: put the menus on the gameplay clock (logic on ticks, 3D animation by share) and spread only the drawing: path camera, sprite lists, brightness. New file games/fof/caves/screen.s.
- Lessons: (1) sprites: match at the engine's list (shape pointer), same list place first, then nearest; a bar of equal pieces was matched with its neighbours. (2) Swapped digits are not a move: check that the old place is empty. (3) "Moved" flags that the engine clears after each update must survive the passes in between. (4) A list search on every step costs time in DeSmuME at x1: try the same place first.
- Checks worth copying: every original step must appear pixel-equal and on time in the new run; and in each pass all moving sprites must stand at one same share of their step as the 3D.
- Left at the original's rate: frame animations (title spider, hexagon icons), texts, videos. Wireless stays at 60. Not tried on the Retroid.
