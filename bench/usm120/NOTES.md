# Ultimate Spider-Man (AUSE 09CD33CA): hand-over
- Branch `usm-120`, folder ds-60fps-usm-120. Sources games/usm/caves, codes games/usm120/codes.txt (739 codes, 24 parts).
- The original ALREADY runs at 60 steps and 60 pictures/s: no 60 fps code (games/usm/codes.txt empty on purpose, export skips it).
- 120: NOT a rescale. Logic stays at 60, an extra real 3D picture halfway between steps. Buttons read at 60. Player should know.
- Merge: nothing outside games/usm and games/usm120. export/xml not run.
- Reusable lessons:
  1. An extra 3D send must not overlap a cartridge DMA (the SDK halts): use the game's own streamer hold/release.
  2. ARM9 x3/x4 + a sound thread: the SDK's divider restore does not wait, so divisions go wrong, also without codes. Fix: wait
     for busy at the end of CP_RestoreContext (6 words, `div_ready`). Other games with random crashes at x4 may have it.
  3. games/usm120/notes/host_steps.diff adds keys, memory dumps and raw frames by game step to the host: exact comparisons.
  4. Short scenes missed both crashes, random keys for 1 min per level found them.
- Not checked: device, levels after 17 %, wireless, saving, touch gestures. A later save would open more.

## 2026-12-23: button delay
- Branch usm-120, main merged in first. 967 codes, 31 parts. Export/xml not run, so the public files in cheats/ are the old ones.
- ms from press to first changed picture: original 42-59, first 120 version 34, now 17 (x4), 17-26 (x2), 26-33 (x1). Y 26, stylus 34-42.
- Two ideas for the other games: (a) halfway picture inside the step, whole one in the second refresh (as Mario Kart DS), (b) NEW: read the buttons at
  scanline 0, not right after the VBlank. The emulator renews them there, 71 lines later. Saves 8 ms if the step has time to spare. Sleeps
  on the VCount interrupt (`late_buttons` in games/usm/caves/frame.s). No use for X, Y and the stylus (ARM7).
- Compare memory with games/usm120/notes/same_state.py (stops the game between two steps): exact, no false differences.

## 2026-12-23: menus, comics and the whole game at 120
- Branch usm-120, commit 8c11599. 1444 codes, 46 parts. Export/xml not run.
- Caves and data moved to 0x023D9000-0x023EA4F0: ARM7 heap in main memory, never used (156 KB free, 0x023D8B54-0x023FF000). Probably free in other
  SDK games too: check the arena words at 0x023FFDA0 (lo) / 0x023FFDC4 (hi), entry 1.
- NEW codes at OLD cave addresses freeze save states made with the old codes (thread waits inside a cave). New addresses avoid it.
- Menu animations at 30/s: spread over 4 refreshes, not 2. Sprites matched by drawing object (hook the draw functions, not OAM).
- Not at 120: screen fades (16 hardware levels, one per step), drawings that are redrawn (title swing, explosions).
- Not checked: Retroid, comics and levels after 17 %. Wireless stays at 60, left out on purpose.

## Webbed enemy + up = flies (Dec 23): the original's own move
"Web pull": hold Y to web, up while webbing. Same in the original, 0480dd7 and 8c11599, step by step. Codes unchanged, nothing to import.
Figures in games/usm120/GAME.md ("Webbed enemies that fly"); new scenes `pull` and `pulls` in host_scenes.py.
0x02143928 = level number: written in the level menu it opens any level without touching the save.
