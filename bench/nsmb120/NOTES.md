# New Super Mario Bros. 120 fps: hand-over
Branch nsmb-120 (two commits, not pushed, not merged; export and README table not done). All details: games/nsmb120/GAME.md.
- Logic stays at 60 steps; one half-way picture is drawn BEFORE the real one in the same step: no delay added.
- Levels and world map only. Title, menus, minigames, lower screen, fades, Mario vs. Luigi stay at 60.
- Not tried on a device. ARM9 clock x2 or more (at x1 the map stays at 60).
- Tools: games/nsmb120/notes/host_checks.py + host_checks.diff (apply to a copy of widemelon-120, core and tools/host).
  `memory` compares ALL RAM at the top of the main loop at every step; `pictures` compares pixels.
## Useful for the siblings
- Interpolating at the few functions where drawing meets the hardware (add sprite, draw model, layer offsets), keyed by
  (object, ordinal), covered every object of the game without knowing them one by one.
- With an integer camera, half-way pictures shake by a pixel unless models round the same way as the layers. Test: what is
  equal in both real pictures must not change in the one between.
- DS hardware division is not safe from interrupts: isolated one-step differences may be the game's own. The diff counts
  divisions read before they are ready (EarlyReads), which tells them apart.
## 2026-12-23: answer to the buttons
- Press to first picture that shows it: original 41.6 ms, first 120 version 24.9, now 16.5 (X, Y 24.9). LATER in caves/frame.s.
- Wait until line 2, not 0: at line 0 the ARM9 can run before the emulator has renewed the buttons.
- X/Y: the ARM7 samples them every 4 ms (OS alarm; here its period is at 03808524). A code can shorten it to 0.25 ms, and
  X/Y then answer like the rest (measured 16.5). Not included: tools/codes.py check only takes main RAM. Other SDK games
  have the same alarm. Open decision for whoever owns the shared tool.
- Late logic writes palettes/animated tiles after the picture has begun: compare pictures again after such a change.
## 2026-12-23 (later): menus and minigames at 120 (replaces "levels and world map only" above)
- Whole one-player game asks for 120 Hz. At 60: light fades (16 hardware levels), two minigames with 3D on both screens, 3D dealer/balls
  in four other minigames, windows' wipes in the minigames' menus, poses/animated tiles, wireless (untested, left out on purpose).
- FIXES A BUG of acc39d1 (the version on the Retroid): a text of the level's scene that falls into place fell twice as fast.
- Lesson: an object too big to be saved whole while drawing twice can count inside its draw function. Compare RAM with several key seeds.
- Lesson: never compare all sprites with all in the minigames: it took more than a VBlank; reject by picture first.
