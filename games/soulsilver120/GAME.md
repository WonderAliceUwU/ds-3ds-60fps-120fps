# Pokemon SoulSilver (USA) at 120 fps (WideMelon 120)

Game ID `IPGE 2D5118CA`, same ROM as `games/soulsilver/`. `codes.txt` is a copy: the sources and the build
script are in [WideMelon 120's repository](https://github.com/WonderAliceUwU/widemelon-120fps/tree/android-120hz/mods/soulsilver-120)
(`mods/soulsilver-120/`). Rebuild there, copy `codes.txt` here and run `tools/codes.py export`.

## Current status
- Overworld only: steps, animations and waits divided by 4 instead of 2. Battles, menus and events stay at 30.
- On a Retroid Pocket Duo in its high performance mode (2026-12-21): 120 frames a second walking indoors and
  outdoors, at the original's walking speed. Needs the ARM9 at x4 (automatic does it).
- Not checked: jumps and ledges, the bicycle, surfing, emotes, saving, long sessions.
- Measurements: `docs/refresh-120hz.md` in that repository.
