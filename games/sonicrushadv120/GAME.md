# Sonic Rush Adventure (USA) at 120 pictures a second (WideMelon 120)

Game code `A3YE`. Same method as `games/sonicrush120` (branch or folder of that name): read its GAME.md first. The engine is
a relative of Sonic Rush's, but rewritten: no address and few functions are the same. `codes.txt` is **generated** by
`notes/build_codes.py` from `caves/*.s`: never edit it by hand.

**No spoilers**: the player has not played this game. Notes and reports speak of stage numbers only.

## Current status
- 2026-12-23: first codes for the platform stages. Measured on a computer in WideMelon 120's core, never on a device.
- 38 stage numbers of 0-45 (all but the bosses 3, 6, 10, 13, 16, 20, 23, 24) plus one act already under way, 240 steps each,
  the same random buttons, ARM9 x4: a picture in between in every step. The first step is left out below: the rate changes there.
- The real picture is the original's, pixel by pixel, in 12 of the 39 runs (2, 4, 7, 9, 14, 15, 19, 31, 34, 39, 40, 45).
- **Open fault**: in the other 27 it differs in some steps, most from step 131 on (26 to 46 steps; 107 in stage 12). Looked at closely
  only in stage 29: 44-57 pixels of the player's 3D model while it rolls. The size in the others was not separated from the first
  step's. Taking out the MODEL, TRAIL or DRAW_A hook does not change it in stage 29. Not explained yet.
- Main RAM after each step differs from the original only in drawing buffers, as far as was looked at; stages 9 and 19 show
  differences at 0214F000 and up, and 7, 8, 33 and 41 in a buffer near 0230xxxx/022Fxxxx, not yet explained one by one.
- Not checked: that ground, sprites and 3D are really half way (as in Sonic Rush, "The shaking"), ARM9 x1 and x2, codes from
  power-on, menus, map and boats, whole stages, a real device.
- Bosses and everything that is not a platform stage stay at 60: STEP's guard asks for a word of the stages' overlay.

## Next
1. Compare the geometry commands of the original's picture and of the real one in a step with the roll (writes to
   0x04000400-0x04000600). Suspect, not proven: state left by the picture in between, or by the matrices sent during the logic.
2. Layers against each other in the pictures in between; then ARM9 x1/x2, power-on, long runs.
3. Bosses: they have their own frame and swap (below). Then menus, map, boats. Widescreen is a later piece of work.

## How a step goes
Main loop 0x02000C34 (from 0x02000C44): step 0x020795BC, wait 0x02079974, VBlank work 0x02079684.

| Site | Was | Cave |
|---|---|---|
| 020795D4 | bl 0207BB4C, buttons | INPUT: starts later, newer buttons |
| 02079618 | bl 0207DAA8, all tasks (logic and drawing) | STEP: asks for 120, starts writing the 3D down |
| 02079634, 0207963C | bl 0207D730(engine), sprite pool to OAM | OAM: which sprite is in which OAM entry |
| 02000C54 | bl 02079974, swap and wait | PRESENT: picture in between, then the real one |
| 020798E4 | bl 020D8814, sound driver | SOUND: not twice in a step |
| 02009BE4 | bl 0200895C, the ground | GROUND: called later, half way and then real |
| 020D36BC, 020D37AC | send a 3D command / a display list | OPN, SENDDL: written down |
| 02083C94, 02030A3C | draw a model / the ribbon | MODEL, TRAIL: marks for the matching |
| 0208067C, 02080B5C, 020815D0, 02081D34 | draw a sprite (one engine x2, both engines x2) | DRAW_A to DRAW_D |
| 0207D578 | new entry in the sprite pool | ENTRY |

What is better than in Sonic Rush: the ground is not patched. The function that draws it only reads the camera, so it runs twice,
with the camera half way and with the real one. The water line is a VBlank task that reads the same camera, so it follows.

## Memory map
- 0213D19C system: +0 VBlanks in this step, +4 flags (2 no swap, 4 no OAM, 8 window), +8 which engine is on top, +0x1C frames
  to wait (0 in all stages), +0x20 steps shown (++ in the VBlank work: put back after the picture in between), +0x24 3D flags,
  +0x28/+0x2C swap parameters. VBlank count: 027FFC3C.
- Registers' copies: engine A 0213D2C0, B 0213D264 (pointers at 02111F30): +0 x, y of backgrounds 0-3, +0x10 windows, +0x20 blend,
  +0x28/+0x40 affine 2 and 3, +0x58 brightness.
- Per-line tables: 4 of 0x14 bytes at 0213D214: register, two buffers, bytes per line, +0x10 index, +0x12 flags (1 on, 2 new
  data, 4 step ready). The VBlank handler in ITCM (01FFB6F8) changes the index.
- Sprite pools: pointers at 0211212C: +0 count, +8 OAM, +0x808 entries of 8 bytes (next at +6), +0xC08 32 heads, +0xC48 tails.
- Animators: engine +4, x +8, y +0xA; the two-screen ones: engine A x, y +0x68, B +0x6C.
- Camera of the ground: 02133AC8, 0x70 per engine: +0 flags, +4 x, +8 y (12 bits of fraction), +0x1C/+0x1E shake, +0x30/+0x34
  maps in main RAM, +0x38/+0x3C parallax, +0x6E water height. Engine B forgets the shake for the place inside a tile.
- Camera of the objects: 02139620, 8 per engine (x, y); shake at 02139600. Objects draw in 02071D98 (r11 = 0: placed with the
  camera). Rings 02007Cxx-02007Exx and the water's surface 0200E070 draw by themselves.
- Stage number: u16 0213947C. Parallax functions by stage: 02118B88. Stages' overlay at 02152960.
- Bosses: other overlays, system flags 6, their own frame and swap at 0207FDAC-0207FE6C (sprites at 0207FE28/30) and direct
  matrix writes at 020D4148-020D41AC.
- Free: 023A9000-023E0000 did not change in 48 states. Used: see `notes/build_codes.py`.

## Lessons
- For tests, any stage can be entered from the map: 0205CD48 = E3A02000 | stage number (test only, not in the codes).
- In a step with a picture in between, the picture shown when the step ends is the one in between; the real one comes a VBlank
  later. Labels crossed in a test look like a fault in every picture.
- The bench's scripts were lost once with the temporary folder: findings go in this file as soon as they exist.
