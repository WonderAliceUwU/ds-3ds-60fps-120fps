# Ben 10: Protector of Earth (AWOE F20C5776) at 120
Branch `ben10-120` (worktree `ds-60fps-ben10-120`), `games/ben10120/`: all addresses and checks are in its GAME.md. Measured on the Mac only.
- Native 60, one step per VBlank: no 60 patch needed. At 120 each step draws the whole scene twice with the game's own code, half way and real.
- Objects are really moved half way during their draw and put back: hooking getPosition alone missed raw readers (hero shook 1 px).
- Menus with 3D on both screens: the low bit of the step counter 0x021D85D4 chooses the screen, for the draw functions and at the VBlank.
- The attract demo is a free logic test: camera by step equal to the original for 2537 steps.
- Codes that patch one address twice under exclusive conditions: codes.py calls it a duplicate; write one as two 16-bit halves.
- game.json needs "blocks": true, and no conditional block over 16 words, for `codes.py check` to pass.
- Emulator widescreen: scenery is 2D, stays 4:3. A wide 2D patch would be needed (as Sonic Rush).
- Not done: device, areas after the first, bosses, wireless; small doubts in GAME.md "To do".
Tools: `ben10-120-tools/` (scripts, capi.cpp, states/). play.py bot and flashes, logic.py RAM by step, demo.py, lat.py delay, taps.py, lost.py steps lost, glt.py OpenGL, wide.py.
