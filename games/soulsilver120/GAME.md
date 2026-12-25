# Pokemon SoulSilver (USA) at 120 fps (WideMelon 120)

Game ID `IPGE 2D5118CA`, same ROM as `games/soulsilver/`. `codes.txt` is **generated**: edit `caves/` or
`notes/build_codes.py`, run `.venv/bin/python games/soulsilver120/notes/build_codes.py` (needs clang and the GNU ARM
binutils), then `tools/codes.py export`. `gate.s` and `battlegate.s` are the 60 fps code's, read from `games/soulsilver/caves/`.

## Current status
- Overworld (2026-12-21): steps, animations and waits divided by 4. On a Retroid Pocket Duo in its high performance mode:
  120 frames a second walking indoors and outdoors, at the original's walking speed. Needs the ARM9 at x4 (automatic does it).
- **Menus, dialogue, opening, title, transitions and battles** (2026-12-24, 3374 codes, 115 parts): the logic stays at 30 steps a
  second and three pictures are drawn in between. Measured on a computer, **not tried on a device**.
- Also fixed on the way: after a door the banner with the name of the place, the fades and the sound fades ran up to 4 times too
  fast in the free overworld. They last as in the original now.
- **Movement in the free overworld** (2026-12-25, `caves/world.s`, `world.c`). Checked for the first time beyond walking, and wrong until now:
  a jump off a ledge lost its direction (its hook was one word off), the bicycle reached its goal in 0.99 s instead of 1.19, and 26 of the 113
  movement actions ran 4 times too fast (bicycle, special jumps, a hop, waits). So did effects such as a Pokemon leaving its ball. Fixed.
- **The map in events and behind dialogue** (2026-12-25, `caves/fieldscene.c`): characters, camera and effects at 120 there too.
- Not checked: saving, double battles, evolution.

## Outside the free overworld (`caves/menu.c`, `layers.c`, `scene3d.c`, `menuhooks.s`)
The same method and nearly the same code as Pokemon Platinum's (`games/plat/caves/`); every address is in `menu.h` and
`menuhooks.s`. At 120 Hz a step lasts four refreshes and the game hears of every second VBlank, so its logic, text speed,
difficulty and random numbers do not change. Refreshes 1 to 3 show the last step on its way to this one, refresh 4 is the
game's own picture.
- **Sprites**: matched between the list on screen and the one to be sent (0x021D8618, +0x540 the lower engine). A menu that
  opens may clear the sprites itself in the middle of a step and never send a list again: then they are left alone (`whose`).
- **Layers**: scroll, turn, scale from BgConfig; what Bg_SetOffset writes waits for the end of the step.
- **Fades** go on as they came; the **curtain** between menus moves 8 lines or less a refresh; **battle buttons** slide.
- **3D** (`SITES` in scene3d.c, by who asks for the swap):

| Swap asked from | Scene | Drawn in between |
|---|---|---|
| 0x0223984F (ov12) | battle | particles, Pokemon and trainers |
| 0x0208DEF5 | a Pokemon's summary (it wrote the swap register itself, site 0x0208DEF0) | the Pokemon |
| 0x021E9BED (ov60) | opening, the walk through the maps | a model whose animation moves everything |
| 0x021EA8C7 (ov60) | opening | particles |
| 0x021E6531 (ov60) | title | two models, their bones and the water |
| 0x021E6309 (ov1) | the map, in events, dialogue and field menus | camera, characters, effects (`fieldscene.c`) |

- **Water**: this library shows whole frames of an animation of textures (kind TA) whatever its flags say. While drawing, the
  animation's function (+0xC of its object) is replaced by `water`, which asks for both steps and mixes them.
- **The map** has one drawing function, 0x021E6220, called from 0x021E6022 (patched through `ovpatch`). Read and write hooks showed that what it reads
  and the rest of the step then changes is only: the camera, the characters' flat drawings (4 lists at 0x021D2208), the effects (list at
  field system +0x44, +0x1C). They are kept as drawn; for each picture in between they are exchanged with memory, the game's own function is run again and
  they are put back. Everything that moves goes through 0x0201F554, where its place is put on the way from the last step's. Which drawing of a
  character is shown changes with the step's own picture. A cut of the camera (over 2.5 tiles) is not crossed.
- Any other 3D scene is drawn as always, and its swap waits for refresh 3 to change together with the 2D side.

What stays as in the original: letters, frames of animations, 1-pixel moves (HP bar, windows), cursors that jump, palettes; the rush through the grass of the opening (60 in the original too,
moved by a VBlank task); evolution, hatching, trades, the effect before a battle, the slide of the place's banner (30).

## Measured (2026-12-24, WideMelon 120's core on a computer, advanced save)
Same keys and touches at the same times, original at 60 Hz against these codes, ARM9 x4.

| Check | Result |
|---|---|
| Steps a second in seven menus | as the original (30) |
| Pictures of the original found exactly | title: all. Battle turn: 231 of 238, battle start: 198 of 237, the others only differ in where the background is (the original moves it a step before the sprites) or in the sliding buttons. Menus: all but 0 to 3 in each; party to summary and back: 14 of 107 not found (six are the curtain and the fade, which move in quarters at another moment; the rest not looked into) |
| Different pictures a second, original / codes | title 30 / 120, battle start 30 / 120, summary 26 / 71, opening's maps 30 / 120 |
| Random touches, 16 runs of 8 s (eight screens) | the game saw the same number of touches, in the same places, in all. Same final picture except, in four runs, characters of the overworld who wander at other moments (80 to 681 pixels). In the trainer card, which never stops moving, the pictures that follow are the original's |
| Layers against each other, battle start | platforms and trainer 2 px a refresh together (8 a step in the original), background 1 |
| Pictures shown for one refresh by mistake | none in 11 scenes (a Pokemon's bounce when it comes out looks like it) |
| OpenGL, six scenes | the original's pictures appear, at most 0.047 % different |
| ARM9 x4, x2, x1 in battle | same end, no late picture |
| Fixed 60 Hz, soft reset, cold boot with the delivered form | as the original, back at 120 with 30 steps a second |
| Codes switched on in the middle of the game, 168 times | goes on every time |
| Random keys and touches, 2 to 3 minutes, four runs | no hang (longest still picture 2.0 s), never at 60, no late picture |
| Free overworld, three walks | same place as with the codes before; 100 % at 120 Hz |
| Leaving a building: dark, lit, banner gone | original 2.27, 4.30, 6.52 s; now 2.26, 4.28, 6.48; before 2.11, 3.53, 4.30 |

Seen, not changed: characters who wander turn at other moments than in the original in the free overworld (as with the codes
before), and the large button for the menu on the lower screen answers about a step sooner there.

Walking in the Pokemon Center (2026-12-21):

| | ARM9 | Different images a second | Tiles walked in 0.9 s |
|---|---|---|---|
| Original | x1 | about 30 | 6 |
| 60 fps patch | x2 | 60 | 6 |
| This one | x4 | 120 | 6 |

- Outdoors (Vermilion City) the route is the same as the original's too. With the ARM9 at x2 the steps do not fit, and the
  load check (`caves/load.s`) goes back to 30 most of the time.
- On the Retroid, high performance mode: 120.0 frames a second, about 7.1 ms of work a frame of the 8.33 there are (95 %
  under 8.8, so the margin is thin). In its limited mode it reached 80 with an older emulator build; not measured since.

## Memory
| Address | What |
|---|---|
| 0x023D8000-0x023DAF27 | code of the menus' caves |
| 0x023C0400-0x023D2973 | their variables and copies (not written by the codes). The arena begins to be free at 0x023C0158 |
| 0x023DF000-0x023DFD8F | the overworld's caves, see `games/soulsilver/GAME.md` |
| Patched | 0x0201A094, 0x02000DB4, 0x02000DFE, 0x02000E10, 0x02000E1E, 0x02000E2A, 0x02000E2E, 0x02000E3C, 0x0201F8A8, 0x0201BCA6, 0x0201EEB4, 0x0201543C, 0x02008120, 0x02026E50, 0x0208DEF0, 0x0201F554 |

## Lessons
- Codes are written during the VBlank, when the ARM9 may be inside its own VBlank handler. A hook of two words at its entry crashed
  (ARM9 x1). Use one aligned word further in.
- Random touches with a comparison of the final picture found what comparing scripted tours had not (sprites left behind).
- Likeness of the code (`sigfind.py` in `games/soulsilver/notes/`) gave every address right for a score of 0.8 or more.

## To do
- [ ] The player tries it on the Retroid (processor speed on automatic)
- [ ] Evolution, hatching, trades: add their swap to `SITES` with a save from there
