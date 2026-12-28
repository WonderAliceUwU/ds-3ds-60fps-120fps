# Pokemon Y (3DS, 0004000000055E00, v1.0): 60 fps

## Current status (2026-12-28, on the bench, against the player's dump)
**There is a test build to install: `release/`** (one folder to copy, no cheat). Not tried on the Retroid yet.
Built by `notes/build_mod.py` from `notes/p60.py`: `exefs/code.ips` plus BPS patches of DllField and DllBattle, which Azahar applies itself.

- **Cold boot with the folder installed** (`modboot.py`, `modbat.py`): title, Continue, field and a wild battle; every word is in memory, put there
  by Azahar (code 329, DllField 99, DllBattle 377), and the battle gives about 100 new pictures per 100 VBlanks.
- **Field: even with the original.** Town, route, street and a building's exit: same end spots, 30 -> 60 pictures a second; a text box
  takes 38 VBlanks to print in both; fades and the opening circle after a door last the same.
- **Wild battle: even with the original.** From the command menu: enemy move, own move, HP bars, texts, second turn, KO, EXP, two level ups with their
  panels, the question to learn a move, and running away to the field. The distance between both builds stays constant inside each phase
  (1 to 10 VBlanks). Loads are shorter in the patch (its loaders take a step per update): the opening arrives about 52 VBlanks early,
  all of it spent in black or waiting for files, and nothing drifts after the first text.

Coverage: 5 field places (2 directions or more), 1 dialogue, 1 door, 1 wild battle from start to end, 1 escape.
What stays at the original rate: the battle's logic (server and client run on even updates) and the letters of the texts, on purpose.

## Not checked
Trainer battles, captures, status moves and most move effects, evolutions, story scenes, shops, boxes, bicycle, skates, Lumiose taxis, Super Training,
Amie. The Retroid.

## How to get a bench state from nothing (about 5 minutes)
1. `drive.py boot n0 "NONE*300,MASH:A*2400"`, then `MASH:A/START`; the name keyboard needs touches: Q = `T40_110`, enter = `T258_110`.
2. In the first room X, SAVE (`T80_120`), A. Boot again, one A at the title: that state is `cont`.
3. `cont.py <out> <zone> <x,y,z>` opens any place. Characters are at tile * 18 + 9 (zone data, +0x28 of each 0x30 record).
4. Tall grass: `cont.py k0 263 477,36,1881 400`, then `enc.py k0 "NONE*10" "LEFT*60,RIGHT*60" ba` and `batstate.py ba_pre "RIGHT*60,LEFT*80" bs`.

The player's place is at 0x08C670AC (x) and 0x08C670B4 (z), floats.

## Lessons
- `ab.py` stops a VBlank that takes over 20 s: more than four benches at once make it fail with "child failed". Repeat it alone before blaming the patch.
- Battles stall when nothing is drawn: judge their timing only with every picture drawn (no `--draw`).
- On recent macOS run `games3ds/tools/prepare_core.py` on the core first.
- **Double a duration or skip its countdown, never both** (four times as long) and never neither (twice as fast). The HP bar had both: the
  doubled sequence command gave it 80 steps and a hook made it move on even updates only, so the game waited 80 VBlanks more after every hit.
- **Doubled timelines leak into sums.** Commands 12 and 13 start the attacker's motion at `frame of the hit - the motion's own hit frame`
  (0x12CC8, kept at +0x74C of the battle view). With only the first number doubled the Pokemon jumped 16 VBlanks after its blow landed.
- **Whatever runs on even updates must not read presses directly.** A press lasts one update when boosted, so the client missed half of them:
  messages looked right and just waited for their 80-count timeout. LCLI keeps the odd update's presses for the even one. A text that lasts
  longer than in the original only when a button is pressed is this.
- **Layout animations must not show frame 0.5.** Panes can be unplaced before frame 1: one full picture of the scene flashed before the
  opening circle of a door. Animations that do not loop take the first step whole (LYT).
- Two battles differ by luck (a critical hit adds a message of 53 VBlanks): read the texts before looking for a timer.
- The party in play is a list of pointers at 0x08CE1C5C, not the save image: `cont.py` writes both, or every battle ends with "no more Pokemon".
- `turn.py` + `phase.py` compare a long scene in parts of a minute and print the lag of each phase; `seqwatch.py` lists a battle's sequences and
  commands; `steady.py` finds running timers; `cut.py` saves states on the way. A state made with an older p60.py is cleaned by `apply`
  (it puts back hooks that no longer exist).
