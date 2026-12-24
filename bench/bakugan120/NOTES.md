# Bakugan Battle Brawlers (DS): 120 fps by uncapping? NO (fixed step)

Measured on the Mac with WideMelon 120's core (`widemelon-120/tools/host`), player's save, state saved at x1
in the park's first throwing tutorial (Dan), no cheats. Nothing committed, no files in the repo.

- Native 60 fps, 1 VBlank per step: at REFRESH=1 every image changes (60/60 a second during the throw).
- `OS_WaitVBlankIntr` (ARM) at 0x02007230 (mov r0,#1; blx 0x020004FE; mov r0,#1; mov r1,r0; bl OS_WaitIrq 0x02004828).
- At REFRESH=2 ARM9X=4 the game already steps every 120 Hz VBlank: 120/120 different images a second.
- Global step counter (fx32, +0x1000 per step): 0x022F76C0 (copy at 0x022F7720). 60 steps/s at 60 Hz, 120 at 120 Hz.
- Ball position 0x022F2238 (= 0x022F2240), speed 0x022F2244 (decays by a fixed factor per step).
  Same throw: the per-step value sequence is identical at both rates (448877, 106264, ..., -247888),
  but it reaches each value in half the real time at 120 Hz (120 Hz t=1.4 s == 60 Hz t=1.8 s;
  120 Hz t=2.0 s == 60 Hz t=3.0 s). The ball stops ~1 s earlier and the tutorial runs out sooner
  ("Uh oh... try throwing again!" at ~5 s at 120 Hz). => double speed.
- Swipe input is also per step: a swipe timed for 60 Hz frames does not register as a throw at 120 Hz.
- A real 120 fps would need a physics/timer patch (speeds /2, per-step decay -> sqrt, timers x2, swipe
  thresholds): out of scope unless the player asks.

# 2026-12-23: 120 fps codes, first version (branch bakugan-120, commit 0c043dc, not pushed)
- games/bakugan120 (GAME.md has the design, addresses and checks). Not tried on the Retroid.
- The player needs: ARM9 on automatic; start the game from its save. An older saved state plays at 60 until the next scene.
- Pending: 3D on both screens (types 2-4) at 120, scrolling 2D layers, later stylus, a wireless field, two players' Bakugan on one card.
- Tools: bakugan-120-tools/. They run from <worktree>/out/bakugan120/t (git-ignored; the scratchpad was wiped once). Core with hooks in h/,
  OpenGL host in gl/ (needs mkds-120-tools/pilot.h and a "FILE* gTrace" in stubs.cpp). States st/h_*: x1, only the shorter heap (heap.txt).

# Second version (branch bakugan-120, commit 374c9ad, not pushed)
- Done: 3D on both screens 30 -> 60 per screen (hardware limit), 2D layers, later stylus (fixed line, same throws), wireless off switch.
- Traps useful for other games: a loop that starts again is not a turn; new sprites must wait for the real picture; layers and sprites
  must round alike; a late picture in between must be dropped; run a flash test (long.py, menus.py) against the original too.
- States made with an older build of the codes may crash. Not tried on the Retroid.
