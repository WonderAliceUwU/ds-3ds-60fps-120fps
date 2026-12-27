# SpongeBob SquarePants: The Yellow Avenger (Europe) at 60 fps

Game ID `AS9X 92455D59`, native 30. `codes.txt` is **generated**: `games/spongebob120/notes/build_codes.py --60`.

## Current status
- 2026-12-26: **second version: the game itself takes 60 steps a second**, one picture each. Same caves as `games/spongebob120` (`steps.c`,
  `steps.s`) built with `T = 1`; method, addresses and lessons are in that game's `GAME.md`. Measured on the Mac only, in WideMelon's core.
  **Not tried on a device.**
- It takes 4 KB of the game's heap. The first version (30 steps and a picture made in between, commit 67fa3ff) took 128 KB and stopped with
  "An error has occurred" on the way to Rock Bottom: confirmed at ARM9 x4, x2 and x1, a request of 7228 bytes failed.
- **The codes must be on when the game starts.** States saved with other codes, the first version's too, break: enter from the game's save.
- Never on together with the 120 codes: same memory, same hooks.
- To do: try it on the Retroid; the other touch-screen games, the story.

## What differs from the 120 build
- A VBlank is 1/60 s, as the game's clock has it: the clock is not touched, `WALK` is always on, no register is asked for 120 Hz.
- `K` = 2 steps per step of the original: physics 0x444, half of a push added, timers one step of two, drops, milk and falling water by 2.
- Three chances taken once in each step are half as likely: 0x0203BFDC, 0x0206720C (1 in 60, now 120), 0x02177DA0 (1 in 8, now 16, overlay 47).
  The 120 codes have them too, four times less likely.

## Tests (2026-12-26, on the Mac; `SB60=1` and the tools of `bench/spongebob120/tools/steps/`, states by `mk60st.py`)
| Check | Result |
|---|---|
| Restaurant District to Rock Bottom, state of the player (`goto.py`), x4, x2, x1, automatic | loads; least free 129 KB, as the original |
| the same door made to lead to the 36 area numbers | 32 load. The other 4 were tried in the original too: 9, 11 and 15 stop, 14 does not load. Number 13 is not a place to play: 30 steps in both |
| ten trips in a row (`cyc.py`) | no failures, 160 and 412 KB free after each, as the original |
| power-on to play, x1, x2, automatic (`pw3.py`) | reached, 60 steps but in loads |
| 28 areas and 4 states of the player, 8 s of random play (`fin28.py`) | 59 to 60 steps, worst second 57. The five with fewer pictures repeat them in the original too |
| ARM9 at x1 (`st.py cost`, 6 areas) | 57 to 60, Kelp Forest 49; at x2 all 59 or 60 |
| jumps, original / codes (`st.py move`) | full 2.32 / 2.36, short 1.29 / 1.28, running 1.74 / 1.79; walk 1.32 / 1.28; indoors 0.96 / 0.96 |
| physics bodies of 28 areas, 6 s without buttons (`bodies.py`) | the same within 0.15 |
| pictures of 28 areas, 4 s without buttons (`pics.py`) | alike but for a pixel of camera height with Manray and the free course of the fights |
| timers by steps (`cnt.py`) | 4 timers, all slowed (`LESS`, `MORE`); the others are matrix stacks, lists and queues, once a picture. A gong's 15 counts last the same |
| the three chances, in 40 s (`odds.py`) | gongs 99 / 126 (120 expected), sound 15 / 19 (20), light 159 / 159 (150) |
| milking: fall of a drop, milk (`fall.py`, `milkn.py`) | 17.0 / 17.0 steps; 59.8 / 59.8 pulling fast, 67.9 / 66.9 slowly |
| letters of the story (`txt.py`) | one each 4/60 s in both |
| waterfall (`flow.py`) | 7.3 pixels a 1/30 s in the original, 7.8 here (it moves in whole pixels) |
| wrong divisions, pictures A B A (`divrace.py`, `twitch.py`) | none of 370,000; the same as the original's |

Not checked: a device, other emulators, OpenGL, wide pictures at 60, the other touch-screen games, counters inside the overlays of story
scenes and touch-screen games (they never ran in the 28 areas), the story from beginning to end.
