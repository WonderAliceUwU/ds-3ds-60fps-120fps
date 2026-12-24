# Sonic Chronicles - The Dark Brotherhood at 120 fps

Internal ROM name `SONICCHRON`, game ID `YWSE ACB0DF12`. Codes in `codes.txt`, cave in `caves/refresh.s`.
Target: WideMelon 120 (`widemelon-120`, `docs/refresh-120hz.md`), not plain melonDS.

## Current status
- 120 fps code written and measured on a computer with WideMelon 120's core (`tools/host` of widemelon-120):
  first Green Hill fields, two battles, one chase, three POW moves. No code change was needed in battles.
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

| Different images a second | Original | x2 | Patch |
|---|---|---|---|
| Battle, actions being played (2 s averages) | 45-54 | 46-56 | 71-83 |
| Chase (4 s averages) | 58-60 | 59-60 | 104-119 |
| POW move Low Blow (1 s averages) | 31-60 | 58-60 | 107-120 |
| Walking (Green Hill, two routes) | 30-33 | 56 | 106-111 |

The game makes 118 steps a second in battles with the patch; fewer images differ because parts of the
picture stand still.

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
| 0x023FFDA0 | NitroSDK arena table: MAIN lo = hi = 0x023D6000 (the heap takes all of it) | RAM dump |

## Code caves (free memory in use)
| Address | Purpose | Patched site |
|---|---|---|
| 0x023DB000-0x023DB00F | ask for 120 Hz, then the replaced instructions | 0x020D9704 |

The cave sits above the MAIN arena. 0x023D6000-0x023D6843 is used; nothing above it changed in 819 s of play
compared frame by frame (`0x023D6000`-`0x023E0000`): boot, title, prologue, field, dialogue, battles, chase,
POW moves, level up, saving; with and without the codes. A write of the value already there would not show.
Check it again in later zones.

## To do
- [x] Measure battles and POW moves at 120 Hz.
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
