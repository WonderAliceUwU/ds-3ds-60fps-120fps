# Pokemon Y (3DS, 0004000000055E00, v1.0): 60 fps

## Current status (review of 2026-12-28, on the bench, against the player's dump)
**Not finished: there is nothing to install yet.** The patch exists only as `notes/p60.py`, which writes it into the bench emulator.
A mod folder (exefs/code.ips plus the patched CRO modules, with their hashes) has still to be made.

- Every hook site holds its original word in the player's dump (`p60.py` checks it): code 305 words, DllField 99, DllBattle 263.
- **Field: good.** Town walk 30 -> 60 pictures a second; walking and running (zone 0, two directions each) end on the same spot and pass the
  same positions as the original. The player's menu button screen goes from 23-28 to 40-53 changed pictures.
- **Battle: runs ahead.** 60 pictures a second, but the opening of a wild battle is faster than the original: the player's Pokemon stands on the
  field about 80 VBlanks (1.3 s) early after some 8 s. The gap starts before the first text (falling leaves, grass) and grows at the texts and
  the throw. Do not release before this is even: `ab.py bs "NONE*600" b2 --sheet 24`.

## Not checked
A whole turn, moves, trainers, captures, evolutions, story scenes, shops, boxes, bicycle, skates, Lumiose taxis, Super Training, Amie.

## How to get a bench state from nothing (about 5 minutes)
1. `drive.py boot n0 "NONE*300,MASH:A*2400"`, then `MASH:A/START`; the name keyboard needs touches: Q = `T40_110`, enter = `T258_110`.
2. In the first room X, SAVE (`T80_120`), A. Boot again, one A at the title: that state is `cont`.
3. `cont.py <out> <zone> <x,y,z>` opens any place. Characters are at tile * 18 + 9 (zone data, +0x28 of each 0x30 record).
4. Tall grass: `cont.py k0 263 477,36,1881 400`, then `enc.py k0 "NONE*10" "LEFT*60,RIGHT*60" ba` and `batstate.py ba_pre "RIGHT*60,LEFT*80" bs`.

The player's place is at 0x08C670AC (x) and 0x08C670B4 (z), floats.

## Lessons
- `ab.py` stops a VBlank that takes over 20 s: more than four benches at once make it fail with "child failed". Repeat it alone before blaming the patch.
- Battles stall when nothing is drawn: judge their timing only with every picture drawn (no `--draw`).
- On recent macOS run `games3ds/tools/prepare_core.py` on the core first.
