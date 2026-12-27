# Shared 3DS bench

Written on 2026-12-26 for the Ace Attorney games at 120. Git holds only this page, the patch and the two build scripts. `src/`, `azahar/` and `venv/`
are made on each computer and ignored. On a new Mac (Apple silicon, with cmake and ninja): run `build-rf.sh`, then `games3ds/tools/prepare_core.py`
on the dylib, and create `venv/` with `python3 -m venv`.

| Path | What |
|---|---|
| `venv/` | Python 3.9 with numpy, pillow, capstone |
| `azahar/azahar_rf_libretro.dylib` | **Use this one.** The emulator at the commit of the app on the Retroid (azahar-rf-framegen `81734a133`), software renderer, plus `azahar-rf-bench.patch`: forced refresh (1x-4x), every VBlank presented, memory watchpoints, direct page table |
| `azahar/azahar_libretro.dylib` | stock Azahar 2127.1 (60 VBlanks a second only) |
| `azahar/azahar_debug_libretro.dylib` | 2127.1 with watchpoints (the rf core has them too) |
| `build-rf.sh`, `build-debug.sh`, `src/` | how the cores were built (after a build, run `games3ds/tools/prepare_core.py` on the dylib) |

## Use it from a checkout
```bash
B="$PWD/games3ds/tools/bench"   # or one shared copy for all checkouts
mkdir -p out roms && ln -s $B/azahar out/azahar && ln -sfn $B/venv .venv
cp -c "<folder with your games>/<game>.3ds" roms/
```
`games3ds/tools/emu3ds.py` and `prepare_core.py` must be the versions of branch `claude/aa6-120-cf7b54` (or later): copy those two files if your
branch has older ones. `roms/`, `out/` and `.venv/` are ignored by git; add `.venv` without slash if git shows the link.

```python
emu = Emu3DS(rom, savedir="out/<game>/save_<tag>/save", core="rf", vblank_mult=2)  # 2 = the display at 120 Hz, 1 = the console
emu.draw(False)                  # no triangles: 100-250 VBlanks a second instead of ~20
emu.watch(addr, 4, frames=60)    # who writes it
```
- **Always give a `savedir` of your own**: without it all sessions share one emulated SD card.
- One `run`/`step` is one emulated VBlank: 1/120 s at `vblank_mult=2`. `games3ds/aa6/notes/aa6.py` has a class where a step is always 1/60 s,
  so that original and patch are compared at the same moments; its tools (`dual.py`, `survey.py`, `rates.py`, `counters.py`...) are easy to port to
  another MT Framework game (Dual Destinies' scripts were the model).
- States of the rf core load at either refresh, but not in the stock core, nor the other way round.
- Turn `draw` on 5 VBlanks or more before a picture in a game of 30 a second, or one screen shows garbage.
- The Mac has 8 cores and other sessions use it: 2-4 emulators at once at most.

## Learnt with Spirit of Justice
- Write a patch over a loaded state **before the first frame** (compiled code does not change). `AA6.load` in `games3ds/aa6/notes/aa6.py` does it.
- The core runs with deterministic async operations; `AZAHAR_HOST_ASYNC=1` in the environment turns that off. Movies are read in host time: judge their
  speed only in real time (`games3ds/aa6/notes/boot.py`).
- Pictures cost much more than running without them: measure with memory and script logs first, a few pictures at the end.
- Two processes must not share a `tag`/`savedir`.
- For Apollo Justice, the Trilogy and Layton vs Phoenix Wright: read "Lessons" in `games3ds/aa6/GAME.md`. First find out which engine the game has
  (`sMain`, `mMaxFps` as text in code.bin = MT Framework: the scripts port almost as they are; otherwise only `emu3ds.py` and the method do).
