# Spider-Man: Battle for New York at 120 fps (WideMelon 120)

Game ID `AC9P DE182785`, internal name `SMBFNY`, European ROM. The codes are **generated**:
`.venv/bin/python games/bfny120/notes/build_codes.py` writes `codes.txt` from `caves/*.s`. Never edit it by hand.

## Current status
- **2026-12-25: play at 120 steps a second (way A) is what `codes.txt` delivers.** Measured on a computer only, in WideMelon 120's core. Not tried on the Retroid.
  The older version (way B: 60 steps, pictures in between) is `codes.txt` of commit 6cc8913.
- Next: the player tries it on the Retroid. See "Not checked".

### Done
- **Play (A)**: the game itself moves 120 times a second: moves, jumps, physics, collisions, animations, camera, and the player's answer to a button.
  Decisions of enemies, damage, timers and random numbers stay at 60 a second, so they are the original's.
- **Menus, comics, texts, fades, loads (B)**: the game's 60 steps, with a picture between two where something moves.
- Each picture goes out in the step that makes it, and the buttons are read as late as the work of the last steps allows (`late_play`).

### Coverage
| Check | Where | Result |
|---|---|---|
| Final pass: walk with the codes from mission 0 to the slot screen after the last (`walk.py`) | 29 of 29 parts, each ended by the game's own "part won" message | no hang, play at 120 in all |
| Final pass: random buttons, 10 s, seed 3, x4 (`pass.sh`) | 29 of 29 parts | steps within 3 of the original's 600; longest still picture 0.2 s; no second stuck at 60; flashes 6, original 12 |
| Final pass: random, 60 s, 3 seeds, x2 | p1 and p0_1 | steps within 0.5 %; flashes 6-13, original 12-26; one second at 60 (p1, seed 2, second 57) |
| Final pass: random, 10 minutes, x2 | p2 | no stop; steps 35108, original 35019; flashes 56, original 126; stuck at 60 in at least 10 seconds of 600 (472, 481-492: cause not looked for) |
| Speed (table below) | Goblin, Spider-Man | run within 0.5 %, jump height within 0.1 %, time in the air 55/55 and 47/48 steps |
| Difficulty, 15 s of the same random buttons (`harm.py`) | boss fights p2, p5, p7, p21, 44 pairs of new seeds | health lost 174.7 original, 174.2 codes, difference -0.5 +- 9.9; hits 4.3 and 4.5. A difference under some 11 % would not be seen. Codes of the build before the late buttons; the logic is the same |
| Buttons, ms from the press to the picture | table below | 50-67 before, 17-25 after |
| New pictures a second, x4 / x2 / x1 | p12, p17; p2, p16 (build before the last camera fix) | 120 / 120 / 118, 120 / 119 / 118; 115 / 116 / 114, 120 / 118 / 117. Original 59-60 |
| Pictures left out of 480 (`cost.py`) | p2 p5 p7 p14 p16, x4 and x2 | 0 to 5. p2 at x1: 18 |
| Sprites and layers that go back and forth (`shake`) | p1, p12, p17 | 0 |
| Death and retry (`die.py`) | p16 | same steps, same screens, back at 120 |
| Boss beaten with the codes (`endm.py`) | p7 | goes on to mission 8 by itself, at 120 |
| Saving (`save.py`) | mission 0 to 1 | both write the same bytes; power-on with that save loads mission 1 |
| 60 Hz display with the codes on | p2 | 60 steps a second, 179 of 180 pictures equal |
| Codes turned on in mid play, pause pressed fast, power-on (`modes.py`) | p2 | 60 steps a second of the game's clock |
| OpenGL (`gl`) | p2, p12 | 116 and 120 new pictures a second, 0 errors |

Boss beaten, death, saving and the pictures left out were run on builds before the last camera fix; the rest on the final codes.

**Buttons** (`bench120.py delay`, final codes), ms from the press to the first changed picture:
| Action | Original | Codes |
|---|---|---|
| Spider-Man (p1): B, A, RIGHT, L, R | 50 | 17 |
| Spider-Man (p1): Y | 50 | 25 |
| Spider-Man (p1): START | 50 | 21 |
| Goblin (p0): B, A, RIGHT, R | 67 | 17 |
| Upgrades menu: DOWN | 50 | 21 |
| X, UP, the stylus | no change on the screen in the original in the places tried | - |

### What stays at the original rate, and why
- Decisions, artificial intelligence, damage, timers, random numbers: 60 a second, on purpose. At 120 they would change the difficulty.
- Camera shake and landing shake: the original jumps to a new place every 4 steps (15 a second). There is no path between two places.
- 3D that still moves in one picture of two (`still.py`, 4 s of random play): 0.8 % of the moves in p5, 1.2 % p9, 2.8 % p7, 3.1 % p16, 5.5-5.8 % p0, p2, p17,
  10-12 % p14, p15, p19, p21, 6 of 34 in p12. The groups looked at in p15, p19 and p21 are those shakes; in p16, a strand of web in the 8 last pictures of its
  life, when Spider-Man is hit (not fixed).
- Energy rings (mission 12), explosions, flashes, animated textures: drawings that change, with nothing between two of them.
- Fades: brightness has 16 levels, most steps have no level in between.
- The lower screen in play: a still picture, 2-3 changes a second in the original too.
- A step that comes late loses its extra half: that step is the original's, at 60.

### Speed and difficulty, original then codes (4096 = 1 unit; random play is the same buttons on both)
The three seeds here gave less damage with the codes in p2, p5, p7 and p21. It was chance: 44 new pairs give none (`harm.py`, above).
```
p0_0 run 2 s: 17763 17839 steps 139 139
p0_0 jump: lowest, highest, steps in the air (-9036, 0, 55) (-9031, 0, 55)
p0_0 short jump (-3230, 0, 30) (-3223, 0, 31)
p1_0 run 2 s: 25926 26041 steps 137 137
p1_0 jump: lowest, highest, steps in the air (-6504, 0, 47) (-6498, 0, 48)
p1_0 short jump (-1968, 0, 24) (-1962, 0, 24)
p2_0 seed 1 15 s: health lost 110 110 in hits 4 4 | boss lost 64 64 in 2 2 | steps 899 899
p2_0 seed 2 15 s: health lost 130 110 in hits 4 4 | boss lost 96 125 in 4 3 | steps 899 899
p2_0 seed 3 15 s: health lost 200 135 in hits 4 5 | boss lost 55 0 in 1 0 | steps 899 899
p5_0 seed 1 15 s: health lost 130 130 in hits 2 3 | boss lost 0 0 in 0 0 | steps 899 899
p5_0 seed 2 15 s: health lost 230 130 in hits 4 3 | boss lost 50 50 in 1 1 | steps 899 899
p5_0 seed 3 15 s: health lost 110 110 in hits 3 3 | boss lost 55 55 in 1 1 | steps 899 899
p7_0 seed 1 15 s: health lost 210 200 in hits 5 5 | boss lost 0 0 in 0 0 | steps 899 899
p7_0 seed 2 15 s: health lost 130 40 in hits 3 1 | boss lost 0 0 in 0 0 | steps 899 899
p7_0 seed 3 15 s: health lost 130 170 in hits 3 4 | boss lost 30 0 in 1 0 | steps 899 899
p12_0 seed 1 15 s: health lost 25 25 in hits 1 1 | boss lost 0 0 in 0 0 | steps 898 899
p12_0 seed 2 15 s: health lost 25 25 in hits 1 1 | boss lost 0 0 in 0 0 | steps 899 899
p12_0 seed 3 15 s: health lost 25 25 in hits 1 1 | boss lost 0 0 in 0 0 | steps 899 899
p15_0 seed 1 15 s: health lost 150 150 in hits 3 3 | boss lost 0 0 in 0 0 | steps 899 899
p15_0 seed 2 15 s: health lost 200 200 in hits 4 4 | boss lost 224 224 in 1 2 | steps 898 899
p15_0 seed 3 15 s: health lost 200 200 in hits 4 4 | boss lost 240 240 in 1 1 | steps 899 899
p16_0 seed 1 15 s: health lost 390 390 in hits 4 4 | boss lost 0 0 in 0 0 | steps 899 899
p16_0 seed 2 15 s: health lost 500 500 in hits 5 5 | boss lost 0 0 in 0 0 | steps 899 899
p16_0 seed 3 15 s: health lost 690 690 in hits 7 7 | boss lost 0 0 in 0 0 | steps 899 899
p17_0 seed 1 15 s: health lost 150 150 in hits 2 2 | boss lost 0 0 in 0 0 | steps 899 899
p17_0 seed 2 15 s: health lost 100 100 in hits 2 2 | boss lost 0 0 in 0 0 | steps 899 899
p17_0 seed 3 15 s: health lost 250 225 in hits 5 4 | boss lost 305 305 in 1 1 | steps 899 899
p18_0 seed 1 15 s: health lost 210 210 in hits 5 5 | boss lost 0 0 in 0 0 | steps 899 899
p18_0 seed 2 15 s: health lost 160 160 in hits 4 4 | boss lost 0 0 in 0 0 | steps 899 899
p18_0 seed 3 15 s: health lost 210 210 in hits 5 5 | boss lost 0 0 in 0 0 | steps 899 899
p21_0 seed 1 15 s: health lost 260 240 in hits 7 8 | boss lost 0 0 in 0 0 | steps 899 899
p21_0 seed 2 15 s: health lost 330 280 in hits 7 7 | boss lost 0 0 in 0 0 | steps 899 899
p21_0 seed 3 15 s: health lost 310 220 in hits 6 7 | boss lost 100 0 in 1 0 | steps 899 899
```

### Way B, the older version
- 2026-12-24, first version, complete: 1295 words of caves. **Measured on a computer only**, in WideMelon 120's core. Not tried on the Retroid.
- The original already runs at 60 steps and 60 different pictures a second. **The logic is not run at 120**: it keeps its own
  60 steps, untouched, and the game itself sends one more real 3D picture between two steps, with everything halfway
  (camera, models, poses, bones, shadows, sprites, menus). It is the approach of `games/usm120`, same engine.
- 118-120 different pictures a second in play at ARM9 x4, 116-120 at x2, 98-119 at x1. All 22 missions tried, a few seconds each.
- Without 120 Hz (register `0x04FFFA80` does not read 2) the game runs as the original, at 60.
- Next: try it on the Retroid. See "Not checked".

## How it works
- The engine is a later version of Ultimate Spider-Man's (Vicarious Visions "Alchemy"): same 7 draw lists, instances with two
  buffers, camera, sprites. No address is the same. Read `games/usm120/GAME.md`, "How it works", for the order of the two
  pictures, the late buttons and what happens when there is no time for the halfway one.
- Different here: no catch-up step and no delta time (the limiter block at 0x02178CE4 is off), no VBlank count in the game
  (`vblank` counts them in its interrupt), the sending has to be waited for (`start_send`), the cartridge streamer's
  reads left for the step have to be kept (`send_lists`).
- **Characters with +0xDE = 1** (Spider-Man, the bosses) get their bones written straight into the model, with no second buffer.
  `pose.s` keeps the last step's just before (site 0x02096D0C). Without it, a Spider-Man standing still showed the new
  pose in the halfway picture already: 85 different pictures a second instead of 120.

## Play at 120 steps a second (`caves/play.s`)
The original takes 60 steps a second in play. With the codes the game itself moves 120 times a second, and every second move ends exactly
where the original's step ends:
- Before each STEP of the game goes an **extra half step** (`HALF` = 1): the same STEP with its logic call (0x02028EC8) replaced by one that
  moves what moved in the last step (objects, animations, camera, far background) by half, collides, and draws. Then the game's own STEP runs, and the
  things that did their first half do only the other half.
- **One integrator moves everything** (0x020904B4, two axes of {speed +0xC, acceleration +0x10, top +0x14} at object+0xA4). Half 1 speeds up and moves `v >> 1`,
  half 2 moves `v - (v >> 1)`, so nothing is lost by rounding and no speed, jump or acceleration has to be rescaled. A mark in the first word of the axis
  says that the other half is due. A speed set by the game between both halves (0x02086150, 0x020860F8) takes off what half 1 had moved.
- **Counters are not touched**: decisions, artificial intelligence, random numbers, damage and timers run only in the game's own step, 60 a second. That is
  why the difficulty is the original's. The exception is the player: when a button changes, the player decides in half 1 (`decide`),
  so a button is seen by the next move, 1/120 s after.
- Animations: half of the time in each half. The engine already mixes poses by quarters of a frame. Keys with the flag "keep" on every frame
  stopped the pose at 120: `hold` believes the flag only when the next key is more than a frame away.
- Camera 0x0200DC24: filters with a strength k. Half 1 uses `k/2 + k*k/8` from a copy, and the STEP starts again from the real one.
- The camera's change to other settings (distance, height) is made by an object with a speed of its own (0x0200B284): half 1 goes half of the way and
  gives the speed back (`tween`). What the camera drops a step after a fall (+0xE0) is halved with the filters.
- What a character carries (0x0215F50C) is placed by it in the STEP: half 1 takes it along (`KIDS`).
- Objects moved by their own decision (hovering bosses): the picture of the whole step shows half of that move (`lag`); the game's own place is not changed.
- Menus, comics, texts, fades, loads: the last step did not update the objects, so the codes go back to a picture between two steps (mode 2).
- When a step comes late the extra half is left out, and that step is the original's.

### Where it can differ from the original
- Contacts and ledges are looked for twice as often: a landing or a grab can come half a step (1/120 s) sooner, up to half a step's way apart.
- The player reacts up to half a step sooner.
- `bench120.py same` does not apply to play: the pose of a whole step is half an animation frame ahead of the original's. Use `notes/at120/first.py`.

### Memory: the codes need 80 KB of the game's heap
- A code lowers the end of the main heap (literal 0x02028E44, 0x023E0000 -> 0x023CC000) before the game creates it, about 8
  frames after power-on. Every other code waits for that literal.
- The heap is **not** half empty, as it looks at the start of a level: the game keeps every animation it loads and fills the heap
  in 20-40 s of fighting. When it is full it throws the oldest out and goes on. With the end at 0x023CC000, at 0x023A0000 and at
  0x02390000 it goes on the same. The original with the smaller heap: 0 pixels of difference at steps 1500, 2600 and 3400 of a fight,
  the last two with the heap full.
- The code only does it while the game is starting (pointer 0x0216147C still 0). **With a save state made without the codes the
  game stays at its original 60**: checked with two. Its heap reaches the old end, and with the caves there it would fill them with
  animations and hang. Saves of the game itself (cartridge) have nothing to do with this.
- From power-on with the codes, 120 s with 75 of them of random fight in mission 2: the heap fills up to 0x023CBF24 and stops there.
- There is no other room: 0x023E0000 up belongs to the ARM7 (its code is there) and the ARM9 may not touch it.

## Measured (way B, commit 6cc8913)
`notes/measure.py` (needs a computer build of the core, `notes/host_steps.diff`). Random buttons, one second in each mission.

**Different pictures a second** (steps a second between brackets; 59.1 instead of 59.8 is the sum starting one step in):

| Scene | Original x1 | 120 x4 | 120 x2 | 120 x1 |
|---|---|---|---|---|
| Goblin: running | 60 | 120 | 120 | 117 |
| Goblin: running and jumping | 60 | 120 | 119 | 118 |
| Goblin: street fight | 59 | 119 | 118 | 105 |
| Goblin: climbing walls | 60 | 120 | 119 | 117 |
| mission 0 | 59 (59.8) | 118 (59.1) | 118 (59.1) | 114 (59.6) |
| mission 1 | 59 (59.2) | 118 (59.6) | 118 (59.5) | 116 (59.2) |
| mission 2 | 60 (59.8) | 119 (59.6) | 118 (59.6) | 112 (59.6) |
| mission 3 | 60 (59.8) | 120 (59.1) | 117 (59.1) | 102 (59.6) |
| mission 4 | 59 (59.8) | 118 (59.1) | 117 (59.1) | 112 (59.6) |
| mission 5 | 60 (59.3) | 120 (59.1) | 120 (59.6) | 117 (59.1) |
| mission 6 | 60 (59.8) | 120 (59.1) | 120 (59.1) | 117 (59.6) |
| mission 7 | 60 (59.8) | 118 (59.6) | 116 (59.6) | 115 (59.6) |
| mission 8 | 60 (59.8) | 120 (59.1) | 119 (59.1) | 114 (59.6) |
| mission 9 | 60 (59.8) | 120 (59.1) | 118 (59.1) | 113 (59.6) |
| mission 10 | 60 (59.8) | 120 (59.1) | 120 (59.1) | 119 (59.6) |
| mission 11 | 60 (59.8) | 120 (59.1) | 117 (59.1) | 114 (59.6) |
| mission 12 | 58 (58.8) | 118 (59.6) | 116 (59.6) | 98 (58.5) |
| mission 13 | 60 (59.8) | 120 (59.1) | 120 (59.1) | 118 (59.6) |
| mission 14 | 60 (57.2) | 120 (58.0) | 118 (58.5) | 109 (57.5) |
| mission 15 | 60 (59.8) | 120 (59.1) | 119 (59.1) | 117 (59.6) |
| mission 16 | 60 (59.8) | 120 (59.1) | 120 (59.1) | 115 (59.6) |
| mission 17 | 60 (59.8) | 120 (59.6) | 120 (59.6) | 116 (59.6) |
| mission 18 | 60 (59.8) | 119 (59.1) | 118 (59.6) | 110 (59.6) |
| mission 19 | 60 (59.8) | 120 (59.1) | 119 (59.1) | 116 (59.6) |
| mission 20 | 59 (59.8) | 118 (59.1) | 118 (59.1) | 117 (59.6) |
| mission 21 | 60 (59.8) | 119 (59.1) | 119 (59.1) | 113 (59.6) |

**Where it does not reach 120, and why**
- Nothing moves (a mission's opening message, pause, a menu at rest): the picture is the same, in the original too.
- Steps too long for two pictures (many enemies, ARM9 at x1): the halfway picture of that step is left out.
- Menus, logos, intro and comic panels: what slides gets its halfway place (77-100 % of the changes in the seconds where things
  slide, 162 changes in 4 s against 87). Fades and drawings that change instead of moving keep their rate: nothing is in between.
- Effects that change their drawing (flashes, animated textures) change 60 times a second.

**Whole pictures against the original's**, pixel by pixel at x4: all equal in missions 0, 1, 6, 8, 9, 10, 17-20 and on running and climbing;
in the others a median of 0 to 2,700 of 49,152 pixels. Seen in the pictures: the characters whose bones are written straight, shadows
and flashes. The original sends its 3D while the logic already writes the next step, so it shows part of the next one, and how much
depends on the speed: the original at x4 differs from itself at x1 as much. Here each picture is of one step.

**Logic**: memory at the same step and buttons, original against codes, word by word:
- 22 missions, 200 steps: only the cartridge cache, the music and old stack contents differ, and the bones the game computes while
  sending, one step ahead.
- Mission 2, 3000 steps with the heap full, x4 and x2: **0 words of the heap differ**. Mission 7, 2400 steps: 1 word, not traced.
- So speed, jumps, blows, timers, enemies and camera are the original's.

**Nothing hangs**: 22 missions, 40 s each of random buttons with pauses, x2: with deaths, "retry" and quitting to the menu.
Every load is at the same step as in the original and takes the same or up to 0.2 s less.

**Buttons**: from the press to the first changed pixel, mission 0, A, B and right: 58 ms in the original, 16 at x4 and x2, 25 at x1.

**Sound**: 25 s of mission 2 without silences over 0.3 ms, same loudness second by second.
**Power-on**: works, same screens; every fade is at the same step as the original.
**Without 120 Hz, codes on**: 73 of 90 pictures equal to the original's, the others differ in up to 149 pixels (the same cause as above).

## Memory map
| Address | What |
|---|---|
| 0x02000DA8 | main loop: `bl STEP`, then 0x02000DB0 reads the buttons |
| 0x02028E68 | STEP: sends the last step's 3D, logic (0x02028EC8), clears and fills the draw lists, swap (0x02028F30), VBlank, sprites |
| 0x0209238C / 0x020923C8 | start sending the lists / wait for it |
| 0x020978C8 / 0x02097894 / 0x02097828 | cartridge streamer: stop / one read allowed / start the next |
| 0x0209F0B0 | wait for the VBlank, also used by fades and loads. 0x0209EFDC: the interrupt |
| 0x02161474 | parts of the game: +8 render manager, +0xC streamer |
| 0x021614F4 / 0x021614F8 | mission 0-21 / part of it. Table 0x020B1A8C, 0x1C each |
| 0x02172AF0 / 0x02172EFC | sprites of the step, main / sub screen |
| 0x01FFC05C | writes the bones of a model: (animation, model, time) |
| instance | +0x28 + 0x30 * i matrix (+0x8C = next i), +0x14 * i pose (+0x88 = next i), +0xD0 model, +0xDE = 1: bones written straight |
| camera | two blocks of 0xE0 at +4, +0x1C4 = next, in each +0x30 view, +0x60 and +0xA0 projections |
| senders | model 0x01FFCDEC, actor 0x01FFE510 and 0x020939B4, camera 0x020867F0, shadow 0x02094BC8 |
| sprites | 0x0208E024 object, 0x0208BB24 text, 0x0208BA5C string, 0x0208B9EC letter |
| 0x0217A700-0x023E0000 | main heap |

The first level (mission 0) is played as Green Goblin, Spider-Man comes from mission 1 on. To enter any mission: write its number at
0x021614F4 and start a new game.

## Caves
| Where | What |
|---|---|
| 0x023CC000-0x023D0000 | bones of the last step |
| 0x023D0000-0x023D8040 | things drawn with sprites, this step and the last |
| 0x023D9000-0x023DD800 | data, and what the halfway picture overwrites |
| 0x023DD800-0x023DFB68 | code: `frame.s`, `play.s`, `blend.s`, `pose.s`, `sprites.s`. Sites and originals in `build_codes.py` |
| 0x023DFB00-0x023E0000 | tests of `measure.py`: only with the codes of 6cc8913, way A's code reaches 0x023DFB68 |

## Not checked
- Memory use during the 10 minute run, and why some 10 of its seconds stayed at 60 pictures.
- Three seeds of a minute in a boss fight (p5: cut), and the difficulty again with the final codes: its 44 pairs are of a build before the late buttons.
- The Retroid: real speed, how it feels, battery, its OpenGL picture.
- Missions played by a person from start to end: the parts were ended by the game's own "part won" message, one boss by fighting.
- The powers chosen with the stylus: choosing works the same; the button that uses the chosen one was not found in three tries.
- Emulator save states made with one version of the codes and loaded with another. States made without the codes stay at 60.
- Reset from the emulator's menu. Wireless: strings of a multiplayer mode are in the game, no menu for it was seen.
- Scenes with more than 192 models or 32 characters: what does not fit would move at 60.
- ARM9 x1 in every mission: only p2 and p16.

## Lessons
1. "Free" memory at the start of a level proves nothing: look again after a minute of play. A cache fills what there is.
2. States for testing must be made with the same heap as the codes, or the test hangs where the real thing does not.
3. A halfway picture equal to the next whole one is something with a single buffer: compare the pose buffers of what is drawn (all
   equal while the picture moves), then look for who writes the model.
4. A whole picture far from the original's: compare the original with itself at another ARM9 speed first. After a halfway picture is left
   out the even and odd ones change places, too.
5. A few seeds of random play prove nothing about difficulty: three seeds gave 2.6 sigma, 44 pairs gave zero. Use many short pairs.
6. Compare the delay with the older version too, with the same tool: way A was 4 ms slower than way B until the buttons were read late again.
7. An estimate used to choose a mode must also change while that mode is on, or there is no way back (`P_COST`).
8. A filter table is not the whole camera: look with `still.py` for what moves on one side, then hook the camera's last sum and follow the word back.
9. Object groups are destroyed before the level says it is over: anything that walks them needs a hook on the destruction (`place_gone`).
