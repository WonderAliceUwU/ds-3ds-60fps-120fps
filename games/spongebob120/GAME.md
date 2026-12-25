# SpongeBob SquarePants: The Yellow Avenger (Europe) at 120 pictures a second (WideMelon 120)

Game ID `AS9X 92455D59`. Target: WideMelon 120 (register 0x04FFFA80 asks for 120 Hz). `codes.txt` is **generated** by
`notes/build_codes.py` from `caves/`: never edit it by hand. The 60 fps version (`games/spongebob60`) is the same code, `--60`.

## Current status
- 2026-12-25: second version, `codes.txt`, measured on the Mac only. **The first version runs at 120 on the Retroid** (seen by the
  player); the faults the player found there are mended here: see "Second version".
- **The codes must be on when the game starts** (the heap is made once): turned on later, the game stays at 60 Hz until it is
  closed and opened. States saved with other codes break: they hold return addresses inside the caves. Enter from the game's save.
- Native: 30 steps and 30 pictures a second in play, menus and story (loads run free, about 58). Now 30 steps and 120 pictures.
- Covers 3D (models, camera, billboards), sprites, scrolling and turning layers, palette fades and brightness, both screens.
- ARM9 on automatic (x4 at 120 Hz). At x2 a few pictures in between are left out, at x1 many; the logic stays right.
- Without the register, or with the emulator at 60 Hz, the game is the original.
- To do: try the second version on the Retroid; the touch-screen games, Muscle Beach and Sulphur Fields (the door trick stops there).
- Known: when the Jumbo Shrimp boss changes from one pose to a very different one, it shrinks for two pictures (1/60 s).
- To try, asked by the player: 120 steps for the easy part of the logic (moving, jumping, camera).

## Method
Part of the logic counts steps and part uses the time since the last step, so a faster step is not faithful (limiter at 1 was
tried). The logic stays at 30 steps and the pictures in between are made from the last two steps:

| refresh | 0 | 1 | 2 | 3 | 4 = 0 |
|---|---|---|---|---|---|
| work | read buttons, logic, send 1/4 | send 2/4 | send 3/4 | send the real one | next step |
| screen | the last real one | 1/4 | 2/4 | 3/4 | the real one, when the original shows it |

- `VB`: the game hears of every second VBlank only.
- `RECORD` keeps all that the game sends to the 3D engine, in pieces, one per model part, each with a key made in `NODE` from the
  scene node and the view (kept in the renderable's free halfword +0x7A). Pieces of two steps are matched by key and order.
- `stream.c` mixes the matrices. Model matrices come multiplied by the camera's, so the camera's change is taken out first.
  Level pieces use the camera matrix itself: theirs is rebuilt from the place of the eye (see lesson 1).
- Particles come as groups of squares in one piece: groups are paired by scale and texture, squares by nearness.
- `sprites.c`: sprites matched by tile, shape and nearness; layer offsets, affine layers, brightness and palette fades.
- Camera cuts (over 25 degrees or 2 units in a step) and first steps after a change have no pictures in between.
- Buttons and stylus: `LATE` waits for line 0, where the emulator renews them, if the first picture in between still fits.

## Memory for the caves
The game gives all its RAM to one heap at start. The heap ends 0x20000 bytes sooner: code at 0x023C0000 (up to 0x5000 bytes), data
from 0x023C5000 (`D` in `sb.h`) to 0x023E0000. Guard for the other codes: 0x023FFDA0 = 0x023C0000. In 11 areas the heap never
had less than 261 KB free with that already taken, loads included. Codes cannot write the ITCM and DTCM: `step()` patches
those two sites from the table PATCHES.

## Memory map
| Address | What it is |
|---|---|
| 0x02000834 | main loop: event 0x13 logic, 0x14 draw, wait and uploads, 0x10 clock and input, through 0x01FFE900 |
| 0x0200083C, 0x02000854 | sites of STEP and LATE |
| 0x020B57B8 | limiter and swap: site of PRESENT. 0x02171164 VBlanks per step (2), 0x0217116C count for the next step |
| [0x02170F14] + 0x14 | VBlank count of the game |
| 0x01FFF158, 0x027E16A8 | VBlank handler and its place in the table (DTCM) |
| 0x01FFF1DC | sends a list to the 3D engine: site of RECORD. Lists of models come through 0x01FFF184 (lr 0x01FFF1D4) |
| 0x020B862C | end of a renderable's constructor (0x020B8590): site of NODE |
| 0x020A56C8, 0x02171168 | draw loop; manager of the command ring |
| 0x020B7AE0 | size of the heap: site of the first code. Header at 0x021847C0: +0x14 size, +0x18 biggest block, +0x1C free |
| 0x021711CC, 0x021711C8 | textures waiting for the VBlank |
| [0x02173574] | queue of copies for the VBlank: entries at +0xBC, count at +0x18BC |
| [0x02173620], [0x0217361C] | layer registers, main and sub: +0x20 sprite manager, +0x24 owner of a layer |
| layer owner +0x1C | its palette: +0x2C pending, +0x38 level, +0x3C source, +0x44 mode |
| 0x020C3350 | fade: level at +0x18, 0-4096 |
| 0x020C8D04, 0x020C2A6C | writers of the affine and of the other layer registers |
| 0x020A4020 | sides of the view for a camera (r0): normals seen from the camera at +0x120, turned at +0x180, 16 bytes each; site of WIDEN 0x020A4078 |
| 0x01FFF01C | is a sphere outside the view? called for things at 0x020A6920 and for the scenery at 0x020B1BBC |
| 0x020A2AF8 | clock of the game |
| 0x020F70C4 | table of levels: name, factory, overlay |
| [0x023AF960] + 0xC, + 0x10 | doors of this area, 0x18 bytes: from, trigger, level id, spawn hash (h * 33 + c), quest, silent |

## Second version (2026-12-25)
| Seen by the player | Cause | Mended in |
|---|---|---|
| a wrong character over SpongeBob for 3 pictures | bones were paired by scale alone | `match_parts`: only with the same model |
| water balls and bubbles as garbage squares | a square goes from one group to another | squares looked for in all the groups alike |
| body in strips when a jump begins | each bone mixed apart, about far points | `body`, `bone`: the first bone turns as a solid, the others follow it |
| black bars beside the sky | the sky is a 2D layer 256 or 512 wide | `sky` asks for 2D sides at 0x04FFFA84 |
| then the bars of the top stayed at 4:3 | the emulator moves them only if the game asks for no sides | `sprites_wide` |
| platforms appear at once inside the wide picture | things are left out by the 4:3 view | `widen` opens the two sides of the view |

Found in the check: letters of an area's name fell as they left (sprites left at y = 192 count as hidden now).
Checks, with the final code: 28 areas opened with a door (`bench/spongebob120/tools/door2.py`), 7 s of random play in each (`areas.py`):
120 Hz all the time, 97 to 119 different pictures a second, 30 steps; what it still flags is fast turning, but for the boss above. The
sky and the bars reach the sides in a wide picture of each of the 28. Original's pictures present: all, in 10 scenes. OpenGL: 0 %
different in 3 scenes, no errors. 3D off its path: 99 % under 0.05 px in 2 scenes. Button to picture: 75 to 29 ms. Power-on from
the list: 120 Hz. With ARM9 at x2 the Jumbo Shrimp boss gives 89 pictures; the cost is that of the first version.

## Tests of the first version (2026-12-24, on the Mac)
The same random play on the original at 60 Hz and the patch at 120, step by step.
- Room, town, menus and 20 more areas, three of them boss fights, reached by making a door lead elsewhere (test only). Final code,
  200 steps each: all real pictures the same as the original's in 18 of 24 scenes. In the other 6 they part after a load or a
  slow step: the game uses the time it took. The original at x2 against itself at x4 parts in those 6 and in 4 more.
- No flashes in those 24. All steps have their 3 pictures in between but 0-5 %, up to 27 % in one stretch of a boss fight.
- One step in a menu's load took one VBlank more than the original.
- Every in-between polygon against the straight path: 99 % within 0.9 px.
- Sprites and layers against their path: about 1 % of the moving ones over a pixel off in menus, at starts and stops.
- Button to picture: 75 ms to 29 ms. Touch: 108 to 87 ms.
- States: saved at 60 and loaded at 120, the other way round, and with the codes off: all go on.
- OpenGL: 578 to 584 different pictures of 587 in three areas, no errors. In two of them the real pictures match the original's
  (median under 0.6 % of the pixels); the third had a load, so the times do not line up.
- WideMelon's own widescreen (core only, 16:9, six areas): the 3D scenery fills the sides and nothing was seen missing. Not looked at
  in the app itself.

## Lessons for this game
1. A matrix with 12 bits of fraction and an origin 200 units away shakes: the rounding of the rotation has to be undone in the
   translation. Rebuild it from the camera's place, never mix the translations. It only showed in slow camera moves.
2. New textures arrive in the VBlank of the real picture. The pictures in between use the pieces of the last step for them.
3. Palette fades enter the copy queue only at the VBlank: read level and source from the layer's owner.
4. A loading thread can hold the main one: never write layer registers without looking at the line first.
5. Identical sprites (letters, eyes) need matching in passes, near ones first.
6. Compare with the original at the same ARM9 speed before calling a difference a fault.
7. The order of the particle groups changes from step to step with the same number of words. Mixing by place gave, now and
   then, one bubble as big as the screen in one picture. Only a second random run showed it: use several seeds.
8. All the models of an area may share one key. A thing begins where a 4x3 matrix is loaded (0x17); without that, the furniture
   turned with SpongeBob's body in the pictures in between.
9. To test an area, change the door from far away: the place it leads to is fixed when the player comes near it. Look at the
   pictures before believing 30 areas were opened: once they were all the same room.
