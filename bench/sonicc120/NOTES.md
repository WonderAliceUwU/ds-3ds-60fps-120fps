# Sonic Chronicles 120: hand-over
Branch `sonicc-120` (worktree ds-60fps-sonicc-120). Everything is in games/sonicc: `GAME.md`, `caves/*.s`, `notes/build.py`
(writes codes.txt). 209 codes, one cheat, no wireless at 120.
After merging: `tools/codes.py xml games/sonicc` (cheats/, README and master.xml were not touched here).
Useful for other games:
- Scan RAM for words that move by exactly 1 in every step: finds step counters that run double at 120.
- Walk INTO walls and look for picture n+2 nearer to n than n+1: a short step can enter a wall and be put back for ever.
- Whole-frame joint animations: put the part of the frame in the low 12 bits and set flags 1 (blend) and 2 (last to
  first) at +8 of the joint file ("J AC"); the library blends by itself. Texture slides ("M AT") need a cave (anim.s).
- A fast ARM9 can break video players that read the card asynchronously (video.s).
Bench scripts (git-ignored): out/sonicc/t of that worktree (tl.py, smooth.py, shk.py, cnt.py, cave.py, win.py, drag.py).
