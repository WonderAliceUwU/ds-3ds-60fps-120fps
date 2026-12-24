# Workshop notes and scripts of each game

What each work session learned and the scripts it measured with. For the general tools start at `docs/METHOD-120.md`, `tools/wm.py`
and `tools/bench120.py`: they gather the checks that worked best here.

- `NOTES.md`: working notes, newest rounds last. They tell the state of that day (branches, "not merged"); `games/<g>/GAME.md` has the current one.
- `tools/`: scripts **as they were used**, kept as examples, not a library. Terse, tied to one game's addresses, and they expect a folder with
  `repo` (this repository), `st/` (states), `o/` (output) and the built core next to them. `<repo>`, `<work>` and `<path>` stand for folders
  that were removed. No ROM, save, state or picture of a game is here.

Good ones to read before writing your own:

| To | Read |
|---|---|
| reach any level | `spongebob120/tools/jump2.py`, `lyoko120/tools/jump.py`, `fof120/tools/`, `games/nsmb120/notes/host_checks.py` (`state`) |
| compare all of memory step by step | `games/nsmb120/notes/host_checks.py`, `ben10120/tools/logic.py` |
| find shaking, in 2D and in 3D | `lyoko120/tools/shake.py`, `spongebob120/tools/p4.py` |
| find one-refresh flashes | `lyoko120/tools/flash.py`, `bakugan120/tools/long.py` |
| see where it falls to 60 | `lyoko120/tools/botsec.py`, `ben10120/tools/lost.py` |
| prove the heap has room | `spongebob120/tools/final_heap.py`, `spongebob120/tools/final_load.py` |
| random touches | `plat120/tools/rndt.py` |
| find counters that run double | `sonicc120/tools/cnt.py`, `ie123-wide/tools/ramf.py` |
| find a player who trembles, or a floor that jerks | `sonicc120/tools/shk.py`, `sonicc120/tools/smooth.py` |
| compare tap and drag windows (difficulty) | `sonicc120/tools/pow.py`, `sonicc120/tools/drag.py` |
| 3DS: walk both versions and compare, time per VBlank | `ie123-wide/tools/walkcmp.py`, `ie123-wide/tools/walkdif.py`, `ie123-wide/tools/cost.py` |
| 3DS: put new code over an old state, show any script picture | `ie123-wide/tools/ov.py`, `ie123-wide/tools/pic_hook.py` |
| OpenGL and widescreen | `lyoko120/tools/gl.py`, `lyoko120/tools/wide.py` |
