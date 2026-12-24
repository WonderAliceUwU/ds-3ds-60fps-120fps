# Code Lyoko (USA) at 120 pictures a second (WideMelon 120)

Game ID `AL5E 3391BDF5`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80), with OpenGL. `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand
(`--check` compares, `--labels` prints the addresses).

## Current status
- 2026-12-24. Everything here was measured on a computer with WideMelon 120's core. **Not tried on a device yet.**
- 120 pictures and 60 steps a second in the 3D levels, the race, the 2D adventure, menus, dialogues, texts, title and puzzle.
- The original already runs at 60 (steps and pictures), so there is no separate 60 fps patch. Films are 15 pictures a second and stay so.
- The logic is untouched: every object has the same fields in every step, bit for bit, as in the original.
- Next: play it on the Retroid. Nothing else is planned.

## How it works
The logic takes the number of VBlanks since its last step (a whole number, up to 3), so it cannot do half steps. The whole game draws
with ONE function (0x020564A0), which draws every object of the scene again from its fields. So a step draws twice:

| | VBlank S | S+1 | S+2 |
|---|---|---|---|
| work | logic, draw with every object half way | draw as it is | next step |
| screen | | half way | the real picture, when the original shows it |

- `caves/frame.s`: clock of the steps, late start, the two drawings. A step starts as late as the last ones allow (PEAK lines used,
  48 kept free), so buttons and stylus are read later: 13 to 22 ms sooner on the screen than in the original.
- `caves/scene.s`: keeps the places of camera, models, sprites, backgrounds and particles of this step and the last one, puts the
  halves in the objects and takes them out again. A jump (JUMP2D 64 px, JUMP3D, CUTMOVE, CUTTURN) does not go half way.
- `caves/text.s`: texts and panels that the logic writes straight into the OAM buffer.
- No time for the picture half way (a slow step, a load): only the real one is drawn, as the original.

## Memory map
| Address | What | Hook |
|---|---|---|
| 0x02003308 | main loop | |
| 0x020033B4 | number of VBlanks for the logic | COUNT |
| 0x0204D930, site 0x0204D94C | VBlank handler; count 0x020FE40C | VB |
| 0x0205BC14 | buttons and stylus are read | |
| 0x0202ECA4 | step (game, dt) | |
| 0x020564A0 | draws everything (r0 = renderer 0x021742F8) | RENDER |
| 0x020571C8 | picture ready, waits for the flag 0x020FE438 | READY |
| 0x02066890 | forgets the direct triangles (*0x020FF568, +0x34 array, +0x38 count) | CLEAR |
| 0x02033A7C | next frame of a sprite's animation | ANIM |
| 0x02089518 | next frame of a texture's animation | TEX |

- Scene list *0x020FF554. Elements: 1 model (0x02089264), 2 sprite (0x020A222C), 3 background (0x020A7530), 4 particles (0x020914C0).
- Camera: +0x38 up, +0x44 direction, +0x50 place, +0x60/+0x64 field of view.
- Sprite: +0x10 view, +0x40/+0x44 animation wanted/current, +0x50 turn, +0x5C size, +0x6C place, +0x94 corner. **The view has a second
  place**: +0x9C type, +0xA0 size, +0xA8 two halfwords, +0xAC turn: what the animation adds. Sliding menus move only this one.
- Logic-drawn OAM: managers 0x021749A0 (2 x 0x1C), buffers 0x020F87E4 (0x540 each); the drawing function empties them.
- 0x020EDCFC: counter that orders sprites of the same depth when there are over 20. 0x02176B3C: next polygon ID.
- Film player *0x021035C4. Progression 0x02164B50 (+0xC index, +0x18 table, +0x60 "go to the next one").
- Free RAM 0x023A86B0-0x023D0000: code 0x023B0000, data 0x023B2000. Biggest scene list seen: 0x1BF4 of 0x6000 bytes.

## Checks (all against the original, with the same keys)
| What | Result |
|---|---|
| Real pictures, pixel by pixel, 19 places | every original picture appears, but for a few in 5 of them (see below) |
| Fields of every object at every step: 3D (3 levels), character menus (2), adventure and pause | all equal |
| Random keys and touches, 9 to 15 s, 5 places, ARM9 x4 and x2 | same steps a second (within 3 in 15 s), no flash beyond the menus' own bounce |
| Layers against each other (things that move alike must be moved alike half way) | they agree, but for one picture when a menu starts to slide |
| OpenGL, display and ARM9 on automatic: 3D, race, adventure, menu | 466 of 467 pictures new in 3D and the race; half of all pictures are the original's exactly |
| Power on, films, title, new game, name | works as the original at 120 Hz |
| Saved states from before the codes | go on at 120 |

Pictures that never match: drawing order or leftovers that depend on the moment (map icons, sparks); in one menu a 3D object has
another size after loading a state, and the original does the same at x1 and x2.

## Known small things
- When the pause menu loads, a strip of 21x5 pixels of the map shows for one picture (1/120 s).
- In the first picture of a sliding menu the texts are 3 or 4 pixels away from their panel, for 1/120 s.
- With ARM9 forced to x1, heavy 3D scenes run slower than the original (41 steps a second against 50). Leave it on automatic.
- New sprites and hand-drawn animation frames change 60 times a second or less, as drawn.

## Widescreen (looked at only, no patch)
WideMelon's own widescreen works on the upper screen of the 3D levels and the race at 16:9, in four still pictures: the scenery fills
the sides. Not looked at: whether things appear late at the sides while moving, and the 2D adventure rooms, which are 2D.

## Lessons
- Counting new pictures is not enough: a sliding menu had 120 of them while its texts went half way and its panels did not.
- After a slow step the clock of the steps and that of the pictures may stay one VBlank apart for ever, and there is never time
  for the half-way picture again (60 a second for 7 s in a random test). COUNT puts them together.
- The game has two ways to draw a sprite and they round differently: a half between whole pixels has to be a whole pixel.
- Drawing twice advances every counter in the drawing code twice: look for them all (animations, sort order, polygon IDs, triangles).

## Not played
Only the beginning was played. Later levels were sampled (a few seconds in ten of them) by jumping to them. Bosses, the end, saving and
loading in the game's own menu and long sessions have not been tested.
