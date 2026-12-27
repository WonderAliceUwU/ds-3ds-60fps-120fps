# SpongeBob: The Yellow Avenger (AS9X 92455D59), 120 and 60 fps

Branch `spongebob-120`, worktree `ds-60fps-spongebob-120`. Codes: `games/spongebob120` and `games/spongebob60` (same caves, `build_codes.py --60`).
The first version runs at 120 on the Retroid. The GAME.md below is that version's: the current one is `games/spongebob120/GAME.md`.
New here (run from the repo root, states in `out/spongebob120/st`): door2.py opens an area from the Jellyfish Fields door; areas.py plays in it and looks for flashes.

Tools in `spongebob-120-tools/` (run with `./py script`; they expect `repo`, `st/`, `o/`, `h/b/libwm.dylib` next to them; the bench is still in `out/sb/t` of the worktree):
wm.py core as an object; mk.py / fin.sh original against patch with random play, flashes; mk60.py the 60 version; p4.py 3D against its straight path (shaking);
final_2d.py the same for sprites and layers; final_lat.py button to picture; final_sw.py 60 <-> 120 states; final_load.py free heap in loads;
jump2.py makes a door lead to any area (needs o/conn.bin, a dump of the names of the entry points: make it again from the ROM);
gl.py OpenGL; wide.py emulator widescreen in the core (needs core/ built with wm_wide).

Below: the GAME.md of the 120 version.

# SpongeBob SquarePants: The Yellow Avenger (Europe) at 120 pictures a second (WideMelon 120)

Game ID `AS9X 92455D59`. Target: WideMelon 120 (register 0x04FFFA80 asks for 120 Hz). `codes.txt` is **generated** by
`notes/build_codes.py` from `caves/`: never edit it by hand. The 60 fps version (`games/spongebob60`) is the same code, `--60`.

## Current status
- 2026-12-24: complete first version, measured on the Mac in WideMelon 120's core and with OpenGL. **Not tried on a device yet.**
- Native: 30 steps and 30 pictures a second in play, menus and story (loads run free, about 58). Now 30 steps and 120 pictures.
- Covers 3D (models, camera, billboards), sprites, scrolling and turning layers, palette fades and brightness, both screens.
- ARM9 on automatic (x4 at 120 Hz). At x2 a few pictures in between are left out, at x1 many; the logic stays right.
- Without the register, or with the emulator at 60 Hz, the game is the original.
- To do: try it on the Retroid; play the story, the touch-screen games and the last areas.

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
The game gives all its RAM to one heap at start. The heap ends 0x20000 bytes sooner: code at 0x023C0000 (up to 0x4000 bytes), data
from 0x023C4000 (`D` in `sb.h`) to 0x023E0000. Guard for the other codes: 0x023FFDA0 = 0x023C0000. In 11 areas the heap never
had less than 261 KB free with that already taken, loads included (wrong: see `games/spongebob120/GAME.md`, "Memory for the caves"). Codes cannot write the ITCM and DTCM: `step()` patches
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
| 0x020A2AF8 | clock of the game |
| 0x020F70C4 | table of levels: name, factory, overlay |
| [0x023AF960] + 0xC, + 0x10 | doors of this area, 0x18 bytes: from, trigger, level id, spawn hash (h * 33 + c), quest, silent |

## Tests (2026-12-24, on the Mac)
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

## Scripts of the third version (`tools/steps/`, run from the root)
`st.py move|cost <state>` jumps and speeds, steps a second at x4, x2, x1 · `cnt.py` counters by steps · `twitch.py <state> <seed>` pictures A, B, A ·
`divrace.py <state> <seed> <codes> <arm9>` wrong divisions · `txt.py <state>` pace of the letters · `fin28.py <states>` random play with all
automatic · `pw3.py <refresh> <arm9> <codes>` power-on to the first room. ·
`bodies.py "0*180" <states>` physics bodies · `conv.py <state> <codes> <out>` new codes in a state saved with others · `hp8.py <codes> <png> <states>`
health with 3 to 8 bubbles in a wide picture · `flow.py` speed of the waterfall · `milk.py`, `milkn.py`, `fall.py` milking jellyfish.

`tools/steps/`: odds.py how often a chance taken in each step comes up; heapw.py free memory of a state; conv2.py moves a state to codes that take less of the heap, or to the original; goto.py makes a door lead
to any area and measures the load; cyc.py ten trips in a row.

The 60 fps codes with the same tools: `mk60st.py <states>` makes the states, then `SB60=1` in the environment. `dice.py <states>` who asks for random
numbers; `odds.py gongs|sound|light 0|1` chances taken in each step; `pics.py "0*280" <states>` pictures against the original's.
