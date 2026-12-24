# Pokemon Ranger at 120 (branch ranger-120)
- games/ranger120: codes for WideMelon 120. Not exported, README table untouched, not on the Retroid, not pushed or merged.
- Logic untouched at 60, one more picture half way. Details, measurements and what was not checked: games/ranger120/GAME.md.
- No games/ranger (60 fps): the original already runs at 60.
- To try on the device: ARM9 clock x2 or more, start from an in-game save, not from a savestate made with other codes.
  Look at: capture line and stylus, walking straight (75-120 pictures/s, whole-pixel scroll), menus, title, a capture lost by energy.
- Traps useful for other 2D games: the stylus ring is sampled per VBlank (twice as many samples at 120 Hz); half-way positions
  must be rounded like the scroll or the player shakes 1 px; a half-way picture that replaces a late real one must still
  move on what drawing moves on; the VBlank count of the ARM7 can come late.
- Input delay (press to first picture that shows it, 8 phases): original 41.0 ms, half-way picture alone 24.3, now 15.9.
  How, usable in any game with the half-way picture where logic + half-way drawing take well under one 120 Hz picture: do not start the step
  at the VBlank; halt until line ~2 of the next picture, then let the game read its input. Shown at the same VBlank, input
  8.3 ms newer. See LATER in games/ranger120/caves/frame.s. Traps: check-then-halt with interrupts off; go back to no wait when
  steps get slow; switch only with the stylus up; test tools see the real picture one step later.
- Averaging scales: something that appears after a step at full size flashes; skip the average when it shrinks over 4 times.

## Menus, title and upper screen (2026-12-24)
- Done on the Mac: every sprite and background offset of both screens half way, the title's 3D, sparks and pieces of a broken line.
  Not tried on a device. Logic, captures and the 15.9 ms are as before. Details in GAME.md.
- Still at 60: letters, animation frames, fades, 1 px moves (nothing between); yellow ring, first step of a fast slide, 3D of credits and
  a few short scenes (could be done); wireless.
- Idea for other games whose sprites go through one "build the OAM" function and whose registers wait in a VBlank queue: hook the builder and
  the end of the VBlank interrupt, and all menus are done at once. Mix a sprite's parts one by one, and big moves only if they go on.
- Trap: an offset written line by line (HBlank) from memory the logic changes: copy it in the VBlank.
- Trap: check GXSTAT busy (bit 27) before asking for the swap; with a full queue the swap waits past the VBlank and a step gets longer (x1).
- Trap: halting for a later input is not safe in scenes that write fades straight to the registers.
- Picture clock: not the one of Code Lyoko; each step sets it again from the VBlank count. Measured: back in 4-18 steps after a load.
- Reports of a reset (L+R+START+SELECT) that differs: the original only listens on every second step.
