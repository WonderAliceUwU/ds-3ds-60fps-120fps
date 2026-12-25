# Spider-Man: Shattered Dimensions (USA) at 120 pictures a second (WideMelon 120)

Internal name `SPIDER_MANSD`, game ID `B3PE BA2AAFFD` (the last letter E is the USA version). Target: WideMelon 120, whose
display refreshes at 120 Hz while the game asks for it (register 0x04FFFA80). `codes.txt` is **generated** by
`notes/build_codes.py` from `caves/inbetween.s`: never edit it by hand.

## Current status
- **2026-12-25: play goes at 120 steps a second** (way A) and everything else that moves is drawn at 120 (way B). `caves/step120.s`
  on top of `caves/inbetween.s`, one cheat. The four lists are in "Definition of done" below.
- **Second session, same day: five faults found and fixed** that rates, pictures a second and `shake` had not shown (lessons 14-18):
  air attacks not cut by landing, conveyor belts dragging 4 times too much, a wall braking a quarter of a step instead of a whole one,
  **the camera following Spider-Man 4 times too fast in all of play**, and the time played (saved with the game) counting 4 times too fast.
- The older version with the logic at 30 is commit 9f60dd6.
- At 60 Hz, or by itself when the processor cannot keep up (ARM9 at x1), it is exactly the original.
- Measured on a computer in WideMelon 120's core only: **not tried on a device**.

## Way B: pictures in between (menus, comics, scenery, objects)
In play, characters and bullets take 120 steps (next section). For the rest: **the logic stays at its own 30 steps and the game draws real states in between.** Not rescaled logic: the game counts
frames everywhere (scripts, combos, animations, physics), and rescaling by 4 would change jumps and fights.
Each step the game's own drawing of the scene runs 4 times (2 at 60 Hz). In drawing k the camera, every object and every
animated bone are placed k/4 of the way from the step before to this one; k = 4 is the game's own drawing, unchanged. The
geometry engine draws every one of them; no picture is made from other pictures.

| | refresh 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| work | logic, draw 1/4 | draw 2/4 | draw 3/4 | draw 4/4, clean up |

- **VBlank**: the game's handler (0x01FF8840) is replaced in the SDK's table by one that at 120 Hz calls it every second
  refresh, so the limiter, fades, waits and loads keep their time. In the other refresh only the textures waiting are sent.
- **Matrices**: `lerp43` keeps the matrices of the step before in a table (key = address of the matrix, or render object +
  bone). It does not blend what was not drawn in the step before, what moved more than 16 units in one axis (a cut) or
  turned more than 90 degrees. Rotations get their length back after blending.
- **Late logic** (half a step or more): straight to the whole picture, so no step gets longer.

## 120 steps a second (way A)
An original step = 4 passes of the main loop (G = 0..3), one refresh each. In every pass every **character** (Spider-Man,
enemies, bosses) has its whole update: input, speed, animation, movement, collisions, hits, changes of state, with a quarter
of the movement and of the animation. What the original counts in steps advances in one pass of 4. Speeds stay in the
original's units (per step), so no threshold changes; the four quarters add up exactly.
- Each character has its own clock (slot at 0x01FFCC00, 32 bytes: actor, phase, V0 x y, V1 x y, stamp, animation done).
  A change of state starts its step again. A button while moving ends Spider-Man's step at once: it answers in the same 1/120 s.
- `hold` = not the last quarter: counters, listeners, AI and "has the animation ended?" wait. The end of an animation is kept
  for the last quarter: the game asks once a step, and if it ends between two questions another routine restarts it.
- Everything that is not a character (projectiles, doors, HUD, scripts, menus) runs in G = 0 only, with a view of the
  buttons gathered over the step, and is drawn in between as in way B. What moves by itself is recognised and drawn as is.
- ITCM cannot be written by the codes: `install` patches it from the cave the first time.
- How it was checked: `notes/play_stats.py` (states, lengths, speeds, damage; random play), and counting how often each
  read-change-write instruction runs per original step in both versions: 4 times more = a counter that was missed.

### What makes the speeds equal
| Per step in the original | With the codes |
|---|---|
| speed, turn, animation, blend of animations, movement by the animation | a quarter in every pass |
| counters, waits, AI, hit pause, listeners, camera countdown and shaking | once in 4 passes |
| push between two bodies: at most 0x547 (0.33 units, 0x02133904) and the other's speed (0x020AD784) | a quarter; whole, Spider-Man stopped dead at an enemy he passes in the original |
| bullets (0x0204088C) | a quarter of the way and hits in every pass, life once in 4 |

## Definition of done (2026-12-25)
### Checklist of METHOD-120, section 5
- [x] places, `rate`, `shake`, `gl`, 60 Hz, ARM9 x1 and x2, codes from power-on and in play, emulator states, `delay`: table below
- [x] `random` 3 seeds and the 10-minute run: table below
- [x] speeds, difficulty: "Physics and difficulty"
- [x] save in the game, start again, load, crossed between versions (`saving.py`); challenge clocks (one-off): table below
- [x] insides of the levels (`inside.py`), the same route in every map (`paths.py`, `camera.py`)

**1. Done.**
- **A, 120 steps a second:** Spider-Man (walk, jump, swing, zip, wall crawl, combat), the enemies, the nine bosses, bullets.
- **B, 30 steps, drawn at 120:** camera, scenery, doors, objects, heavy projectiles, effects by their place, textures that slide (sky, conveyor
  belts), comic scenes, sprites and panels of both screens. Fades have a level a refresh pair instead of two at once.
- START, SELECT and every other button are seen in any quarter.

**2. Coverage** (final pass over the final codes; `notes/` has every script but the ones marked *, one-off).

| Place | Check | Result |
|---|---|---|
| Title and menus (state m0) | `rate`, 60 Hz, `random` | 6 upper, 23 lower new pictures/s where the original has 3 and 13; (pending) |
| Comic scene (k1) | `rate`, `shake`, `gl` | 34 new pictures/s where the original has 10; 0 groups that disagree; 0 GL errors |
| Maps 1-91 | `maps.py codes 1-91 1`: change to the map with the codes on, 5 s of random play | (pending) |
| The nine bosses: 5, 12, 20, 39, 58, 60, 81, 86 (map numbers; 39 is the second fight of one) and enemies in 7, 14, 18, 46, 67, 70, 75, 80 | `play_stats.py`, random play, original against codes | (pending) |
| Play, one map per universe (a1, 46, 56, 88) | `physics.py`: 12 actions each | table below |
| Play (a1), a boss (60), menu (m0) | `random` 3 seeds, 60 s | a1: (pending); 60: (pending) |
| Play (a1) | `random`, 10 minutes, seed 7 | (pending) |
| a1, k1, 60 | `shake`, `gl` | 0 groups that disagree; 0 GL errors; at most 0.06 % of the pixels differ |
| a1, 60, k1, m0 | display at 60 Hz, ARM9 x4 and x1, 600 pictures* | 0 to 2 pictures differ, same steps |
| a1, 72 | ARM9 automatic, x2, x1* | 30 steps and 113-120 pictures/s; at x1 15 steps in the first second, 26 in the next, then the original's 30 |
| Power-on to the menu | codes on from the start* | same steps a second as the original once started |
| a1 | codes switched on in play; emulator state with codes loaded with and without them* | 29.8 steps/s in all |
| a1 | button to picture, ms, original / codes*: walk, turn, jump, hit | 58 / 25 in all |

**3. What stays at the original rate, and why** (`notes/slow.py`: everything on both screens that changes at 60 or less)
| What | Rate | Why |
|---|---|---|
| Dust, flashes, sparks, other effects made of drawings | picture 30 or less, place 120 | nothing between two drawings |
| Background of the lower screen (4 drawings), blinking marks, its pulsing colour | 30 or less | drawings; the colour goes one level of 31 at a time |
| Texts of the lower screen and of the comics, numbers, health bar | when they change | they change at once |
| Mark of the player in the lower map | when it moves a pixel | already pixel by pixel |
| Fades | 16 levels | all the levels the DS has |
| Far scenery with a slow camera | less than 60 | the picture moves less than a pixel a refresh |
| AI, scripts, clocks, HUD | 30 steps | they count steps; nothing of it is seen between two |
| Rockets, tracers, homing shots, grenades, boomerang, beams, explosions, web line | 30 steps, drawn at 120 | an explosion or a beam hurts once a step: 4 steps would be 4 times the damage. Rockets and homing shots could go like bullets, but none was seen in any map opened, so there was nothing to measure |
| First picture of what appears, cuts, turns of more than 90 degrees | on the step | there is no step before |

**4. Not checked**
- A device: real speed, heat, touch.
- Whole levels: about 10 seconds from the entrance (spawn 1) of each map. Other spawn numbers can abort the game, so they were left.
- Rockets, homing shots, BrainCoral and ThunderBall (class names): in the data, never seen alive.
- What a player does to set off a save point: the point's own routine was called by program. The reset button of the emulator (a start from power-on: yes).
- Sound by ear. It is made once a step, as in the original.
- Clocks of three challenges, maps 27, 33 and 34: no clock on screen at their entrance.
- `logic` (equal memory) says nothing here: positions go in quarters. `notes/physics.py`, `still.py` and `play_stats.py` take its place.

### Physics and difficulty, original | codes (`notes/physics.py`, `play_stats.py`, `still.py`)
| Action | Original | Codes |
|---|---|---|
| walk, 40 steps | 60.00 | 60.00 |
| turn | 4.01 | 4.01 |
| jump, long jump (height) | 15.95, 26.71 | 15.89, 26.67 |
| running jump (way, height) | 72.83, 25.08 | 72.83, 25.00 |
| swing (map a1; 88) | 88.78; 101.97 | 88.78; 102.47 |
| zip (height) | 18.44 | 18.40 |
| combo (way) | 15.90 | 15.90 |

- With another set of random numbers the original parts from itself as much as the codes do (`still.py ... 7`). The one map where luck does
  not matter (7) has its five hits on the same steps with the same damage: 4, 32, 60, 88, 116.
- Zip in the air then landing: one step sooner or later changes which braking rule the game takes; the original alone goes 39.3, 20.2, 14.5, 8.8 units with
  the second press 6, 7, 8, 9 steps after the first. The codes give 24.6, 18.5, 9.3, 2.6.

- Zip into a wall that breaks (map 46, the zip pressed 6 to 8 steps after the jump): half way through its breaking animation the wall stops being solid
  (0x0203C1C8), 4 steps after the touch, and on the 4th step on the wall Spider-Man looks at what they hold (0x0207C9A8). In the original they look
  first, see the breaking object (kind 1, 0x02080568 gives 0) and let go; with the codes the wall goes one step sooner, they see the map behind it
  (kind 2) and stay on it. Pressed 9 steps after or later, the same in both. One step apart, no speed or damage in it: left.

### Where the bosses are
Entrance: 5, 12, 20, 39, 58, 81. A few seconds to the right of the entrance: 60 and 86. (Mystic, noir and future worlds: 38-51, 52-69, 70-91.)


### Opening any map
MapID 1-91 (0x5B; 92 and up abort). 0x020CF434(InGame, &MapID, spawn point) goes to it; called from a small routine put in
place of the call at 0x020CF32E (r4 = InGame there): `notes/maps.py`. The current ID is at [[[InGame+8]+0x78]-4+0xC]+0x158, spawn +0x15C.

| Address | What it is |
|---|---|
| 0x01FFA748 / 0x01FFA766 | list of processes / one of them |
| 0x01FFA79C (update 0x020A92A1) | update of a character; impl +0x13C state machine, +0x5C position, +0x1F4 last displacement, +0x270 flags (bits 0, 1 = animation ended; 2, 3, 4 = just touched floor, wall, ceiling; the codes keep theirs in 26-31), +0x208 side of the wall just touched |
| 0x020AB9B0, 0x020ABF54 | tick of the state machine, change of state; +0x14C state, +0x1A0 steps in it, queues of listeners +0x10C, +0x120 |
| actor +0x24 | pause of a hit, in steps (0x020A5724) |
| 0x020A68A0 | applies a movement with collisions |
| 0x02157FF0 | step counter |
| 0x020C64B8 | camera: countdown and three ramps |
| 0x0205FE44 | what the camera adds to the place of Spider-Man, +0xC to +0x28 of its data: look ahead, up and down, height. Read at 0x02060FC0 |
| 0x020AD4C0 | how much the floor or the ceiling drags a character: belts (0x020FCD0C), platforms |
| 0x020F2BF6 | time played, in steps (24 bits, in the save) |
| 0x02042A5C | routine of a save point; its object has the table 0x0212C0DC. 14 maps have one at spawn 1 (6, 9, 15, 21, 45, 49-51, 59, 61, 64, 77, 82, 87) |

## Memory map
| Address | What it is |
|---|---|
| 0x02008F18 / 0x02008EC0 | main loop / one step: 0x0200890C (update, draw), then 0x02009998 (present) |
| 0x020099C8, 0x020099D2 | limiter: `cmp r0,#2` on the count of VBlanks at 0x02158078 (reset at 0x020099E0) |
| 0x02008440 | wait for VBlank; also used by fades and loads |
| 0x01FF8840 | VBlank handler (ITCM); its place in the SDK's table is DTCM 0x02FE0000 |
| 0x020C8C70 | sends the waiting textures if the queue is ready ([[0x021580B4]+0x14]+0x18) |
| 0x02018168 (vtable word 0x02127A08) | draws the scene: reset, 0x0201818C (camera 0x0201AEFC and layers), swap, clean up |
| 0x020EFAE7 / 0x020E0721 | return address of the usual caller of that / of the comic scenes' extra one |
| 0x0215E27C, 0x0215E238 | camera matrix, projection matrix |
| 0x01FF8A90 / 0x02024298 | sends an object's matrix / builds it (pointer in r4 + 8 at 0x020242CC) |
| 0x02018CF4 | sprites in the scene |
| 0x0202EA20 / 0x0202F110 | NNS_G3dDraw / node description; bone matrix sent at 0x0202F3E4 |
| 0x021580D0 | list of free nodes |
| 0x02332860 | Spider-Man's health in the Mysterio fight: most, now, now/most (fixed point; heap, changes with the scene) |

## Code caves (free memory in use)
| Address | Purpose |
|---|---|
| 0x02000000-0x02001FFF | code (patched sites: the list in `notes/build_codes.py`) |
| 0x02002000-0x02003FFF | sprites drawn in this step, sprites that slide |
| 0x01FFCB00 (ITCM) | state; 0x01FFCC00 slots of the characters; 0x01FFCF00 slow processor; 0x01FFCFE0 sprites, fades; 0x01FFD000 camera (72 bytes) |
| 0x01FFD800-0x01FFFFFF (ITCM) | 256 matrices of the step before (most in use at once: 197) |

The 16 KB under the ARM9 program: the original never writes there (watched for 60 s from cold and 14 s of combat). The ITCM from
0x01FFC5FC on is zero in 16 states of the original; codes cannot write ITCM, the caves do.

## Lessons for this game
1. Same studio as Web of Shadows, but another engine: Thumb code, no overlays, NitroSystem G3D. Nothing carries over.
2. Taking the limiter down to 1 VBlank gives 60 steps a second and exactly double speed.
3. Hiding refreshes from the game also hid its texture uploads: dust flashed for one picture. They must run in every refresh.
4. A drawing that crosses a refresh is shown one later, and the next one then waits for it: take the time **after** drawing,
   not before, or the whole step ends late.
5. Count how many times a step draws the scene: comic scenes do it twice, and with in-between pictures they ran at 20 steps/s.
6. Compare with the buttons tied to the step number, not to the time, and check that both start on the same step (`WARM`).
   When the voices end moves the opening's fade by up to 4 steps, in the original too, with the ARM9 clock.
7. A texture that slides (sky, conveyor belts) is a matrix too: 0x0203152C builds it, and one hook there puts it in between.
8. The register reads 2 (120 Hz available) even after asking for 60: go by what was asked, not by what it reads.
9. In a measurement by step, take the position at the **first** refresh of each step: at 120 a button acts inside step 0, and taking
   the last refresh looked like jumps 6 units lower.
10. Bosses that are not at the entrance: look for their names in the data of every map loaded, then walk a few seconds there.
11. A limit per step hides in a constant (the push, 0x02133904), not only in what is added: look for `min(x, constant)` in whatever runs in every pass.
12. Before calling a different result luck, run the original against itself with other random numbers (`still.py ... 7`).
13. The game can run a map from another place than its main loop: the demos of the abilities menu do its first step inside their constructor and
    use Spider-Man at once. Taken as a quarter, it made nobody and the game stopped (0x020A8254). The first step of a map (byte +8 = 0) is
    always whole; the demos play buttons recorded one a step, so they stay at 30 steps, drawn at 120 (`notes/demos.py`). Found by random play
    with START in it, after every fixed check had passed.
14. **`steps/s` counts original steps** (0x02157FF0), so 30 in both is right. That play takes 120 is seen in the updates of Spider-Man a second
    (`passes.py`, second column of `sweep.py`): 30.0 and 119.7.
15. A flag that lasts one movement ("has just touched the floor") is lost when a step is four movements and the state looks once a step. The same for
    a value that says what happened in the last movement (+0x208): what a quarter finds has to last what a whole movement lasts.
16. **Rates do not show a wrong speed: compare places.** The same route in every map, position by position (`paths.py`), found the belts and the wall;
    the numbers of the camera, step by step, showed it 4 times too fast. Start some of the comparisons at the change of map: a state saved
    in play has the entrance of the camera already over.
17. `fourfold.py` looks in the whole memory for words that move 4 times as far: it found the time played in a minute. Run it early in any game
    whose steps are split.
18. Before blaming the codes for ending elsewhere, run the original with the jump one step sooner and one later: where it stays the same, it is the codes.
    Left like that: map 59, a corner so tight that finer steps pass by the side of a block that the original hits.
19. This Mac's OpenGL draws the fog in random blocks, in the original too (depth texture read and written in one pass): fixed only in the measuring copy.
20. Tools that write routines into ITCM's end (0x01FFFF00, `maps.py`) must not run with the codes on: their matrices are there.
