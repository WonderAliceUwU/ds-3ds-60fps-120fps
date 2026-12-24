# Code Lyoko (AL5E 3391BDF5): 120 fps, work notes (session lyoko-120, branch lyoko-120)
- Native 60 fps in menus, 2D adventure, 3D action, racing, puzzle. Logic gets the number of VBlanks since the last step (integer dt, max 3).
  Movies are 15 fps. So no 60 fps patch is needed; 120 = 60 steps + a half-way picture.
- The whole game draws with ONE scene-graph function 0x020564A0 (r0 = renderer 0x021742F8): every element (models, sprites, BGs,
  particles, camera) is drawn again from its object. Half-way picture = put halves in the objects, call it, restore, call it again.
- Main loop 0x02003308.. : VBlank count [0x020FE40C] -> step 0x0202ECA4(game, dt) -> render at 0x02003454 -> wait inside render.
- Progression table: game object 0x02164B50 (+0xC index, +0x18 table of 0x1C bytes, +0x60 byte = "go to the next one").
  To jump: write index-1 in +0xC and 1 in +0x60. 3D levels only start from the "level completed" menu (go to index 6 and press A).
- State (first commit on lyoko-120): 120 pictures, 60 steps. Every original picture appears pixel for pixel in the 120 run in the adventure
  room, 3D level, race, menu, inventory, dialogue, puzzle (tool half.py). Press to picture 13-22 ms sooner than the original (lat.py).
- Trap: text is written by the logic straight into the OAM buffer (managers 0x021749A0, 2 x 0x1C; buffers 0x020F87E4, 0x540 each) and the
  draw function empties it: drawing twice loses the text in one of two pictures. Keep it and put it back (caves/text.s).
- Trap: jumping to a 3D level straight from a menu state aborts; see the progression note above.
- 2026-12-24, finished on the Mac (branch lyoko-120, games/lyoko120/GAME.md has everything). Not tried on a device.
- Tools (lyoko-120-tools/): shake.py = layers against each other; align.py = objects equal step by step, with loads; bot.py = random keys on
  original and codes; botsec.py = pictures per second in time (finds "stuck at 60 after a slow step"); gl.py = OpenGL; wide.py = widescreen.
- Trap: sliding menus move the sprite's ANIMATION offset (view +0xA8), not its place; texts went half way and panels did not.
- Trap: after a slow step STEPT and SHOWT stayed one VBlank apart and the half-way picture never came back. Worth a look in other games
  that use the same frame clock: run botsec.py-like counts per second after a load or a pause.
- Trap: a copied CMake build folder still points at the folder it came from. Configure a new one (`cmake -S gl -B gl/b2`), do not run ninja
  in the copy. That happened here once: it regenerated the ignored build files in ds-60fps-bakugan-120/out/bakugan120/t/gl/b
  (host program and sources unchanged).
