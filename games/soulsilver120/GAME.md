# Pokemon SoulSilver (USA) at 120 fps (WideMelon 120)

Game ID `IPGE 2D5118CA`, same ROM as `games/soulsilver/`. `codes.txt` is **generated**: edit `caves/*.s` or
`notes/build_codes.py`, run `.venv/bin/python games/soulsilver120/notes/build_codes.py`, then `tools/codes.py export`.
`gate.s` and `battlegate.s` are the 60 fps code's, read from `games/soulsilver/caves/`.

## Current status
- Overworld only: steps, animations and waits divided by 4 instead of 2. Battles, menus and events stay at 30.
- On a Retroid Pocket Duo in its high performance mode (2026-12-21): 120 frames a second walking indoors and
  outdoors, at the original's walking speed. Needs the ARM9 at x4 (automatic does it).
- Not checked: jumps and ledges, the bicycle, surfing, emotes, saving, long sessions.

## Measured
Walking in the Pokemon Center, on a computer with WideMelon 120's core:

| | ARM9 | Different images a second | Tiles walked in 0.9 s |
|---|---|---|---|
| Original | x1 | about 30 | 6 |
| 60 fps patch | x2 | 60 | 6 |
| This one | x4 | 120 | 6 |

- Outdoors (Vermilion City) the route is the same as the original's too. With the ARM9 at x2 the steps do not fit, and the
  load check (`caves/load.s`) goes back to 30 most of the time.
- On the Retroid, high performance mode: 120.0 frames a second, about 7.1 ms of work a frame of the 8.33 there are (95 %
  under 8.8, so the margin is thin). In its limited mode it reached 80 with an older emulator build; not measured since.
