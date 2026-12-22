# Pokemon Platinum (USA) at 120 fps in the overworld (WideMelon 120)

Game ID `CPUE D074D1B3`, same ROM as `games/plat/` (engine, memory map and the 60 fps history are there).
Target: WideMelon 120 (`docs/refresh-120hz.md` in its repo), whose display can refresh at 120 Hz while the game asks for it.
The codes are **generated**: `.venv/bin/python games/plat/notes/build_codes.py 4` writes `codes.txt` from
`games/plat/caves/*.s` with the step factor F = 4. Never edit `codes.txt` by hand. The same script with 2 gives
the 60 fps codes, byte for byte the ones from before it existed (`build_codes.py 2 --check`).

## Current status
- 2026-12-21: first version (572 codes, 21 guarded parts, plus the extra "Fast HP and EXP bars"). **Overworld only**.
  Measured on the Mac in WideMelon 120's core; **not tried on a device**.
- 2026-12-22, second round (728 codes, 26 parts): bicycle, surfing, slopes, weather, Poketch, trainers, large
  cities, fast bars and long sessions measured. Three things were wrong and are fixed:
  - Poketch: its sprites (digits, buttons, icons) were drawn one image in 4. They are drawn every step now, with
    their animation clock at the original rate (`caves/throttle120.s`, pktick).
  - A jump that crosses a change of rate went on 4 times too slowly (stepping ashore after surfing: 1 s instead
    of 0.25, and 3 tiles behind). Same for uneven walks and walks on the spot (`caves/cross120.s`).
  - Large cities ran at half speed with the ARM9 at x2. Now they fall back to the original 30 (`caves/load120.s`).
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
- **Jumps, uneven walks, walks on the spot** that cross a change of rate: F steps in one when it goes on at 30,
  one in F when it goes on at 120 (`caves/cross120.s`).
- **Load fallback** (`caves/load120.s`): if 6 of the last 16 steps at 120 overran, the game goes to its original 30
  (right speed) for 2 s and tries again, then 4 s, up to 34 s. Each try lasts about 0.1 s and costs less than that.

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
| stairs, walking | same tile | 3.44 / 3.44 / 3.44 | 0.06 / 0.09 | 32 / 60 / 120 |
| stairs, running | same tile | 2.57 / 2.57 / 2.57 | 0.12 / 0.19 | 32 / 60 / 120 |
| bicycle, slow gear | same tile | 3.11 / 3.11 / 3.11 | **7.00** / 0.41 | 32 / 60 / 120 |
| bicycle, fast gear | same tile at 120, not at 60 | 3.28 / 3.28 / 3.28 | **3.50** / 0.62 | 32 / 60 / 120 |
| bicycle down a long slope | same tile | 1.70 / 1.59 / 1.70 | **2.75** / 0.75 | 30 / 60 / 120 |
| mud slope, slow gear (slides back) | same tile | 1.79 / 2.11 / 1.77 | **2.00** / 0.45 | 60 / 60 / 120 |
| mud slope, fast gear | same tile at 120, not at 60 | 1.74 / 1.50 / 1.76 | **2.50** / 0.62 | 60 / 60 / 120 |
| surf | same tile | 1.52 / 1.52 / 1.53 | 0.25 / 0.25 | 42 / 60 / 120 |
| surf to the beach, step ashore | same tile | 2.77 / 2.74 / 2.77 | 0.25 / 0.25 | 32 / 60 / 120 |
| deep snow, blizzard | same tile | 4.76 / 4.76 / 4.76 | 0.06 / 0.06 | 60 / 60 / 120 |
| rain | same tile | 2.19 / 2.21 / 2.21 | 0.12 / 0.06 | 32 / 60 / 120 |
| sandstorm | same tile at 120, not at 60 | 2.44 / 2.17 / 2.44 | 2.00 / 0.19 | 60 / 60 / 120 |
| falling ash, stairs | same tile | 1.37 / 1.40 / 1.41 | 0.19 / 0.14 | 60 / 60 / 120 |
| fog | same tile | 2.02 / 2.04 / 2.04 | 0.12 / 0.06 | 42 / 60 / 120 |

The bicycle's steps in the original are up to half a tile long, hence its larger gaps at 120. (Weather
layers move in the middle of an image, which is probably why the original counts more than 30.)

Images a second are different images in the busiest half second. Events (`host_scenes.py moves`):

| What | Original | 60 | 120 |
|---|---|---|---|
| Step through a door, made by the game | 0.23 s | 0.51 s | 0.23 s |
| Step out of the house, made by the game | 0.23 s | 0.50 s | 0.24 s |
| Wandering character's step while a sign is read | 0.27 s | not comparable (it moved earlier) | 0.26 s |
| Trainer sees the player: starts to walk | 4.33 s | 4.56 s | 4.34 s |
| The trainer's 2 tiles | 0.50 s | 1.04 s | 0.50 s |

From the "!" to the battle the pictures at 120 are the original's, pixel by pixel, in all the samples from 2 to 13 s.

**Large cities** (7 s running around, overworld share at 120 Hz; positions follow the original unless a character
blocks the way at a different moment):

| City | ARM9 x4 | ARM9 x2 |
|---|---|---|
| Jubilife, Hearthome, Veilstone, Eterna | 120 | falls back to 30, original speed |
| Pastoria, Canalave | 120 | 112 (about 7 % slow, no fallback) |
| Oreburgh | 120 | 116 |

At x4 a city never fell back in these runs. The emulator's automatic speed is x4 at 120 Hz.
In Sunyshore an event starts on arrival with this save and the player cannot walk: not measured.
Characters who wander, 25 s in Oreburgh, Jubilife and Pastoria with the player still: 263 tiles walked in the
original, 389 at 60, 264 at 120. Which way each one goes changes, so they may block the way at other moments.

**Weather**, standing still, against the original: rain, ash and fog are the same pictures; snow and sand differ
in what the moving layers show within one image (the original has the same cut, for 1/60 s, here 1/120).

**Poketch**: the 25 apps in turn, same pictures as the original (one shows a sprite that wanders at random).
Calculator used while walking: same. Stopwatch: stops at the same time
within 1/100 s (while running, its display is up to 0.07 s ahead of the original's, as at 60).

**Fast HP and EXP bars** with these codes, same hit: the bar takes 0.27 s in the original and at 120 without the
extra, 0.13 s with it. EXP bar not measured.

**Long sessions**: three runs of 10 minutes with random keys (walking, running, A, B, menu) at ARM9 x4, from
Twinleaf, Jubilife (by bicycle, soon in a trainer battle and mostly there) and Veilstone: routes, a lake, buildings, menus and battles. No hang, the picture never stood
still for more than 2 s. Not compared with the original.

Also checked, one-off:
- Random rolls: 18 in 4.7 s of walking, as in the original (37 at 60). Wild encounter: at the same roll number
  (the 28th) in the three versions. The moment can differ: a key change just before or after the end of a tile
  changes the route, and then everything after it.
- Counters in RAM that go up by one per tile: the same totals.
- Idle and moving screenshots: same pixels as the original at almost every sample (water, flowers, NPCs), the
  rest is where between two steps the character is.
- Route from Twinleaf to Route 201 with its banner, event and dialogue; menu; warps; a wild battle up to its
  command menu.
- Power-on boot with the delivered (guarded, packed) form.
- ARM9 speed in small places: x4 full rate, x2 about 110 images a second and the same timing. x1 is not enough.

## Scenes reached without a save
The two battery files only reach the first routes. For the rest (`PLACES` in `notes/host_scenes.py`) the game enters a
house in Twinleaf and, while the screen is black, the door's destination is changed in RAM to any map and tile;
gear, bicycle or surfing and the Poketch with all its apps are set the same way. The game loads the map itself, but
the story flags, the party (one Pokemon) and the bag are those of the beginning. All scenes from "stairs" on, the
trainer, the cities, the Poketch and the weather were reached this way.

## Not checked
- On a device: everything (heat, 120 Hz screen, touch).
- Late-game places with their own movement rules or views, and events of the story: they need a real save.
- Sunyshore, and cities as they are later in the story: see above.
- Ice floors, waterfalls, climbing, fishing, bicycle jumps, honey trees, the Underground, link play.
- The EXP bar with the fast bars extra.

## Tests
No `tests/*.json`: the bench (DeSmuME) has no 0x04FFFA80, so there the codes leave the game at 30.
`notes/host_scenes.py` is the test: it needs the host build of WideMelon 120's core and two battery files.

## Code caves
| Address | Source | Patched site |
|---|---|---|
| 0x023DF060 / 0x023DF200 | `anim.s`, `anim3d.s` (shared) | as at 60 |
| 0x023DF100, 0x023DF340 | `overlay.s`, `mapprop.s` (shared) | as at 60 |
| 0x023DF260, 0x023DFC80 | `gate120.s`, `load120.s` | 0x02000DC4 |
| 0x023DF6A0 | `cross120.s` | 0x02065C76, 0x02065EA0, 0x02065C98, 0x02066560 |
| 0x023DF400 | `throttle120.s` | 0x0201CDFC, 0x0207154A, 0x02000D8C, 0x02000DFA, 0x02000DFE, 0x02000E0C |
| 0x023DF800 | `field120.s` | 0x020659D2, 0x020662D2, 0x02064704, 0x020645F2, 0x02064A42, 0x02065E1C, 0x02065E30, 0x02065F18, 0x02066534, 0x02066574, 0x02020250, ov5 0x021F51F0, 0x021F634A |
| 0x023DFB00-0x023DFB53 | variables of field120.s and throttle120.s (not written by the codes) | |
| 0x023DFC00 | `table120.s`: patches of overlays 5 and 25 (Poketch, 0x02255636) | |
| 0x023DF0F8-0x023DF0FD | load fallback's state (not written by the codes) | |

The guard word is 0x02000DF4 (0x02000DF8, the one of the 60 fps codes, is patched here).

## To do
- [ ] The player tries it on the Retroid (processor speed on automatic)
- [ ] The "Not checked" list
- [ ] Battles at 120
