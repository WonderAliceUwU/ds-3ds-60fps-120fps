# Sonic Chronicles - The Dark Brotherhood at 120 fps

Internal ROM name `SONICCHRON`, game ID `YWSE ACB0DF12`. Codes in `codes.txt`, sources in `caves/`.
Target: WideMelon 120 (`widemelon-120`, `docs/refresh-120hz.md`), not plain melonDS.

## Current status
- 120 fps code written and measured on a computer with WideMelon 120's core (`tools/host` of widemelon-120):
  first Green Hill fields, two battles, one chase, three POW moves.
- **Real 120** (player's requirement: 120 updates and 120 different pictures a second, no repeated or generated
  frames): reached in every moving scene measured, 118-119 a second. Characters needed codes of their own, because
  the game animates them at 30 poses a second (see "Characters at 120").
- Battles, chases and POW moves keep the original's timing (tables below).
- Known difference: walking is about 4 % slower than on a DS (see "Speed of the clock"). Not fixed.
- Tutorial videos do not need 120 (player's decision): they are left at their own pace.
- Open problem, not from the patch: the tutorial video before the first battle with POW moves hangs the game
  (see "The POW tutorial hang").
- Not checked: later zones, bosses, long sessions, other characters' POW moves, defending against enemy
  POW moves, and everything on the Retroid (player).

## Measurements (2026-12-24)
Same state saved at x1 for the three modes: original (60 Hz, ARM9 x1), original with ARM9 x2, patch (120 Hz,
ARM9 x4). Times in seconds of console time from the state.

Per second, while something moves. "Steps" = game updates; "pictures" = updates whose 3D geometry differs from
the one before, so a repeated picture does not count. The number of different screen images is the same +-1.

| Scene | Original: steps / pictures | x2: steps / pictures | Patch: steps / pictures | Without the character codes |
|---|---|---|---|---|
| Walking (Green Hill) | 30 / 29 | 59 / 57 | 118 / 118 | 118 / 111 |
| Battle, actions being played | 59 / 49 | 59 / 49 | 118 / 118 | 118 / 72 |
| POW move Low Blow | 52 / 51 | 59 / 59 | 119 / 119 | 119 / 116 |
| POW move Tantrum | 56 / 54 | 59 / 58 | 118 / 118 | - |
| Chase | 59 / 59 | 59 / 59 | 119 / 119 | - |
| Field near the camp (Amy) | - | - | 118 / 118 | - |
| Battle, still camera: enemy alone / Sonic alone | - / 26, 33 | - / 24, 34 | - / 109, 114 | - / 24, 34 |

(Sonic's box catches only a few of his polygons.) The display itself runs at 119.6 Hz, and the game misses about one frame a second.

Where it is not 120, and why:
- Tutorial videos: recorded at their own pace; the player does not need them at 120.
- Texture and colour animations, and skeletal animations played backwards: still whole frames, 30 a second.
- Parts that jump more than 32 units or turn more than 90 degrees in one frame: that frame is not interpolated, on
  purpose (below). Rare: about 0.1 % of the turns in the game's animations.
- Still screens (menus, dialogue at rest): nothing moves, so the pictures repeat although the game makes its steps.

| Event | Original | x2 | Patch |
|---|---|---|---|
| Battle 1: Sonic's three hits | 11.149, 14.542, 16.047 | 11.132, 14.525, 16.030 | 11.116, 14.484, 15.980 |
| Battle 1: enemy's hit | 13.071 | 13.055 | 13.021 |
| Chase without input: first and last crate hit | 3.744, 24.471 | 3.761, 24.504 | 3.819, 24.872 |
| Low Blow: "follow" prompt shown until done | 0.669-2.892 | 0.585-2.858 | 0.527-2.791 |
| Low Blow: hit when the prompt succeeds / fails | 3.159 / 2.808 | 3.209 / 2.842 | 3.193 / 2.825 |
| Low Blow: damage when it succeeds / fails | 20 / 8 | 20 / 8 | 20 / 8 |
| "Follow" prompt: longest hand delay that passes | 0.15 | 0.15 | 0.18 |
| Axe Kick, "tap" prompt: first good tap | 0.888 | 0.888 | 0.880 |
| Axe Kick, "tap" prompt: closes between | 1.15-1.20 | 1.15-1.20 | 1.15-1.20 |

Tantrum was compared by eye every 0.15 s: same animation length. The third kind of prompt was not seen.

### Characters at 120
The animation update (Thumb, 0x0205A21C) adds the ms of each step, moves the animation by whole frames of 33 ms and
keeps the rest. So poses change 30 times a second at any refresh. The NitroSystem library can interpolate between
frames when the animation's frame has a fraction and its resource has flag 1; all the game's resources have flags 0.
- `caves/anim.s`: writes the ms left over as the fraction, sets flags 1 (interpolate) and 2 (last frame to first).
  The game's own code reads the frame without the fraction, so nothing that depends on it changes.
- `caves/anim_move.s`: the game hides model parts by moving them 366-503 units away in one frame (Sonic's body when
  he becomes a ball). Interpolated, the hidden body flashed for one picture; the library's product also overflows
  from 128 units. Moves of more than 32 units a frame stay as in the original.
- `caves/anim_turn.s`: the same for turns of more than 90 degrees in a frame, which would squash the model.

Checked with these codes: hits of battle 1, the first crate of the chase, the "follow" tolerance (0.18) and the
"tap" opening (0.880) do not change; every picture of a battle, two POW moves and 4 s of chase compared with its two
neighbours, no flash left in the battle or the POW moves. The limits were chosen from the 1026 skeletal animations
in the ROM; only the ones in the scenes above were seen moving.

### Speed of the clock
`0x02003EFC` turns timer ticks into whole ms and drops the rest at every step, so short steps lose more.
Game time against real time (`0x02109B94`):

| Scene | Original | x2 | Patch |
|---|---|---|---|
| Walking, route 1 / route 2 | 98.6 % / 98.2 % | 96.0 % / 96.0 % | 94.6 % / 95.1 % |
| Battle | 96.2 % | 96.0 % | 95.8 % |

So at 120 the player walks 3-4 % slower than on a DS and 1-1.5 % slower than at 60; battles are equal.
Possible fix, not done: carry the remainder to the next step. It would make every scene run at 100 %, which is
right for walking but makes battles about 4 % faster than the original, so it only moves the difference.

### The POW tutorial hang
The first battle after buying a POW move shows videos of the prompts. The game stops there **without any
code**: in WideMelon's core at x1 in the second video ("Follow"), at x2 and with the patch in the first; also
in DeSmuME, some seconds later in the second video. It also happens from a clean boot with an in-game save.
In WideMelon's core the video decoder (ITCM, 0x01FF97B4) reads stale sectors in its buffer and jumps outside its
table. Cause unknown (the ROM copy is not ruled out; the save had its XP raised by hand). To check on the Retroid.

## Engine
- No frame limiter: the main loop waits one VBlank per step (`OS_WaitVBlankIntr`, Thumb, 0x020D96FC).
- Variable step: movement, animations and timers use the real time between steps in ms (0x02109B90).
  Forcing that time changes Sonic's displacement per step in proportion (checked in an earlier session).
- So it already runs at whatever the console reaches: 60 on the Retroid in plain melonDS, ~24-30 in DeSmuME
  on the Mac (CPU bound: a field step costs ~360 scanlines of ARM9 time at x1, ~1.4 frames).
- At 120 Hz WideMelon 120 runs the ARM9 at x4, which makes the field step fit in one 120 Hz frame.

## Memory map
| Address | What it is | How it was found |
|---|---|---|
| 0x020D96FC | `OS_WaitVBlankIntr` (Thumb): push; wait; movs r0,#1; adds r1,r0,#0; blx OS_WaitIrq | earlier session, RAM disassembly |
| 0x02109B90 | ms elapsed since the previous step | earlier session |
| 0x02109B60 | clock object: +04 step count, +20 / +28 ticks now / before, +30 ms of this step, +34 total ms | disassembly of 0x02003EFC |
| 0x0223AD00, 0x0223A860 | HP of the enemy and of Sonic in the first battle (objects move between battles) | RAM diff |
| 0x0223CC40 | HP of the armadillo in the battle beside the camp | RAM diff |
| 0x021D10F8 | party XP | RAM diff |
| 0x02260600 / 0x02232E20 | Sonic / Amy in the camp battle: max HP; +70 level, +74... POW move levels | RAM diff |
| 0x0205A21C | animation update (Thumb): this+8 ms left over, +0x0C speed, +0x10 loops, +0x2C NNSG3dAnmObj | disassembly |
| 0x020CE444 | joint animation (NitroSystem); interpolated translation 0x020CE9E4, scale 0x020CEC44, rotation 0x020CF024 | disassembly |
| 0x023FFDA0 | NitroSDK arena table: MAIN lo = hi = 0x023D6000 (the heap takes all of it) | RAM dump |

## Code caves (free memory in use)
| Address | Purpose | Patched site |
|---|---|---|
| 0x023DB000-0x023DB00F | ask for 120 Hz, then the replaced instructions | 0x020D9704 |
| 0x023DB010-0x023DB05B | fraction of a frame and interpolation flags | 0x0205A2C4 |
| 0x023DB060-0x023DB08B | no interpolation of turns over 90 degrees | 0x020CF16C |
| (in place) | no interpolation of moves over 32 units | 0x020CEA40-4B, 0x020CEADC-EF |

The cave sits above the MAIN arena. 0x023D6000-0x023D6843 is used; nothing above it changed in 819 s of play
compared frame by frame (`0x023D6000`-`0x023E0000`): boot, title, prologue, field, dialogue, battles, chase,
POW moves, level up, saving; with and without the codes. A write of the value already there would not show.
Check it again in later zones.

## To do
- [x] Measure battles and POW moves at 120 Hz.
- [x] 120 different pictures a second in moving scenes, characters included.
- [x] Cave area free in the first zone, battles, chase and level up.
- [ ] Retroid (player): general feel, and whether the POW tutorial hangs, with and without the codes.
- [ ] Later zones, bosses and other characters' POW moves.

## Lessons for this game
1. A single AR write to 0x04FFFA80 does nothing: melonDS's AR engine writes through the ARM7 bus
   (`AREngine.cpp`, `ARM7Write32`), and the 120 Hz register only exists on the ARM9 side. The write has
   to come from the game's own code: hence the cave.
2. Measuring the intro says nothing: it plays at 30 by itself. Measure in the field.
3. When scripting taps from boot, the first tutorial in Green Hill ("Icons will appear...") waits for a tap
   on the action icon; taps at the wrong moment leave the picture frozen with the title logo on the top
   screen. Save a field state at x1 first, then measure every mode from that state.
4. A tap during a black transition can stop the game for good: leave 2 s after each page.
5. To reach POW moves past the hanging tutorial: in a battle that started without them, write 1 to the POW move
   levels in RAM; they appear on the next character's action wheel. For test states only.
6. A "follow" prompt cannot be tested with fixed touches: the test host has to touch the circle where it was
   drawn, with a chosen delay, and compare the longest delay that passes.
7. 120 steps a second do not mean 120 pictures: count the different geometry, and also each character alone with a
   still camera. The moving camera hid that the characters ran at 30.
8. After turning on an interpolation, compare each picture with both neighbours (far from both while they are alike
   = a flash). It found the hidden body in seconds; looking at a few screenshots would have missed it.
