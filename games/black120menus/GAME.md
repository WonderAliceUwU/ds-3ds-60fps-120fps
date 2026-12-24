# Pokemon Black: menus, dialogs and title at 120 fps (WideMelon 120)

Optional add-on to `games/black120/` (same ROM, game ID `IRBO 106820A5`): both folders must be on. Works with or without
the battles folder. **Generated** by `.venv/bin/python games/black/notes/build_menu.py black` from `games/black/caves/menu.s`,
`jnt.s` and `addr.s`; never edit `codes.txt`. White 2 (`games/white2120menus/`) uses the same source.

**The three folders of a game (overworld, battles, menus) must come from the same build**: this stage moved the
overworld cave (0x023DE900) and added slots to it and to the battle cave. After a change in `field.s` rebuild the three.

## Current status
- 2026-12-24: first version, Black and White 2. Measured on the Mac only, software renderer. **Not on the Retroid and not
  in OpenGL yet.** `codes.py export` not run (shared files). The 60 fps codes did not change.

## How it works
- The game keeps its 60 turns a second; at 120 Hz a turn lasts VBlanks A and B. All 2D is sent by the main loop **after**
  its wait (`TASKS`, 0x02005230: OAM, layers, fades, palettes; the VBlank interrupt only sets a flag). So at A the cave shows
  the 2D half way, and at B puts everything back before the game's own work. The picture of B is the original's.
- In the field the 2D steps every other turn (30 a second): the cave shows quarters (1/4 at A, 2/4 after the VBlank
  work, 3/4 at the next A, the real one at B).
- Layers: the library's work ([0x02146A44], 8 entries of 0x2C from +8). Its setter writes the registers at once, so in 120 Hz
  that write is put off to B (`m_set`).
- Sprites: OAM on screen against the game's copy (0x02146CC8), paired by drawing, also when their index changed.
  A change of up to 8 pixels goes half way; a bigger one only if the sprite was already moving like that or moves exactly
  as a layer of its screen; otherwise it is a jump and keeps its old place until B. Rotation and size go half way too.
- Layers round up and sprites down, so on screen both round to the same side: no shaking between them.
- Fades (master brightness) get the level in between.
- Title: its function (ov088 0x021B9DD0) is replaced: camera and joints half a frame back for A, whole for B. The screen is a
  capture that mixes 12/16 new + 4/16 old; twice per turn it is 8/16 + 8/16, which leaves the same trail.
- 3D in other menus: the buffer swap waits for A, so it changes together with the 2D.
- Lateness: some menus set the VBlank flag themselves, so the cave counts VBlanks (`m_vbl`). A slow turn shows no half way
  picture and ends where the original's would.
- Sprite searches stop when A is close (`s_time`).
- Without register 0x04FFFA80 nothing half way is done. L+R+START+SELECT writes 1 before the reset.
- Memory: cave 0x023CC000 (limit 0x023CDC00), variables 0x023CDC00-0x023CFFFF, lists 0x023C4000-0x023C9FFF. Zero without
  codes in every menu checked (0x023C4000-0x023DFFFF).

## What stays at the game's rate, and why
- Opening movie: 15 pictures a second of video. Letters: they appear whole. Colour pulses: one level per step, no value
  between. Pokemon and icon drawings, bars painted in tiles. Trainer card's background: one pixel per turn.
- The first steps of a jump (a window that appears at once).

## Measured (WideMelon 120's core, ARM9 x4 unless said)
Scenes: main menu, party + summary, bag, Pokedex, trainer card + badges, save window, options.

| Check | Black | White 2 |
|---|---|---|
| Things that moved the same in a step but not in the picture between (layers against sprites) | 0 in 7 scenes | 0 in 7 scenes |
| Steps with a picture half way, bag / party / Pokedex (the rest are loads) | 591 of 710 / 827 of 940 / 864 of 945 | 588 / 820 / 849 |
| The same with ARM9 x2 | 572 / 801 / 846 | 563 / 797 / 834 |
| Title: distance of the camera from the exact middle | 4.5/4096 at most | 3/4096 at most |
| Title, lower screen: changes in 300 steps, original -> 120 | 299 -> 599 | 299 -> 599 |
| Overworld with and without this folder, x4 and x2 | same pictures, except the area name sliding in, now at 120 | 480 of 480 equal in 3 scenes |
| Wild battle with and without this folder | second picture in every turn of both; touch screen changes 96 -> 152 | the same; 92 -> 146 |
| 60 Hz, no register: main menu | 175 of 175 equal | 175 of 175 equal |

- Saving for real: same end, last change at step 1700 against 1698 (White 2: 1657 against 1656).
- Letters: with A held 3, 4, 6 and 8 steps, over four starting moments, the page ends on average at the same step as in the
  original (White 2). A single run can differ by 7 steps in both: it depends on which turn sees the release.
- Pictures of the original missing from the 120 run, in party, Pokedex and card: loads end some turns apart, so an icon's drawing and
  a colour pulse meet in another phase. Entering the main menu from the title instead of from a state gives 0 missing.
- Soft reset and title again; power-on to the field and its menu, in both games.
- At 60 Hz the bag showed 6 of 710 pictures with 4 to 54 different pixels (White 2: 1), as already happens between the
  original and the overworld codes.

## Not verified
- The Retroid, OpenGL, naming screen, PC boxes, shops, town map, a Pokemon's Pokedex page, wireless and online menus.

## Tools
`games/black/notes/build_menu.py black|white2 [--check]`.

## Lessons
- Never load a savestate made with another build of these codes: its hooks point into the old cave (Black's title crashed so).
  States for measuring are made without codes, as everywhere in this repo.
- Two conditions in a row need two D0000000: with one, every code after them depends on the first condition.
- An animation keeps the address of its calculation when it is loaded: the format table must be patched from power-on, not
  when its scene is seen.
- A screen made with display capture repeats its mix per picture: at twice the pictures the weights must change.
- "Original pictures present" is not enough: it says nothing about the pictures between. Compare the movement of each sprite and layer
  with that of the things that move with it.
- Comparing from a savestate leaves timers in another phase. Enter the scene by playing before calling it a fault.
