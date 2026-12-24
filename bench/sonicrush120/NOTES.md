# Sonic Rush 120 fps: hand-over
Branch sonicrush-120, commit 6a158a6 (codes as in f375160, tried on the Retroid by eye: very smooth; not pushed, not merged; export and README table not run). Details: games/sonicrush120/GAME.md.
- Engine-level: the 3D command stream is recorded in the logic and sent twice (averaged, then real); backgrounds, OAM, per-line scroll and water line averaged. All acts and bosses share it.
- fc575a7 was tried on the Retroid and shook; fixed since (f375160 tried by eye, very smooth). Ends of acts, boss defeats, Blaze and wireless not played.
- sonicrush-120-tools/: the core as a Python module (capi.cpp + wm.py, with exec/memory hooks that need a patched ARM.cpp/CP15.cpp), RAM comparison per step (cmp.py), picture comparison (img.py), odd half-way pictures (half.py), long runs (long.py). They expect a scratch folder layout (repo, st/, h/): adjust.
## For siblings
1. ARM9 x4 + stm blocks to a full GX FIFO: the emulator's 64-entry stall queue overflows and drops commands (broken 3D at x4, perfect at x2). Check GXSTAT "less than half full" before each block of 24 words.
2. A guard on an overlay's middle or end can stay true after a shorter overlay loads over it. Use its first word.
3. If you run the game's VBlank work twice per step, keep the sound driver's part once, and copy back loop flags it changes.
## Buttons (2026-12-23)
- Press to first picture: original 29.3 ms, 120 at first 18.8, now 13.6-16.7 (x4). INPUT in caves/frame.s delays the start of the step by the time the last steps left free (48 lines of margin). Other games that draw half way in the same step can do the same.
- ARM9 x1: many steps have no picture in between (zone 8 almost all). Use x2 or more. Count pictures at x1 in your game too.
- lat.py needs a hook in the core that changes the keys at a given line (wm_keyat; a few lines in GPU::StartScanline).
## The shaking (2026-12-23)
- Cause: the ground's scroll registers hold only camera & 7, the rest is in the map copied to VRAM. Half-way scroll without a half-way map = ground several pixels off at each tile. Check this in any game with a streamed map.
- Counting new pictures does not find it. exact.py (ground, sprites, 3D against registers + VRAM), par.py (parallax per line), half.py (pictures unlike both neighbours) do.
- Do not average what is recycled or put away: tunnel parts, digits, boss parts. Limits: 64 units in 3D; a sprite move over 8 px must go on from the last one.
- When recording 3D commands, send only matrices live. Vertices outside BEGIN still make polygons.
- Registers the logic writes directly are lost in the second VBlank work of the step (dirw.py lists them).
- Menus, map, title, special stages and last stage are at 120; credits and wireless at 60.
## Automatic ARM9 and saved states (2026-12-23)
- wm_cfg(0,0) in the bench = automatic (x2 at 60, x4 at 120). flow.py (power-on to an act, pause, restart), die.py (lives, random speed changes), sst.py (states).
- DisplayRefresh is not in WideMelon's savestates. Codes that write 0x04FFFA80 only when their own field changes can stay at 60 Hz and half speed after loading a state. Write it in every step. Worth checking in the other 120 games.
- The app writes its real speed every 240 frames to Android/data/<app>/files/speed.txt: Hz, ARM9 speed, frames/s, work per frame.
- Vulkan's automatic frame skip (default) repeats the 3D when the app is half a frame late: 3D one picture behind the 2D.
