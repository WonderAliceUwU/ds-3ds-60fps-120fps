# Ben 10: Protector of Earth (USA) at 120 pictures a second (WideMelon 120)

Game ID `AWOE F20C5776`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-24, first complete version. Everything here was measured on the Mac in WideMelon 120's core. **Not tried on a device yet.**
- 120 pictures a second in the levels, 60 steps a second as the original. The state map and the menus have 3D on both
  screens: 60 pictures a second on each, 30 in the original.
- The original already runs at 60 with a fixed step: **no 60 fps patch is needed.**
- Still at 60: fades (one of the console's 16 levels per step), frames of drawn animations, new objects, loads.
- ARM9 on automatic (x4 at 120 Hz) is needed: x2 loses a few steps (594-600 of 600), x1 more (97-120 of 120).
- Without the register, or with the emulator at 60 Hz, the game is the original.

## Why this way
One fixed step per VBlank: just uncapped at 120 Hz it plays at double speed. So logic stays at 60 and each step draws the
whole scene twice with the game's own draw code (3D, sprites and layers), both sent by its own VBlank work:

| | VBlank S (line 0) | S+1 | S+2 |
|---|---|---|---|
| work | buttons, logic, draw half way | draw the real state | next step |
| screen | last step | half way | the real state |

Sound, fades, sleep mode and the VBlank functions that count time run once per step (`HALFAC`, `VBL`).

## The picture in between
- **Objects really stand half way** while they are drawn (`OBJ`) and are put back after it. A hook of getPosition alone was not
  enough: some draw functions read the place themselves, and the hero shook by a pixel while the camera moved.
- Camera, layers and objects go half way **in whole pixels**: the 2D layers have no others, and all must round alike.
- Parts of models: half of the turn, place and scale (`JOINT`), known by object and number.
- Moves over 48 pixels, camera cuts and objects new in this step show the current place.
- **3D on both screens** (title, map, upgrades, save menus): the lowest bit of the step counter says which screen is drawn.
  `SIDE` gives the half-way picture to one and the real one to the other. The bit has to be right while drawing *and* at the
  VBlank; with only the second, each screen showed the other's objects.

## Memory for the caves
One heap takes all the main RAM up to 0x023DA000. `SHRINK` runs once at boot and makes its last free block 0x18000 bytes
shorter; caves and tables live there (0x023C2000). The other codes wait for the mark it leaves (0x02000E0C).

## Memory map and hooks
| Address | What | Hook |
|---|---|---|
| 0x02001004 -> 0x021D1D4C | the app; +0x100 scene, +0x133 picture ready | |
| 0x0217F618 | the app's vtable: +0xA8 start of the step (0x0204027D), +0x2C draw (0x02040CE5) | IN (SHRINK until it has run), DRAW |
| 0x020408B9 | end of a picture | HALFAC does it for the half-way one |
| 0x01FFA34C | VBlank interrupt, a list of 12 functions at 0x021D8A4C; the app's is 0x020409BD | VBL |
| 0x021D85D4 | steps; lowest bit = screen in menus with 3D on both | SIDE |
| 0x027FFC3C, 0x021D8660 | VBlanks (ARM7), and the last one the game saw | IN |
| 0x020CCB8C | calls 0x020CD294, the level's camera; camera at 0x021D8B0C | SCENE |
| 0x020180B0 | brings the 2D layers to their places (0x44 bytes each) | LAYERS |
| 0x02023938 | draw list; calls at 0x02023A7C and 0x02023B48 | OBJ |
| 0x01FF8000 | 3D library: matrix of one part of a model | JOINT |
| object | +0x1C parent, +0x24 children, +0x44 place, +0x5C place with the parent's, +0x68 bit 15 = that one is old | |
| 0x01FFE1D8, 0x01FFDC40, 0x01FFE158 | set place, get place, mark as old | |
| 0x0200DB90 | buttons and stylus, once per step; +0x38 held, +0x3A pressed, +0x3C let go | |
| 0x02017090 | fades | |

Codes cannot write to the ITCM: `ITCM` patches it from the table PATCHES in every step if needed.

## Checks (Mac)
| Check | Result |
|---|---|
| Recorded demo from power-on, camera at each step, against the original | first one the same in its 2537 steps. The second parts from it at the same place where the original at another ARM9 speed parts from itself |
| Memory step by step, same buttons: 240-1000 steps from 6 states | only texture caches, draw buffers, heap free sizes, the sound queue and cached places differ. An object carried off the screen has its place written once with half a step; it is rewritten when it is next drawn |
| The same in menus with the stylus | the same until a load; then the order of the heap differs |
| Steps in 10 s, 6 places, x4 | as the original at x4 (one step less in one of them); the original at x1 loses more |
| Texture places half way, 3 places | median error 0.3-1.3 sixteenths of a pixel, 95% under 8 (whole pixels). A few far off, see To do |
| Pictures that change per second | title 110/108 (original 48/46), map 120/120 (60/60), levels about 116 above; the lower screen hardly moves in levels, as in the original |
| Flashes (a 16x16 block unlike two neighbours that are alike), bots in levels, title and map | 0 to 27 per run, original 0 to 33: same kind of places. Once buttons are not step-locked the runs part, so only totals compare |
| Fades | same number of steps and levels as the original |
| Button or stylus to first change | 17-25 ms, original 50-67 |
| 30-60 short taps (17-50 ms), buttons and stylus | none lost or doubled at 17-25 ms; one of 30 stylus taps of 50 ms missed at 120, three in the original (its run goes through loads) |
| OpenGL: title, map, 2 levels | 586 of 587 pictures different on the map; real ones identical to the original's in map and one level; in the other two the runs part or start at another moment, not compared |
| Power-on with the codes; state from before the codes; state saved at 120 in both halves of a step; display at 60 | right |
| Loads | power-on to title 9.7 s (10.4), title to demo the same |

## Buttons and stylus
Read once per step at its start, which waits for line 0 of the next refresh: one refresh newer, always at the same line.
After a long step (a load) it does not wait. Prompts read the same object, once per step, so no picture in between sees or
clears a press.

## Widescreen
The emulator's own option **does not work here**: scenery is 2D layers, 256 pixels wide. Only characters and 3D objects reach
the sides, over nothing. It would need a patch of its own that fills the layers' sides, as Sonic Rush has.

## To do
- Try it on the device.
- Not played: anything after the first area, bosses, upgrades in depth, cutscenes later on, credits, wireless.
- In one level place 4 of 200 pictures had a layer scroll off the middle, and a few textures were up to 17 pixels off; not looked into.
- On the lower screen a single 16x16 block flashed in 6 of the bot runs (once or twice each); the original did not in the same runs.
