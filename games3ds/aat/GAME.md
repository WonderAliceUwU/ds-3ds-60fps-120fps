# Phoenix Wright: Ace Attorney Trilogy (USA, 0004000000138F00): 120 fps

## Current status (2026-12-27)
- **Patch written** (`release/0004000000138F00/`: `exefs/code.ips` + `refresh` = 2, built by `notes/make_ips.py`). **Bench coverage is not finished. Nothing was tried on a console.**
- Next, in this order: `tour.py` over the minigames, `audit.py all first|deep`, `look.py all first`, random runs, New Game from power on in the three games,
  save and load, 60 Hz display, `game.json`, `release/README.md` (any old 60 fps cheat must be off), `codes.py export`.

### Measured
| What | Result |
|---|---|
| Display at 120 Hz, no patch | double speed (200 steps where the original takes 100) |
| First message of the 80 scenarios of the three games, 25 s each with a bot pressing A | game memory equal in every step in 80 of 80 (120,000 steps); steps/s 59.4-60.0 / 59.6-60.0. Build before the fix of the 3D models, which changes only drawing |
| Messages at 20, 40, 60 and 80 % of every scenario, 8 s each | equal in every step in the 292 of 320 that gave a result (146,000 steps); the build changed (3D models) while it ran |
| Power on with the mod installed, up to the title | 60 steps/s and 120 pictures/s in 4 stretches of 5 s (final build) |
| Evidence in 3D, turned with the pen | 0 of 73 steps differ, no picture of the original missing, what moves changes twice as often |
| Words of memory that grow at double rate (one trial state) | only the display's own three |

### Not checked yet
Pictures in the minigames (they open, nothing compared), what is mixed and what not in all scenes, random runs, New Game, saving and loading,
display at 60 Hz, sound, anything on a console.

## Engine
- Same engine as Apollo Justice (`games3ds/aa4/GAME.md`: read it first), an older build. One fixed step per refresh, whole-number counting. So the logic stays at
  60 steps and there is a picture between every two; the reasons are the same.
- The three games and the selection menu share the code (game number at 0x2B45C0). There are no movies.

## Memory map
| Address | What |
|---|---|
| 0x3B1A28 | game work: +0 step counter, +8..+0xB main routine (table 0x25B160, 16; 4 trial, 5 investigation, 7/8 court record, 11 save), +0x23 episode, +0x3C random seed, +0x89 scenario |
| 0x3B1F8C | script: +0xC pointer, +0x4A message; buffer 0x3F9250 (first u16 = messages); commands 0x25B2D4 (128) |
| 0x3F3C54 | lower screens: entries of 188 bytes, **first byte** = which (table 0x27333C, 30), +0xE41 = index of the one in use |
| 0x2DF1F0 | drawing: +0 interval, +0xC refresh of the last picture; refreshes 0x549C34/38 |
| 0x4CE360 | scenes; +0x5604 quads. Quad: see `make_ips.py` |
| 0x4C9004 | 3D models (linked list; own matrix +0x88, view +0xB8, bones +0x48/+0x4C); 0x475CA0 cameras; 0x4770D4 fades; 0x54AF54 clocks |
| 0x555FF4 | pointer to the variables of the patch (only 12 bytes of .bss are free) |

Lower screens: 5 investigation, 7 move, 8 talk, 11/12 court record, 13 evidence in 3D, 14 point at a place, 15 save, 16 compare fingerprints, 21 delete data,
23 luminol, 24 fingerprint powder, 25 blood traces, 26 and 27 jar, 28 keypad, 29 video. `ui.py STATE NUMBER save` opens each.

## Lessons
- **Offsets carried over from the sister game must be checked one by one**: the models' matrices are 8 bytes further here; the first build wrote on other fields.
- Some messages entered from nowhere hang the emulator inside one refresh: `pool.py` kills and goes on.
- Keys must be pressed by the game's own step counter (`AAT.bot`); from outside, a late step gets them in another step.
- Bench runs need the computer plugged in: on battery it sleeps and a run of one minute takes half an hour.
