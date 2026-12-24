# Mario Kart DS (USA) at 120 pictures a second (WideMelon 120)

Game ID `AMCE 59604513`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-24: 2827 codes. The whole game asks for 120 Hz, not only the races. Way B of `docs/METHOD-120.md`: 60 steps, 120 pictures.
- **At 120, with a real half-way picture**: races of every kind, replay, title demo; title, main menu, class, character, kart
  and cup selection, records, options, emblem editor; pause; the lower screen's map; the race display; results panels; the
  countdown and GOAL signs; credits (upper screen). New: **poses of characters, balloons and animated objects, and textures
  that slide** (water, lava, clouds, boost pads), and the lower screen's map in the scene shown before a battle.
- **60 on each screen (30 in the original)**: the fly-over before a race or battle and the award scene. They draw 3D on
  both screens with one 3D engine, which takes turns: 120 / 2 is the most it can do.
- **Still at 60**: textures that change drawing; materials that change color; sprites that change their drawing or color instead of
  moving; the clock's digits; what jumps from place to place; the credits' text (it moves less than a pixel a step).
  Wireless and Wi-Fi are left as the original on purpose (never played).
- Confirmed by the player on the Retroid: it runs well and the kart no longer shakes (61875fb). Everything after that
  (sparks and smoke, menus, poses, textures and all of the above) is **measured on the Mac only**.
- The game itself is untouched: 60 steps a second. The same buttons give the same race, step by step.
- Known: after a screen with a kart loads, the kart's idle turning starts one step (17 ms) later than in the original.
- Without the register, or with the emulator set to 60 Hz, the game is the original.

## Why this way
The original already runs one step and draws one picture per VBlank (59.8 different pictures a second). Two ways to 120:
1. Logic at 120 with everything rescaled: physics, drift, items, CPU karts, random numbers and ghosts are all per step,
   so races, ghosts and records would stop matching the original.
2. **Chosen**: logic at 60 and one more picture, half way between the last step and this one.

Drawing half way usually costs delay. Here it does not, because at 120 Hz a step has two VBlanks:

| | VBlank S | S+1 | S+2 |
|---|---|---|---|
| work | logic, draw half way | draw the real state | next step |
| screen | | half way | the real state |

Time from a key press to the start of the first picture that shows it, 8 phases of the press: original 41.4 ms on average,
120 version 24.7 ms (x4 and x2 alike). That first picture is the half-way one; the real one came 8.4 ms before the original's.

## How it works
- `caves/frame.s`, RENDER replaces the call to race_render: asks for 120 Hz, draws the half-way picture, swaps, waits for the
  VBlank, draws the real one. If the logic alone took more than one VBlank, the half-way picture is skipped.
- `caves/menu.s`, MENU is called at four points of every turn of the scene loop (the game's own pointer 0x02175584, never set
  by it). In a menu the turn's 3D is written down and sent twice, half way and real; background and window registers go
  through SHADOW (103 words of the game that hold their addresses, TABLE) and sprites are matched with the last step's
  (SPRITES). Slides of up to 18 pixels a step are halved; bigger ones only if the last one went the same way (a cursor
  jumping 20 is not a slide).
- `caves/menu.s`, RACE2D: the same for a race's sprites and the lower screen's map (its matrix and center are halved);
  PANELS does the results panels and the upper bar. The clock's digits and the time trial's trail are never halved.
- `caves/frame.s`, TWOCAM: scenes with 3D on both screens draw both views in each step instead of one.
- `caves/anim.s`: joints and textures. Every animation is an object of the 3D library with a frame number, written by the
  logic once a step and read while drawing. ANIM keeps the number each one was drawn with in the last step; in the half-way
  picture JOINT gives the library the number in the middle and sets its own interpolation flag for that call (it mixes the two
  poses' turns and makes them turns again; nothing is averaged word by word). SLIDE works out both frames of a texture and
  averages them, counting without whole turns, because the library has no half frames there. The game's numbers are only read.
  Left whole: an animation that starts again (one picture per loop), more than 2 frames in a step, and textures that jump
  (more than 0.06 of the texture a step, but for those of 0.1): sheets of drawings such as Rainbow Road's and Waluigi's lights.
  The big signs (3, 2, 1, GO, GOAL) use the same code.
- 120 Hz is asked for in every turn, so a save state cannot leave the game at 60.
- `caves/interp.s`: before the half-way picture the drawn values of the camera, karts, course objects, items and particles
  are replaced by the average of the last two steps; after it they are put back. What moved more than CUT (64 units) on an
  axis (respawn) is drawn as it is; when the camera cuts, everything is. Angles are averaged the short way round.
- Values that drawing itself advances (polygon ids, item box angle, a kart's flicker) are put back too, so they advance
  once per step.
- Guard: the code sits behind overlay 1 (0x021D0600-0x021DA300). Nintendo WFC loads overlays 0 and 3 there; then the two
  patched instructions get their original words back.

## The shake (first version) and its fix
Measured with the polygons of the core's geometry engine (sixteenths of a pixel): how far each part of the model is, in the
half-way picture, from half way between its two neighbours. In a drift the original moves the model some 0.1-0.2 pixels
a step on screen; the half-way pictures put it up to 1.8 pixels away, somewhere else each time, body, driver, wheels and
shadow together. On a device that draws several times the original size it is several pixels, 60 times a second.
- Cause: rounding. The camera's matrix has a rotation in 1/4096 units and the translation -(eye * rotation). Both were
  averaged. Halving the rotation loses up to half a unit, which is multiplied by the world position (100 units and more),
  and the averaged translation did not include that loss. The kart is only 3 units from the camera, so it shows there most.
- Fix (EYE in `interp.s`): the translation is worked out again from the averaged eye and the averaged rotation, as the
  game does. Every step of 8 modes and courses was checked to follow that formula (within 0.00012 units).
- Also (CAMCUT): at a cut (the finish line, a respawn, the replay's cameras) the camera was not averaged but the karts were,
  so one picture had the kart up to 14 pixels away. Now nothing is averaged in that step.

| Distance to half way, pixels (mean / 99 of 100) | First version | Now |
|---|---|---|
| Mario, kart body, drifts on Figure-8 | 0.49 / 1.38 | 0.03 / 0.11 |
| Mario, kart body, after the finish | 0.27 / 1.83 | 0.06 / 0.18 |
| Toad (light), kart, 50cc | 0.44 / 1.39 | 0.04 / 0.15 |
| Bowser (heavy), kart, 150cc | 0.46 / 1.44 | 0.04 / 0.31 |
| Everything within 6 units, Waluigi Pinball 150cc | 0.82 | 0.20 |
| Other karts, items and scenery at 6-15 units, Delfino | 0.28 | 0.03 |

The first two rows were driven with hardly any real drift (the automatic driver held R without hopping again). With real
drifts in both directions: 0.04-0.09 on average, 99 of 100 under 0.24-0.51.

Checked again after the changes to the particles, 6 drives (Mario, Toad, Bowser; 50, 100, 150cc): the kart's parts are off by
the same 0.06-0.07 on average as in 61875fb, so the shake did not come back. Repeat this whenever `interp.s` changes.

What was left was mostly the characters' poses, which changed once a step; see "Poses and textures".

## The flicker of sparks and smoke, and its fix
Measured by matching every particle in memory with its polygon in each picture (texture, polygon id, alpha).
- An orange spark lives **one step**, somewhere else each time, and a wheel has one in only about half of the steps: the
  original sparkles by design. The half-way picture did draw it, with the same size, texture, color, transparency and order,
  but where the kart will be half a step later: 6-8 pixels ahead on average, up to 17. So each spark was seen twice in two
  places, and often behind the wheel, that is missing, in one of them. The same for the first step of blue sparks, smoke,
  dust, grass, snow and boost flames, because a new particle has nothing to be averaged with.
- Fix (PSET, PARTS): an emitter's movement is known, so what is born in a step is drawn half of that movement back. A new
  emitter has no last position: if its particles follow it, or it is an endless one (smoke), it takes the movement of the kart
  it is at (2 units / 16 around). Bursts that stay in the world (stars, broken boxes) are drawn where they are.
- Second flaw: particles found their buffer by a hash of the address. In a race 20-76 of 220 shared theirs with another, in a
  mission 213 of 450; the second of two alive was drawn unaveraged. Now each has its own place, from the layout of the set.
- The size a particle has got to (+0x34) is averaged too; bursts of sparks grow off center and were 1.6 pixels off.
- Third flaw (TILT), older than this: in the first step after a hit a kart starts to use the matrix at +0x184, which held
  old values; averaged with them the whole kart was missing from one half-way picture.

| Sparks and smoke: pixels away from their place at the wheel (mean / 95 of 100) | Before | Now |
|---|---|---|
| Orange sparks, Mario, Figure-8 50cc, both directions | 5.9 / 10.1 | 0.10 / 0.30 |
| Orange sparks, Mario, Figure-8 150cc | 7.8 / 14.5 | 0.14 / 0.38 |
| Orange sparks, Toad 50cc; Bowser 150cc | 5.9 / 8.2; 8.6 / 13.0 | 0.12 / 0.26; 0.14 / 0.33 |
| Blue sparks, first step (6 of them) | 6.9 / 8.7 | 0.2 / 0.3 |
| New smoke, Mario 50cc | 6.6 / 8.8 | 0.18 / 0.39 |
| Boost flames; item box pieces, Figure-8 | 3.1; 4.8 | 0.1; 0.1 |
| All new particles, Frappe; Cheep Cheep; Sky Garden; Waluigi | 2.2; 4.3; 3.2; 4.1 | 0.3; 0.3; 0.2; 0.5 |

Real pictures have exactly the original's particles in every step checked. Half-way and real ones have the same number of
polygons within a few (1640 at most, the limit is 2048). What is missing from one of the two is crossing the screen's edge.

## Poses and textures (2026-12-24)
Compared with the version before (a346f28), which the comparisons below had proved against the original.

| What | Result |
|---|---|
| Driver's body away from half way, pixels (mean / 95 of 100), Mario drifting on Figure-8 | 0.128 / 0.49 before, 0.083 / 0.23 now |
| Toad 50cc; Bowser 150cc (the part of him that moves most) | 0.114 / 0.41 to 0.088 / 0.21; 0.151 / 0.53 to 0.070 / 0.22 |
| Everything else (kart, wheels, sparks, smoke, other karts, scenery), 8 drives | same polygons as before, in every picture |
| Sliding textures, 15 courses | about 23000 moves half way; whole only the lights of one Rainbow Road material (105) and one jump in Yoshi Falls |
| Joint animations, 51 states, 40 s each | all half way but the picture where a loop starts again |
| Real pictures, 12 places, 20 s, x4 and x2 | 0 of 14400 differ from the version before, on both screens |
| Every kart, the race and the camera: 50 states at x4, 45 s; 10 against the original, 60 s | 0 steps differ |
| ARM9 x4 and x2, 45 races of 25 s (32 courses, 150cc, battle) | 0 half-way pictures skipped in 67500 steps, before and now. The latest was ready at line 95 of 192 at x2; the new work takes about 1 line of 263 on average |
| ARM9 x1 | same race; 8-10 % of the half-way pictures skipped in 150cc (6-8 % before): not the speed to play at |

The mean still has pictures in it where a polygon was matched with its neighbour (one of them hidden); the median is 0.04.

Two faults found on the way and fixed:
- **A flash**: for one refresh, before a race or battle appeared, a picture with PAUSE and wrong colors. A fade is drawn half
  way, and the jump to black that hides a new scene was too. Now a jump of more than 4 of 16 in a step is never halved.
- The lower screen's map in the scene before a battle was at 60: that display (type 4) had been left out with those without map.

## Measured (WideMelon 120's core on the Mac, ARM9 x4 unless said)
"Equal" = all of every kart's memory, the race status and the camera, compared at every step with the same buttons.

| What | Result |
|---|---|
| 32 courses, GP 50cc with 8 karts, 45 s each (again with the fix) | equal, 2693 of 2693 steps on each |
| 168 s races with the fix: Figure-8 100cc (player 2nd) and 150cc (8th), both to the results; Baby Park and Yoshi Falls 150cc; Figure-8 150cc with Bowser and 50cc with Toad | equal, 10051 steps each; at x2 every kart's position and the race status equal too |
| Rivals' mean speed, Figure-8 (units a step, slowest to fastest of the seven) | 100cc 5.43-5.83, 150cc 6.75-7.16, the same in both versions; 59.83 steps a second in both |
| ARM9 at x1 with 120 Hz, Figure-8 150cc, 60 s | same race (one step of 3590 not comparable: no sample outside the drawing); 13 of 1500 half-way pictures skipped in 25 s, 112 in Bowser Castle |
| ARM9 at x4 and x2, Figure-8, Bowser, Waluigi, Rainbow Road, 25 s | none skipped (2 repeated pictures on Rainbow Road) |
| Before the fix: three 215 s races (player got lost, CPU karts raced) | equal, 12863 steps each |
| Before the fix: Figure-8 (3 laps, won) and Baby Park (5 laps, 3rd), to the results | equal, 10470 steps; same laps, places and points |
| Time trial, 3 laps, new record | race status and camera equal; one word at the place of a fourth kart, which does not exist in this mode, differs |
| Time trial against the ghost of that race; its replay | ghost equal; replay as the time trial |
| VS, balloon battle, mission 1-1, 60 s each | equal |
| **With the fix for sparks and smoke**: 32 courses 45 s; 7 drives full of drifts (4 courses, 50/150cc, Mario, Toad, Bowser) 40 s; Figure-8 100cc and 150cc to the results | equal in every step; at automatic speed (x2 at 60 Hz, x4 at 120) 3 more, equal |
| The same: battle, mission, VS, ghost 60 s; time trial and replay | equal; only the word of the kart that does not exist differs, as before |
| ARM9 at x2; codes on without 120 Hz (Figure-8, Delfino, 45 s) | equal |
| All of RAM after 60 s (Figure-8, Bowser Castle) | only sound, timers, drawing leftovers and the patch differ |
| Different pictures a second, 32 courses, 21 s, ARM9 x2 | 119.3-119.7; less only while the screen is black after a fall |
| Real pictures against the original's | same pixels, except up to some hundreds around objects such as Lakitu |
| Half-way pictures: pixels unlike anything near them in both neighbours | usually 0-20 of 49152, worst seen 448 (texture shimmer) |
| From power-on: menus, fly-over, race, pause, quit, menus; a battle; the title's demo | 120 Hz from the second second on |

### The whole game at 120 (races measured again with the final build)
| What | Result |
|---|---|
| Races 60 s: Figure-8, Bowser, Waluigi, Delfino, VS, mission, ghost | equal, 3590 steps each |
| Battle, Rainbow Road 60 s | equal but 1 and 2 steps where a kart's flicker word was sampled while drawing |
| Time trial 60 s | only the word of the kart that does not exist, as before |
| Kart's parts away from half way (Figure-8, Delfino); sparks and smoke (Figure-8, desert) | the same figures as before the menus |
| Menus: title, records, options, emblem editor's menus | every picture of the original is there, on both screens; as many steps (1-3 more in 30 s) |
| Drawing an emblem | 3 of 1733 pictures of the upper screen and 14 of the lower are not identical |
| Menus with a kart | equal until a load; then only the kart's turning is a step late (polygons: exactly the original's) |
| Sprites in the options, steps where they moved | 4421 half way, 200 whole (jumps, new ones) |
| Map: Figure-8, Delfino | 1610 and 308 moves half way, 0 whole |
| Key or touch to the first picture that shows it, class menu, 8 phases | original 40.9 ms, 120 version 24.2 (x4 and x2 alike) |
| Key in a race | 41.4 ms and 24.7 |
| A route by touch, with taps while panels slide | same screens; the lower screen has every picture of the original |
| Sound of 16 s of menus | same length and level, loudness follows with 0.991 (original x4 against x1: 0.998) |
| Codes on without 120 Hz: options, 25 s of race | every picture identical. Grand prix menus: identical until the race, which has another random seed |
| ARM9 at x1 in menus | loads take longer in the original as well: as many steps (options 998 and 996) |
| Fly-over, award scene | same state in every step; only leftovers of the spare camera differ |

### With the OpenGL renderer (the one the player uses)
Everything above was drawn by the software renderer. The core's OpenGL renderer was then run on the Mac (desktop OpenGL 4.1
instead of ES 3.2: same shaders, another driver), original against 120, both in OpenGL:

| What | Result |
|---|---|
| Character screen, title, options, records, emblem menus, credits | every picture of the original is there, on both screens |
| Figure-8, a drive with drifts in the desert, pause, mission | the same but one picture of the upper screen in each |
| Battle; race end and results; fly-over; award | 37; 757; 8; 169 pictures of the upper screen not found (software: 33; 761; 8; 169), so not due to the renderer |
| Different pictures a second | as in software: 118-120 in races |
| Desert drive at 2x size, pixels round the kart unlike both neighbours | 0.28-0.50% in one kind of picture, 0.33-0.54% in the other: neither stands out |
| Smoke in a drift, 4x size, by eye | stays at the wheels in every picture |
| Fly-over and award | sharp pictures and copies at the DS's size take turns, as in the original, twice as fast |

## Not checked
- Pauses, item hits and wins were seen only as random play met them; poses of characters other than Mario, Toad, Bowser and
  the one of the Delfino state were not looked at one by one (they use the same code).
- OpenGL on the device's own driver, and how long its pictures take there (a Mac's speed says nothing about it).
- On a real device: poses, sliding textures, the fix for sparks and smoke, menus, map, signs, results, fly-over, award and credits.
- The award was reached by poking memory, not by winning a cup; the trophy page after it was not seen.
- The time trial's results menu was not seen to slide; course previews of VS and battle were only run, not measured one by one.
- Particles that the game updates every other step were only seen in the desert (sand); mini-turbos of CPU karts were not
  told apart from the player's.
- Wireless and Wi-Fi: they are meant to stay as the original, by a condition that was never run. The WFC guard was
  tried up to its setup menus, without a connection.
- Whole cups, mirror (not unlocked in the save used), shine runners, the other battle stages, missions other
  than 1-1 (bosses included).
- Emulated ghost download, and other regions of the game.

## Memory map (USA)
| Address | What it is |
|---|---|
| 0x020487FC | scene loop (turn starts at 0x02037A40) |
| 0x0203A0DC / 0x02062464 / 0x02062284 | race scene step / race logic / race_render (ARM) |
| 0x020B2EC0 | returns 1 when paused (**Thumb**) |
| 0x02037658, 0x0200C894, 0x0214A9D0 | swap and wait, wait for an interrupt, G3X_Reset |
| [0x0217AA34] | race state: +4 step counter, +8 pictures drawn |
| [0x0217AA4C] | camera: eye +0x24 (and +0x9C, / 16), target +0x90, matrix +0x30 (translation = -(eye * rotation)), +0x24C != 0 when it draws on both screens |
| [0x0217ACF8] | karts, 0x5A8 each: position +0x80, matrices +0x120, +0x150, +0x184 (tilted), wheel angle +0x3A4, flicker +0x384, flags +0x4C (bit 25: draw with +0x184) |
| [0x0217B4D0] | course objects: list +0, count +4. Object: type +0, position +4, scale +0x1C, matrix +0x28 |
| [0x027E00CC] | 14 item sets of 0x44: list +4, size +8, in use +0x10. Item: position +0x50, matrix +0x94 |
| [0x0217B01C], [0x0217B024], [0x0217B02C] | particle sets: emitters +4. Emitter: particles +8 and +0x14 |
| particle set | emitters +4, free +0x10; numbers of emitters +0x34 and particles +0x36; the emitters start at +0x5C, the particles 0x10 after the last one |
| emitter (0x9C) | resource +0x20 (its first word's first word: flags, bit 15 = particles follow; +0x3C: 0 = endless), position +0x28, age +0x4C |
| particle (0x44) | position from its origin +8, rotation +0x20, life +0x24, age +0x26, texture +0x2C, alpha and polygon id +0x2E, size +0x30 (fixed), scale +0x34, origin +0x38 |
| 0x02175584 | function called at four points of a turn of the scene loop (r0 = 0-3); [0x02175580]+0 = VBlanks a turn, +0xA = 3D on |
| [0x0217B330] | race display: OAM tables +4 and +0x408, lower screen's type +0x828, upper bar +0x84C, map matrices +0x858 and +0x878 |
| [0x0217B3C0]+0xA0 | slide of the results panel (255 to 0) |
| [0x0217B014] | big signs: list of models +0x20 (**0 when there is none**), its first's joint animation +0x10 (frame, ratio, data) |
| [0x0217AC98], [0x0217AC84] | cameras of the upper and lower view when both screens have 3D |
| [0x021755FC] | race status: random seed +0x47C, +0x494, +0x498 |
| [0x021759A0] | race configuration: course +0, mode +8 (0 GP, 1 TT, 2 battle, 3 VS, 4 mission, 5 Wi-Fi), display +0xC (0 race, 1 title demo, 2 replay, 3 fly-over, 4 other demo, 5 award, 6 credits) |
| 0x023CDEC0 | next race: course +0, mode +8, class +0x10 (0-2: 50, 100, 150cc), player's character +0x68, kart +0x6C (poke in the menu) |

| animation (library) | frame number +0 (20.12), resource +8, function +0xC, next +0x10. Resource: kind +0, frames +4, flags +8 (joints; bit 0 = between frames) |
| 0x02064628, 0x02087E84 | write the frame of the driver's pose; of nearly all others (0x0209B6xx-0x0209B7xx: some course objects) |
| 0x02015274 / 0x02014C5C | joint: from an animation / from a resource and a frame. 0x02015788 / 0x02015894: the same for a texture |

## Lessons
0. Never average a view matrix's translation on its own: average eye and rotation, then work the translation out again.
   Counting strange pixels at 256x192 did not show it (it is one pixel there); positions of polygons did at once.
1. The random seed comes from the clock while the race loads. Comparisons must start from a state saved after that, or even
   two runs of the original at different CPU speeds are different races.
2. Compare the last sample of each step: at the middle VBlank the averaged values can still be in memory.
3. A fast host (JIT, no 3D) hid a crash: a Thumb function called as ARM. Always run the interpreter with 3D too.
4. Look for what is drawn while the kart **moves**. Standing still hid the third kart matrix; without it the kart shook by
   4 pixels at 60 Hz in some places.
5. A particle's memory is reused at once: average only when its age is exactly one more than last step. **What is born in
   this step must be moved back with what it is born at**: drawing it "where it is" makes short-lived effects flicker.
   A value that starts to be used in this step has no last value either: average it only if it was in use before.
6. Check pictures, not only state: real ones must be the original's pixels, half-way ones must lie between their neighbours.
7. `notes/scenes.py` makes the states (needs the core's test host in HOST): course, class, character and kart.
8. Check that the automatic driver does what is being tested: its first "drifts" were straight driving with R held (no spark
   was ever drawn), so the flicker was not seen before the player saw it.
9. Run a race from the countdown after every change, not only the scene being worked on: the signs' code was tried at the
   finish, and it froze every race as soon as there was no sign on screen.
10. "All the original's pictures are there" depends on how strict the match is. When pictures are missing, compare with the
   original at another ARM9 clock too (loads), and compare polygons: they tell a late animation from a wrong half.
11. In a game with the Nitro 3D library, look for the animation objects before averaging matrices: scan RAM for words that point
   to a resource header ("J", "M" and its kind), hook who reads their first word, and give the library half a frame.
12. Never halve a jump of the brightness: it is there to hide something. To find flashes, look for a lit picture between two dark
   ones along random play, on the original too.
13. Count new pictures per screen and per second along random play, original against codes: it showed the map left at 60.

## Checks of docs/METHOD-120.md, section 5
| Place | Checks | Result |
|---|---|---|
| Races of every mode, 32 courses, 50-150cc (50 states) | every kart, race and camera, step by step, 45 s | equal, 0 steps differ (final codes) |
| Races, battle, mission, VS, time trial, ghost (11) | the same against the original itself, 60 s; one at ARM9 x2 | equal |
| Kart, sparks, smoke, scenery (3 drives, final codes; 8 before) | polygons of every picture | exactly as in a346f28, whose kart moves as in the version the player confirmed (61875fb) |
| Menus, race, battle | random buttons, 3 seeds, 60 s each | no stop, never stuck at 60. "Flashes" it reports are the map's gravel and the course pictures changing, which the original has too |
| From power-on, automatic ARM9 | 10 minutes of random buttons, 2 seeds | no stop, 120 Hz all the time |
| Race start | the flash described above | gone; none in 6 other random plays |
| OpenGL: 2 menus and scenes, 4 races, battle | pictures of the original | all there, 120 new a second above, 0 GL errors |
| Codes on at 60 Hz: race, menu, scene before a battle | 1500 pictures each | identical |
| Key in a menu | time to the first picture | original 50.0 ms, codes 29.2 |
| Nintendo WFC's setup, entered from the menu with the codes on | the game's own words are back | yes, and its menus go on (not connected) |
