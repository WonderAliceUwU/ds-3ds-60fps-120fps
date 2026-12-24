# sm3-120: Spider-Man 3 at 120 fps (done, 2026-12-22)
- Branch `sm3-120`, last commit 012d425. Not merged, not pushed. On top of dd98b81 (first 120 version).
- Codes: `games/sm3120/codes.txt` (986, 120) and `games/sm3/codes.txt` (965, 60, also changed), from `games/sm3/caves/*.s`
  with `games/sm3/notes/build_codes.py 2|4`. Status and measurements: `games/sm3120/GAME.md`.
- New: blended poses (`caves/pose.s`), thrown objects (`gate30.s`), push of a hit (`stagger.s`), `notes/bosses.py`, `notes/poses.py`.
- After merging: run `tools/codes.py export` (README table, left untouched here) and `tools/codes.py xml games/sm3` +
  `games/sm3120` (master.xml is git-ignored, only in the main checkout).
- Not measured: bosses while the hero fights back, later missions to the end, minigames, anything on the Retroid.
- Useful for other games:
  - jerky animation with smooth movement = baked poses held for n steps: blend them where they are applied, reach
    the new pose in n steps (no look-ahead), so whole steps stay bit-identical;
  - contact checks at finer steps find the target sooner: what bursts or pushes "away from the centre" can change side;
  - a state change that zeroes a speed "one step after" a hit cuts the movement by n;
  - "the AI is random" hid a real bug: list hit times per start and seed, not averages;
  - after scaling, list every ldr/add #1/str and classify it; play time and best times saved in steps.

## Web lines (2026-12-22, on top of 0b28641, last commit of `sm3-120`; not merged, not pushed)
- `caves/web.s`: 1075 codes at 60, 1096 at 120. `export` and `xml` not run (left for the merge). New `games/sm3120/notes/weblines.py`.
- Cause: the line's ends are attachment points read by animation frame (time >> 2) added to a position that moves
  every step: a saw. Fix: point between two entries by the quarters of the animation time.
- Not tried on the Retroid; two-hand lines and lines to a held enemy patched but not seen in a test.
- Useful for other games: after blending poses, look for attachment tables read by whole animation frame (ropes, held
  things, trails), and look at the first and last steps of what appears.

## Menus, title, pause, scenes at 120 (2026-12-24, on top of cfd9ef3; not merged, not pushed)
- `caves/half.c` + `caves/halfhooks.s` (F = 4 only, block at 0x023D4000-0x023D7000): 1642 codes at 120; the 60 code is unchanged (1075).
- `export` and `xml games/sm3120` not run (left for the merge). Not tried on the Retroid.
- These screens are only sprites, at 60 steps/s: each step shows the last step's sprites half way, then the real ones.
- In play the only UI part below 120 was the web sight at the stylus (touch gated at 30): now read in every step.
- Left: fades, selected item colours, loading animation, panels that pop in.
- Tools in `sm3-120-tools/` (they need the core as a library, as in `lyoko-120-tools`). Measure with REFRESH=0: forcing 120 Hz makes menus look twice as fast.
- Useful for other games:
  - match sprites by who draws them (object + part, text + letter), not by list position; use the whole drawing's place;
  - a fast big drawing uncovers parts whose tiles are not loaded: no half picture for that screen in that step;
  - y has 8 bits: what leaves below comes in above if it is not hidden;
  - drag the stylus slowly in play: a pointer behind a 30 Hz touch gate is easy to miss.
