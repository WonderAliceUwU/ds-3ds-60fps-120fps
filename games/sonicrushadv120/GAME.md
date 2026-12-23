# Sonic Rush Adventure (USA) at 120 pictures a second (WideMelon 120)

Game ID `A3YE 84287F32`. Same method as `games/sonicrush120` (branch or folder of that name): read its GAME.md first. The engine is
a relative of Sonic Rush's, but rewritten: no address and few functions are the same. `codes.txt` is **generated** by
`notes/build_codes.py` from `caves/*.s`: never edit it by hand.

**No spoilers**: the player has not played this game. Notes and reports speak of stage numbers only.

## Current status
2026-12-23, all measured on a computer in WideMelon 120's core (interpreter, refresh rate automatic), never on a device.
- **Stages** (38 numbers of 0-45, all but the bosses, plus one act already under way): a picture in between in every step. The real
  pictures are the original's, pixel by pixel, in all 39 runs (240 steps of random buttons each).
- Pictures in between, 39 runs: the ground is half way everywhere, and so are the sprites that keep still in the level. In
  stage 18, during a shake, the original itself jumps 8 pixels. 3D models that turn fast are up to a few pixels off: the matrices
  are averaged number by number.
- ARM9 x1, x2 and x4: 97-100 % of the pictures differ from the one before, and 98-100 % of the steps are on time.
- **Menus, title and map** go to 120 too where the game runs 60 steps a second. Scenes were entered by number (Lessons). Their real
  pictures are the original's but for loads that end a few steps earlier or later. In most of those scenes the original does the
  same between ARM9 speeds; in scene 37 it does not, and there a load ends about 4 steps earlier with the codes.
- **Bosses** (3, 6, 10, 13, 16, 20, 23, 24) stay at 60: 240 of 240 pictures equal to the original's at every ARM9 speed. The original
  has a fault at x4, which WideMelon 120 uses at 120: the lower screen stands still. GXWAIT mends it.
- **Boats** (scenes 27 and 43) stay as they are: the original runs 30 steps a second there. Equal to it at x2 and x4; at x1 a few
  pictures differ, as they do in the original between speeds.
- A paused stage stays at 60: nothing moves.
- Not checked: a real device, the JIT, whole stages from start to end and their results, boats beyond their first seconds, long runs.

## Next
1. A device.
2. Bosses above 60: each screen's 3D is new 30 times a second (one screen a step, with display capture). It needs averages per
   screen and care with the captures: a large, separate piece of work. The boats are another one (30 steps a second).
3. Widescreen is a later piece of work.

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
| 020D1EE4, 020D2270; 020D2010, 020D205C, 020D2340, 020D238C; 020D2034, 020D2080, 020D2364, 020D23B0 | reflection effect: matrices straight to the port | ENVPUSH; ENVW2; ENVW3: written down |
| 020E7824 | copy to the geometry port | COPYPORT: written down |
| 0207FFC8, 02080190 | ldr r0,[r2] in the bosses' VBlank work | GXWAIT: waits for the 3D engine, line 195 at most |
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
- Backgrounds: the place "before" is read at the start of a step (SHOWN), not at the end of the last one. Some scenes scroll in a
  VBlank task, so the end of a step is too early: the picture in between flickered with nothing moving. For the same reason the
  real place is put back only if nobody wrote a newer one.
- A pattern that repeats every 8 pixels scrolls 6, 7, 0, 1: a jump back whose length less one step is a multiple of 8 counts as
  that step.
- Only two functions of the 3D library wrote matrices past the hooks (020D1E00-020D2420). Missing them left the rolling player's
  model some 50 pixels different.
- Test menus with the refresh rate on automatic: forced to 120, the original runs them at double speed.
- When comparing polygons, pair them by texture and corners, not by place in the list: clipping changes the list, and an equal
  total does not mean equal members. Scene 28 looked 33 % wrong and is 0.4 %.
- Scenes by number, from the map: 0205CD50 = E3A00000 | number (test only). Some numbers need data that is not there and stop.
- For tests, any stage can be entered from the map: 0205CD48 = E3A02000 | stage number (test only, not in the codes).
- In a step with a picture in between, the picture shown when the step ends is the one in between; the real one comes a VBlank
  later. Labels crossed in a test look like a fault in every picture.
- The bench's scripts were lost once with the temporary folder: findings go in this file as soon as they exist.
