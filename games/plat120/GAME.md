# Pokemon Platinum (USA) at 120 fps in the overworld (WideMelon 120)

Game ID `CPUE D074D1B3`, same ROM as `games/plat/` (engine, memory map and the 60 fps history are there).
Target: WideMelon 120 (`docs/refresh-120hz.md` in its repo), whose display can refresh at 120 Hz while the game asks for it.
The codes are **generated**: `.venv/bin/python games/plat/notes/build_codes.py 4` writes `codes.txt` from
`games/plat/caves/*.s` with the step factor F = 4. Never edit `codes.txt` by hand. The same script with 2 gives
the 60 fps codes, byte for byte the ones from before it existed (`build_codes.py 2 --check`).

## Current status
- 2026-12-21: first version (572 codes, 21 guarded parts, plus the extra "Fast HP and EXP bars"). **Overworld only**.
  Measured on the Mac in WideMelon 120's core; **not tried on a device**.
- Battles, menus, dialogue, events, warps: original 30, at 60 Hz (measured 0 % of the time at 120 Hz there).
- Without the emulator's register, or with the emulator set to 60 Hz, the game stays exactly like the original
  (same positions and same pixels after booting and walking with the codes on).

## How it works
- **Gate** (`caves/gate120.s`): one step per VBlank at 120 Hz when the field map runs, there is no field task and
  register 0x04FFFA80 reads 2. It writes 2 there, 1 everywhere else. FLAG (0x023DF0F0) = 1 while at 120, STEP
  (0x023DF0F3) counts steps.
- **Motion** runs every step, cut in F: walks, uneven walks (bicycle), jumps, camera height, animation clocks.
- **Waits** (NPC pauses, movement delays) keep their original numbers and count only when STEP % F = 0.
- **Everything else** (other tasks, fades, sound fades, weather, map name banner, light changes, effects that
  only count) runs once every F steps with FLAG cleared (`caves/throttle120.s`), so it does what it did, random
  rolls included. Key presses of the steps in between are kept for it.
- **No rounding**: walk distances are multiples of 0x800 and the uneven tables divide exactly by 4; the camera's
  height gives out its remainder in the last of the 4 parts.
- **A walk that crosses a change of rate** (a dialogue starts while a character is half way through a step) is
  converted on the way, in both directions (`caves/field120.s`, walk). Before that, that step took 0.86 s
  instead of 0.27 and held the dialogue back.

## Measured (`notes/host_scenes.py`, same keys at the same times)
Original: 30, ARM9 x1. 60: the 60 fps codes, ARM9 x2. 120: these codes, ARM9 x4. Gap: worst distance to the
original at the same moment, in tiles (a walking step of the original is 0.12, a running one 0.25).

| Scene | Ends (original / 60 / 120) | Stops at, s | Worst gap 60 / 120 | Images a second |
|---|---|---|---|---|
| walk | same tile | 3.79 / 3.81 / 3.81 | 0.12 / 0.09 | 30 / 60 / 120 |
| run | same tile | 4.70 / 4.75 / 4.72 | 0.38 / 0.19 | 30 / 60 / 118 |
| turns (short taps) | same tile | 3.83 / 3.84 / 3.84 | 0.06 / 0.06 | 24 / 52 / 86 |
| ledge | same tile | 1.20 / 0.94 / 1.20 | 1.00 / 0.09 | 30 / 56 / 120 |
| lake (grass) | same tile | 3.98 / 3.98 / 3.99 | 0.12 / 0.12 | 30 / 60 / 120 |

Images a second are different images in the busiest half second. Events (`host_scenes.py moves`):

| What | Original | 60 | 120 |
|---|---|---|---|
| Step through a door, made by the game | 0.23 s | 0.51 s | 0.23 s |
| Step out of the house, made by the game | 0.23 s | 0.50 s | 0.24 s |
| Wandering character's step while a sign is read | 0.27 s | not comparable (it moved earlier) | 0.26 s |

Also checked, one-off:
- Random rolls: 18 in 4.7 s of walking, as in the original (37 at 60). Wild encounter: at the same roll number
  (the 28th) in the three versions. The moment can differ: a key change just before or after the end of a tile
  changes the route, and then everything after it.
- Counters in RAM that go up by one per tile: the same totals.
- Idle and moving screenshots: same pixels as the original at almost every sample (water, flowers, NPCs), the
  rest is where between two steps the character is.
- Route from Twinleaf to Route 201 with its banner, event and dialogue; menu; warps; a wild battle up to its
  command menu.
- Power-on boot with the delivered (guarded, packed) form. 50 s of random walking without problems.
- ARM9 speed: x4 full rate, x2 about 110 images a second and the same timing, **x1 is not enough** (30-60 when running).

## Not checked
Bicycle, surfing, slopes and stairs outdoors (camera height), weather, the Poketch, trainers who spot the player,
big towns, long sessions, the extra "Fast HP and EXP bars" with these codes, and the Retroid.
A jump that crosses a change of rate is not converted (none seen).

## Tests
No `tests/*.json`: the bench (DeSmuME) has no 0x04FFFA80, so there the codes leave the game at 30.
`notes/host_scenes.py` is the test: it needs the host build of WideMelon 120's core and two battery files.

## Code caves
| Address | Source | Patched site |
|---|---|---|
| 0x023DF060 / 0x023DF200 | `anim.s`, `anim3d.s` (shared) | as at 60 |
| 0x023DF100, 0x023DF340 | `overlay.s`, `mapprop.s` (shared) | as at 60 |
| 0x023DF260 | `gate120.s` | 0x02000DC4 |
| 0x023DF400 | `throttle120.s` | 0x0201CDFC, 0x0207154A, 0x02000D8C, 0x02000DFA, 0x02000DFE, 0x02000E0C |
| 0x023DF800 | `field120.s` | 0x020659D2, 0x020662D2, 0x02064704, 0x020645F2, 0x02064A42, 0x02065E1C, 0x02065E30, 0x02065F18, 0x02066534, 0x02066574, 0x02020250, ov5 0x021F51F0, 0x021F634A |
| 0x023DFB00-0x023DFB53 | variables of field120.s and throttle120.s (not written by the codes) | |
| 0x023DFC00 | `table120.s`: overlay 5 patches | |

The guard word is 0x02000DF4 (0x02000DF8, the one of the 60 fps codes, is patched here).

## To do
- [ ] The player tries it on the Retroid (ARM9 x2 or more)
- [ ] The "Not checked" list
- [ ] Battles at 120
