# Pokemon Black: menus, dialogs and title at 120 fps (WideMelon 120)

Optional add-on to `games/black120/` (same ROM, game ID `IRBO 106820A5`): delivered inside its cheat (`"joins"` in game.json). Works with or without
the battles folder. **Generated** by `.venv/bin/python games/black/notes/build_menu.py black` from `games/black/caves/menu.s`,
`jnt.s` and `addr.s`; never edit `codes.txt`. White 2 (`games/white2120menus/`) uses the same source.

**The three folders of a game (overworld, battles, menus) must come from the same build**: this stage moved the
overworld cave (0x023DE900) and added slots to it and to the battle cave. After a change in `field.s` rebuild the three.

## Current status
- 2026-12-24, second round: checked in **OpenGL** (WideMelon 120's core on the Mac) and in the naming screen, PC boxes,
  shops, town map and Pokedex entry. Fixed: layers that turn or change size and layers moved inside the VBlank work flickered between two
  places (battle touch menu opening, Pokedex opening and closing). Only the menus folders changed; overworld, battles and 60 fps codes are those of the
  first version. **Not on the Retroid yet.** `codes.py export` not run (shared files).
- 2026-12-24: first version, Black and White 2.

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
- Layers with rotation or size: all their registers are written by one SDK function (`AFF_SITE`), and the setter of a layer's place writes
  "no rotation, size 1" there, so it must never be used to show them half way. Two cases:
  - The library knows the new size before A (its bit is set in [work + 4]; town map, Pokedex): A calls the library's own update
    (`BGUPD`) with half way values, in step with the sprites on top (`af_upd`).
  - The scene works it out inside the VBlank work (the ball of the battle's touch menu): half way when it is written, whole at the next A
    (`m_aff`): the same even steps, half a turn later. Jumps go whole at once.
- Layers whose place is set inside the VBlank work (the battle's touch buttons): the same, half then and whole at A (`bg_late`).
- While a layer changes its size, sprites are not paired by the layer's movement and never go more than 24 pixels: the town map has dozens of
  equal markers.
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
- The first steps of a jump (a window that appears at once). Cursors that jump a row or a key, blinking ones, the side menu of the PC boxes
  (painted in tiles, 8 pixels a turn), backgrounds that move one pixel per turn.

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

Second round, final build. New scenes: town map (cursor, zoom in and out), PC boxes (move, switch box, party window, menu), naming (keyboard,
change of letters, OK), shop (list, quantity) and Pokedex entry (info, area, cry, forms).

| Check | Black | White 2 |
|---|---|---|
| Things that moved alike but not in the picture between, 12 menus, x4 (3 of them also x2) | 0 | 0 |
| Layers that turn back more than in the original (place, rotation, size), 13 scenes | 0 | 1, on a black screen |
| Flashes: a picture unlike both neighbours, which are alike | only the original's own (gauge) | only the original's own (gauge, shake of a move) |
| OpenGL against software, 120 codes, 16 scenes: pictures that change in one and not in the other, 2D screens | 0 | 0 |
| The same in 3D scenes (sub-pixel movement) | 1 of 399 surfing, 88 of 2459 battle, 6 of 1299 shop, 0 title and route | 19 of 399 city, 46 of 2459 battle, 4 of 1299 shop, 0 title and surfing |
| Pixels unlike software where the screen has no 3D | 0 | 0 |
| Town map zoom: marker furthest from its place on the map, original -> 120 | 12 -> 15 px | 12 -> 12 px |
| Pictures that change, lower screen, original -> 120: map / boxes / naming / entry | 443 -> 738 / 216 -> 385 / 214 -> 291 / 725 -> 1053 | 406 -> 668 / 215 -> 381 / 214 -> 291 / 766 -> 1123 |
| Overworld with and without this folder, x4 | same pictures, except the rows of the area name sliding in (11 to 21) | 480 of 480 equal in 3 scenes |
| 60 Hz, no register: equal pictures in main menu / bag / map / boxes / battle | 175 of 175 / 679 of 710 / 1035 of 1035 / 983 of 985 / 1226 of 1230 | 175 of 175 / 681 of 710 / 1035 of 1035 / 983 of 985 / 1218 of 1230 |

- The unequal pictures at 60 Hz are the same ones with only the overworld and battles folders on (fades and loads a step apart): not from here.
- Title again from power-on: camera within 4.5/4096 (White 2: 3/4096) of the middle, 519 changes in 519 pictures, the same in OpenGL. At ARM9 x2 White 2
  misses the second picture in 4 of 200 turns (2 in the first version); at x4, which the app uses at 120 Hz, in none.
- Battle: second picture in every turn; touch screen changes 96 -> 149 (White 2: 92 -> 143). Power-on, continue, menu and soft reset work.
- Cave memory (0x023C4000-0x023DFFFF) is zero in the original in the five new scenes too. New variables: 0x023CF000-0x023CF0FF.
- Letters in Black: dialog in the street and shop clerk, A held 3, 6 and 12 steps, four starting moments, x4 and x2: the page ends on average at step 17.5 in
  the original and at 120 (17 or 18 each).
  The PC's box paints its text at once after a load: step 34.5 in the original, 32 at 120 with the ARM9 at x4, and 31.5 to 32.5 in the original with
  the same ARM9 speed. That is loading time, not text speed.
- Saving for real: same end, last change at step 1700 against 1698 (White 2: 1657 against 1656).
- Letters: with A held 3, 4, 6 and 8 steps, over four starting moments, the page ends on average at the same step as in the
  original (White 2). A single run can differ by 7 steps in both: it depends on which turn sees the release.
- Pictures of the original missing from the 120 run, in party, Pokedex and card: loads end some turns apart, so an icon's drawing and
  a colour pulse meet in another phase. Entering the main menu from the title instead of from a state gives 0 missing.
- Soft reset and title again; power-on to the field and its menu, in both games.
- At 60 Hz the bag showed 6 of 710 pictures with 4 to 54 different pixels (White 2: 1), as already happens between the
  original and the overworld codes.

## Not verified
- The Retroid; wireless and online menus.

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
- "Moves alike" does not see a zoom or a layer that goes back and forth on its own. Count also how often each layer and its size turn back, against the
  original, and pictures unlike two neighbours that are alike.
- OpenGL on the Mac: the core with its OpenGL renderer and no window (CGL), as a Python library; compare the same run drawn both ways. A savestate's
  first picture is white there until the 3D is drawn once.
