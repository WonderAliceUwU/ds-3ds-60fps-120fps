# Sonic Chronicles - The Dark Brotherhood at 120 fps

Internal ROM name `SONICCHRON`, game ID `YWSE ACB0DF12`. Codes in `codes.txt`, cave in `caves/refresh.s`.
Target: WideMelon 120 (`widemelon-120`, `docs/refresh-120hz.md`), not plain melonDS.

## Current status
- 120 fps code written and measured on a computer with WideMelon 120's core (`tools/host` of widemelon-120).
- Walking in the Green Hill field: 110-120 different images a second at 120 Hz (ARM9 x4, chosen by the
  emulator), against 30 on a DS. Same route and end position as at 30 and 60: game speed unchanged.
- Not checked: battles, POW moves, menus, later zones, long sessions, the Retroid's real performance.
- Not in git and not on the Retroid yet.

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
| 0x023FFDA0 | NitroSDK arena table: MAIN lo = hi = 0x023D6000 (the heap takes all of it) | RAM dump |

## Code caves (free memory in use)
| Address | Purpose | Patched site |
|---|---|---|
| 0x023DB000-0x023DB00F | ask for 120 Hz, then the replaced instructions | 0x020D9704 |

The cave sits in 0x023D6688-0x023E0000, above the MAIN arena: zero in melonDS's core in RAM dumps from
boot, title, intro and the Green Hill field. Check it again in battles and later zones.

## To do
- [ ] Measure battles and POW moves at 120 Hz.
- [ ] Confirm the cave area stays free later in the game (watchpoint over 0x023DB000-0x023DB010).
- [ ] Check on the Retroid with WideMelon 120 (player).

## Lessons for this game
1. A single AR write to 0x04FFFA80 does nothing: melonDS's AR engine writes through the ARM7 bus
   (`AREngine.cpp`, `ARM7Write32`), and the 120 Hz register only exists on the ARM9 side. The write has
   to come from the game's own code: hence the cave.
2. Measuring the intro says nothing: it plays at 30 by itself. Measure in the field.
3. When scripting taps from boot, the first tutorial in Green Hill ("Icons will appear...") waits for a tap
   on the action icon; taps at the wrong moment leave the picture frozen with the title logo on the top
   screen. Save a field state at x1 first, then measure every mode from that state.
