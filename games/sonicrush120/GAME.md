# Sonic Rush (USA) at 120 pictures a second (WideMelon 120)

Game ID `ASCE 5DAD0049`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-23: acts, bosses, title, menus, map and special stages draw up to 120 different pictures a second.
- The first version was tried on the Retroid: the world shook during play, and menus and much of the play looked like 60. The
  shaking was a mistake in these codes (see "The shaking") and is fixed; the menus are at 120 now.
- **This version was tried on the Retroid** by the player, by eye, with ARM9 on automatic: it feels very smooth. The earlier
  faults were not gone through one by one, nor every scene. All figures here are from the Mac, in WideMelon 120's core.
- **Use ARM9 x2 or more.** At x1 the DS has no time left for the picture in between in 6-99 % of the steps (zone 8's acts almost
  never get it); the game is still right, but it looks like 60 there.
- The buttons answer sooner than in the original: see "Buttons".
- The game itself is untouched: 60 steps a second, as the original.
- Still at 60: the credits, wireless, and the time between two scenes while the game loads. Tails' screen in boss fights keeps
  its own ~26 a second.
- Without the register, or with the emulator set to 60 Hz, the game is the original.

## Why this way
The original already runs one step and draws one picture per VBlank. So the logic stays at 60 and there is one more picture,
half way between the last step and this one. At 120 Hz a step has two VBlanks, so this adds no delay:

| | VBlank S | S+1 | S+2 |
|---|---|---|---|
| work | logic, send half-way 3D | send real 3D | next step |
| screen | | half way | the real state, when the original shows it |

Everything is done where the engine hands its picture to the hardware, not object by object, so all acts and bosses share it.

## Buttons
Time from a press to the start of the first picture that shows it, on any of the two screens: 16 moments of the press over one
step, jump or run from standing still, ms (mean, and range):

| | original | 120, buttons read at the VBlank | 120, now |
|---|---|---|---|
| zone 1 act 1, ARM9 x4 | 29.3 (21.4-37.1) | 18.8 | **13.6** (5.7-21.4) |
| zone 3 act 1, x4 | 29.3 | 18.8 | **13.6** |
| zone 8 act 2, x4 | 29.3 | 18.8 | **14.6** |
| boss of zone 5, x4 | 29.3 | 18.8 | **16.7** |
| the same four, x2 | 29.3 | 18.8 | 15.7, 15.7, 16.7, 18.8 |
| the same four, x1 | 28.2, 28.2, 28.2, 29.3 | 18.8, 18.8, 26.1, 24.0 | 17.8, 18.8, 26.1, 19.8 |

- The first picture that shows a press is the one in between, so it shows half of the first movement; the real one comes one
  refresh (8.4 ms) later.
- INPUT in `frame.s`: a step does not need all the time up to the picture in between, so it starts as late as the last steps
  allow (the longest one, and 48 lines of margin) and reads the buttons then. A step that suddenly needs more skips its
  picture in between. X, Y and the touch screen are sampled by the ARM7 on its own; the wait does not change when.
- Cost: pictures in between lost in 24 stages, 1200 steps each: the same within 4 steps at x2 and x4. The wait uses 4-12 %
  more host CPU in the JIT. Pace: over 1200 steps, 0-3 VBlanks of 1/120 s more than without the wait, fewer than the original.
- Logic at 120 was not tried. It could take about 4 ms more off the mean (the press waits for half a step, 8.4 ms, and
  would wait 4.2), but speeds, timers, animations and boss patterns all count steps, so every one would have to be rescaled and
  rounding would change the runs. Not worth the original behaviour.

## The shaking
The ground (backgrounds 2 and 3) keeps only the place inside a tile, 0 to 7, in its scroll registers; the rest of the camera's
place is in which part of a map in main RAM is copied to VRAM. The first version moved the registers half way but not the map, so
at each tile the picture in between put the ground several pixels away from the sprites. Now the map has its own half-way part
(MAPX, MAPY, MAPTILE, MAPMIX in `places.s`).

Each layer measured against the others in every picture in between (registers, maps in VRAM, OAM), random buttons, 400 pictures:

| | before | now |
|---|---|---|
| ground out of place, 16 acts, both screens, ARM9 x4 | 49-91 % of the pictures in between | **0 %** |
| the same after steps that lost theirs (x1, 8 stages) | not measured | **0 %** |
| parallax, line by line, over 1 pixel from the middle | not measured | 0 % in 22 stages, 0.1 % in one; 12.8 % of 156 lines in zone 2 act 2 (see Not checked) |
| sprites that stand still in the level | not measured | at most 1 out of place per stage (x4) |

Zone 1 with the first version, ARM9 on automatic: 52-67 % of the moving pictures in between had the ground more than 1 pixel
off, by 4 pixels on average, and 6-15 % moved it backwards. Now 0-2 %, and those are the game's own shake of the screen, in
even steps.

Also found and fixed on the way: loose vertices reached the 3D engine during the logic and made stray triangles; parts of bosses
that are put away (128 units in one step) were drawn half way there; so were digits that change place.

With an odd camera speed the ground moves for example 2, 1, 2, 1 pixels: the DS has no half pixels.

## When it looks like 60
- With ARM9 x2 and x4 at most 1 % of the steps lose their picture in between, never more than 4 in a row (24 stages).
- With x1, 9-99 % lose it.
- **Automatic ARM9** (x2 while the game is at 60 Hz, x4 at 120): nothing is lost by the change. Zone 1 from power-on, map, act,
  pause, restart, leaving, coming back and losing two lives: 97-100 % of the pictures in between, at most 2 missing in a
  row (during loads), and the rate changes once, at start-up. The first version was the same in play, but went to 60 in the
  menus and the map. With the speed changed at random during play (x1, x2, x4) it recovers by itself.
- **Saved states** do not keep the display's rate, only these codes' memory of having asked for it. With the first versions, a
  stage state loaded just after starting the emulator ran at 60 Hz and half speed until the next change of scene, and a menu
  state could run at double speed. Now the rate is asked for in every step.
- After a very slow step no more pictures are lost: only the late start (buttons) is off, about 11 s, as PEAK comes down.
- The emulator needs about twice the host CPU of the original (per emulated second on the Mac's JIT: zone 1 act 1 86-98 ms
  against 194; boss of zone 5 190 against 370). Mario Kart DS's 120 codes need 350-420 there. A device that cannot keep up shows
  fewer pictures or runs slowly, and nothing here can see it.
- Halting instead of watching the line counter while a step waits to start saved nothing measurable.

## Widescreen (optional)
Apart from the 120 codes: `caves/wide.s`, built into `../sonicrush120wide/codes.txt`. That folder has to be applied after the
120 codes, as it rewrites three of their words (WIDE120 in `notes/build_codes.py`). The acts show 43 more pixels of level at each side of
each screen that **has room for them where it is shown**: 342 x 192, 16:9, nothing stretched. The app knows its layout and says
which ones do (none, top, bottom or both), and can change it at any moment. A screen without room stays as the original: on the
Retroid, with a 4:3 display for the bottom one, only the top one is wide. It needs widescreen on, OpenGL and a WideMelon 120 with register 0x04FFFA84; otherwise the game is as without it. It works with the 120 codes or alone at 60 Hz. **Played on a Retroid Pocket Duo** with
the 120 codes, by eye: no figures from there.

**How.** The emulator draws the sides when the game asks. The game's ground is a map of 512 pixels, so there is room: the map begins
48 pixels before the screen and more of it is copied. Sprites, rings and zone 2's water line are drawn up to the new edges.
Both engines draw the marker. In each it goes to the left edge only if the screen that will show that picture is wide (W_LEFT: the
game decides the change of screens during the step, before drawing the marker), so elsewhere it is in its original place.
The map stays laid out for the sides until the act ends even if no screen has room any more: making it again would show.
The camera is not touched, so neither is what depends on it.

**Where.** All acts of zones 1 to 7, and zone 8's two numbers. Title card, bosses, menus, map and special stages stay as they are.
The change happens while the picture is all white; a pause stays wide.

**What is seen in the sides**
- Enemies and objects do not appear suddenly: the game already loads them 256 pixels before the screen.
- Rings did, at about x 264. Their margin is 59 pixels now instead of 16, so a ring starts to exist 43 pixels earlier. It is the only
  thing that wakes up sooner. At most 15 at a time of the 64 there is room for (12 in the original).
- Past the start and the end of an act there is no level: the last block of 64 pixels is repeated. It looks like more of the same
  ground, with a small seam in some acts (the arches of zone 2).
- Rings turn in another phase than in the original, on both screens, as their turning starts with the first one there is.
- Switching the codes on inside an act spoils two pictures (1/60 s), and loading a state one.
- When a screen gains or loses its sides (rotation, another layout, a second display) its marker takes up to 5 pictures
  (1/24 s) to move, as it is drawn before it is shown. The rest is right at once. If that happens in the game's pause, the marker
  waits until the pause ends, as the game does not draw it again.
- The sky of zones 2 and 7 is a picture of just 256 pixels: the sides show it reflected.

**Checked on the Mac**

| What | Result |
|---|---|
| All of main RAM after each step's logic, against the original, 16 acts: 700 steps with the 120 codes, 600 without | no change in the player or the camera; what differs is lists for drawing, sprites, rings and sound. Zone 4 act 2 has the 120 codes' extra step after losing a life, with or without this |
| Bosses, menus, map, special stage (19 scenes, 250 pictures each), with room on both screens | same pixels as with the 120 codes only, but 32 and 7 pixels in two pictures of one scene |
| Bottom screen without room against the original's, 60 Hz, 10 acts, 700 pictures each (rings with their old margin) | same pixels, but 2 pictures in zone 2 act 1, at the edge |
| Room on no screen, only the top one, only the bottom one and both; 16 acts, 1500 pictures each, 18 changes of screens, pauses (rings with their old margin) | a wide screen shows the same whether the other is wide or not. One without room: the same pixels as with the 120 codes but in 0-31 pictures of each run, by the edge: most likely what is just coming in, which is now drawn half way as its last place is known |
| The same, with the screens that have room changing at random about every 50 pictures | right from the 6th picture on, but for the marker in a pause |
| Switching on | from power-on through the menus to an act, with the 120 codes and without; and inside an act (zones 1 and 2) |
| Sprites in use | at most 51 of 128 |
| WideMelon 120 in an Android emulator, OpenGL, zones 1 and 2 | right in each layout; second displays, sizes and rotation were changed inside an act: top on 16:9 and bottom on a 1280x960 display (only the top one wide, whole marker below); the other way round; two 16:9 displays (both); top on 4:3 and bottom on 16:9; one display with either screen; both screens side by side or in portrait (none) |
| Cost on the Mac's JIT, 3 acts | emulator thread +1-3 %; 2D thread +13-23 % with one wide screen, +34-35 % with both |

**Not checked**: figures on a device;
whole acts from start to end; more than 48 pixels at each side (wider than 16:9), where the picture stays normal; the
app's hybrid layouts (only by the unit test of where there is room).

## How it works
- `caves/frame.s`: STEP asks for 120 Hz while the stages' overlay or the menus' (title, map, special stages, last
  stage) is loaded. PRESENT replaces the wait for the VBlank: half-way
  picture, wait, the game's own VBlank work, real places back, real 3D, wait. If the logic took more than a VBlank the
  half-way picture is skipped. The sound driver's part of the VBlank work runs once per step.
- `caves/stream.s`: during the logic the 3D commands are written down instead of sent (matrices are also sent, the game reads
  them back). Then they are sent twice: first with each matrix and vertex averaged with the last step's (models matched by
  their work area, command by command), then as they are. An axis that turned over 60 degrees is not averaged, nor
  a place more than 64 units away (nothing moves over 50 in a step), nor models drawn a different number of times.
- `caves/places.s`: backgrounds, the per-line table of the parallax, sprites and zone 2's water line. Sprites are matched by
  the object that draws them; a move over 8 pixels only counts if it goes on from the last one. Rounding is always to the same side, so what stands still in the level moves with it.
- Nothing is mixed when the camera jumps more than 64 pixels in a step or the screens change places.
- Guards: the main program's codes check the main loop's first word; the stages' ones the overlay's **first** word (see Lessons).

## Measured (WideMelon 120's core on the Mac)
Random buttons, 24 stages (two acts and the boss of each zone), states made by writing the zone and act numbers.

| What | Result |
|---|---|
| All of main RAM after each step's logic, 24 stages, two runs of 1000-1500 steps, with pause and screen swap, ARM9 x4 | equal but for sound, VBlank count, timer records and stack leftovers, until an act is reloaded. The ground's maps and the nodes of the copy queue differ on purpose |
| After losing a life | everything one step later than the original; compared with that shift, equal again (8 cases) |
| ARM9 x1 and x2 at 120 Hz | equal too, same number of steps a second; at x1 many steps without the picture in between |
| Real pictures against the original's, 400 steps per stage, ARM9 x4 | same pixels in 16 stages; in the others only the water flashes below, a few palette animations or loads (1-22 pictures), and the one-step shift after losing a life (2 stages) |
| Title, menus, character choice, map, special stage, last stage, records, 400 steps | logic as equal as the original's at two ARM9 speeds; same real pictures in 13 of 19 scenes. The rest differ after a load of another length, or as the original does between ARM9 speeds; special stage: 4 pictures of 300, transparency only |
| Special stage, 30 s with a random stylus | same rings as the original; 120 pictures a second on the lower screen against 60 |
| Different pictures a second while moving | 1.9-2.0 per step on the screen where Sonic runs; less when a background moves under 1 pixel a step |
| 3D parts in half-way pictures, distance to the middle | median 0.01 pixel |
| Codes on, 60 Hz only | RAM equal (sound and water leftovers in two of four runs) |
| 40 s of random buttons, 24 stages, interpreter and JIT | no freeze |
| Power-on, menus, act, pause, back to the map, act again, L+R+START+SELECT | works |
| Sound, 20 s | same length and loudness curve (correlation 0.91-0.98) |

The original flashes the wrong palette above the water about ten times a second with ARM9 x2; these codes do not (LATER in
`frame.s`).

## Not checked
- On a device: figures (pictures a second, time per picture), which renderer was used, and each scene and earlier fault one by
  one.
- Ends of acts, results, defeating a boss, Blaze's story. The last stage only ran for a few seconds from a forced start.
- The special stage was entered by changing the scene that follows an act, not through its own way in; its way out was not run.
- Zone 2 act 2: 20 parallax lines under the water measure more than 1 pixel off. The pattern repeats there, so the measure may
  be wrong; not settled.
- Three pictures in between show a copy of Sonic too near when a special stage starts.
- The emulator skipping 3D pictures (Vulkan's frame skip): the 3D would be one picture behind the backgrounds.
- Wireless: meant to stay at 60 by a condition that was never run.
- In 3D scenes a camera that turns over 60 degrees in one step can give one odd half-way picture.

## Memory map (USA)
| Address | What it is |
|---|---|
| 0x02000B24 | main loop: tasks 0x02037C60, sprites to OAM 0x02036A0C(engine), swap 0x02000C30, wait 0x02000C48, VBlank work 0x0203005C |
| 0x02087CB8 / 0x02087CC4 | loop flags (0x400 << engine: per-line table on; 0x1000 << engine: new table) / copy for the VBlank handler |
| [0x02072C78 + 4 * engine] | screen: background places +0, BG2/BG3 affine +0x28/+0x38, OAM +0x8A8, sprite pool +0x10A8, its lists +0x14A8 |
| 0x02250440 / 0x0225043C | queue of copies to VRAM: first and last node; new node 0x02035C58, emptied by 0x020363F0 in the VBlank work |
| 0x0236AAFC + 0x64 * engine | the ground's two maps (BG2, BG3), made by 0x0233B684 from the camera's block of 64 pixels on |
| 0x02087CB0 / 0x02087CBC | function and overlay of the next scene; list of scenes at 0x02054DEC, 28 bytes each: overlay +4, function +8 |
| 0x022C5C80 | first word of the overlay: 0xE92D4010 stages, 0x20001C01 menus |
| 0x02087CDC + 0x14 * engine | per-line table: register +0, two buffers +4, bytes per line +0xC, index +0x10 |
| 0x02032D2C, 0x02032480, 0x0206B244, 0x0206AA38 | draw a sprite (r0 = animator: engine +0, x +4, y +6) |
| 0x0206B768 | draw an object's sprite (world place minus camera) |
| 0x02025268 / 0x02025364 | send 3D commands / a display list. 0x020315E0: draw a model |
| 0x0236AAD8 + 0x64 * engine | camera x +4, y +8 (8 bits of fraction). +0xC8 flags: 0x200 the screens change places |
| [0x0236AC18] | zone 2's water: state +4, line +8, one byte per engine |
| 0x022C457C / 0x022C457D | zone / act (2 = boss) of the next stage |
| 0x0236AA7C, 0x0235BED8 | margin of the rings around the screen |
| 0x0236ABA0 | the camera's flags: 0x200 the screens change places after this step, 0x400 how they will be (set: engine B on top); done by 0x02338728 |
| 0x022C449E | the zone's digit, in the name of its sound file (0x02083744 is the music's number, not the zone) |
| 0x023DF000-0x023E0000 | the widescreen codes; the first 16 bytes are their data |
| 0x023B0000-0x023DA800 | these codes and their buffers; free from 0x0236ACA0 up to the ARM7 program and from 0x023A6F24 to 0x023E0000 |

## Lessons
1. The menus' overlay is shorter than the stages': the end of the stages' code stays in memory. A guard there is true in
   the menus too. Check the overlay's first word.
2. With a fast ARM9, blocks of `stm` to a full geometry FIFO overflow the emulator's queue and commands are lost (broken 3D
   at x4, perfect at x2). Look at GXSTAT before each block.
3. The VBlank work changes the loop's flags, and the loop then overwrites them with the handler's copy: update both when it
   runs twice.
4. Test at every ARM9 speed: x2 alone looked perfect. Count pictures at x1 too, not only equal memory.
5. A scroll register can hold only part of the place. Before moving it half way, find who fills the map it shows.
6. Counting new pictures does not find shaking. Compare each layer's place with both neighbours, in every picture.
7. Match by nearest place only while the move is believable: things that are recycled (tunnel parts, digits, parts put away)
   must not be averaged.
8. Registers written straight by the logic are overwritten by the second VBlank work of the step (the map's transparency).
9. Starting a scene by force from another leaves its memory taken, and the new one can grow over the codes. Change the scene
   that follows a normal exit instead.
10. Ask for the display's rate in every step, not only when it changes: a saved state brings back the codes' fields but not the
    emulator's rate.
11. Test from power-on through the menus too, not only from states made inside an act.
12. A mode that only some scenes have needs two flags, "available" and "being shown". The marker moved with the first one, so bosses
    lost its left part. Compare the scenes that must not change pixel by pixel: checking that they do not ask for sides missed it.
