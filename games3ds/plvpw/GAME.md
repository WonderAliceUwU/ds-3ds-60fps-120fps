# Professor Layton vs. Phoenix Wright: Ace Attorney (USA, 0004000000100700): 120 fps

## Current status (2026-12-27): WORK IN PROGRESS, not a release
- `release/0004000000100700/` has `exefs/code.ips` + `refresh` = 2, built by `notes/make_ips.py` (its header explains every change). It is the build measured below.
- **It was only run on the Mac by loading a state and writing the patch over the game. Power-on with the mod installed was never tried**, nor a console.
- 3D conversation scenes go from 30 to about 120 pictures a second at the original speed. What the player drags with the pen still moves at the game's own rate.
- No `game.json` nor install page yet, on purpose: the game must not appear as finished in the README table.

### Done
- Engine, main loop, timekeeping and random numbers found; patch written; places opened by number; bench for original against patch.

### Coverage (measured, original against patch, same keys at the same steps)
| Place | Result |
|---|---|
| 47 loop numbers (menus, title, name entry, book, bonus, download, gallery, puzzle and error loops), 60 steps after opening | 47 of 47: picture, order of places and time equal. Nobody looked at which of these show something real when opened this way; the screenshots of parallel runs shared one file then (fixed since), so repeat them |
| Puzzle 5 from the same state, 200 steps | memory equal but for the display's double buffers and clocks |
| Conversation 1200,10010, 20 steps | the same, with rounding in four words; later steps differ in work buffers of the 3D models, pictures equal within 0.3 % |
| Conversation 1200,10010, pictures | 30 steps in both; top screen 29 of 60 new pictures in the original, 117 of 120 with the patch |
| Chapter card 1200,20010 | top 16 of 90 against 69 of 180 |
| Pen dragged in puzzles 1, 10, 20 (100/60 s) | steps equal; top 99 -> 190 of 200 (1), 99 -> 199 (20), 0 in both (10); **bottom 29 -> 50 (1), 83 -> 83 (20): the dragged piece stays at 60** |
| Original without patch on a 120 Hz display | double speed (hence the patch) |

### What stays at the original rate, and why
- Logic and scripts: 60 or 30 steps a second. The scripts are data and count whole updates, and so does the native code of the places.
- For now, everything the logic places directly at each step: pieces dragged with the pen, probably the pointer of the places (30 a second).
- Movies: they count whole refreshes.

### Not checked
- Power-on with the mod, New Game, saving and loading, a display at 60 Hz, long random runs, console.
- Exploration (map, pointer, hint coins, talking): every place opened from a new game jumps to event 10010.
- 88 of the 91 puzzles, almost all of the 1180 events, all trials, movies in real time, memo, help, shakes, fades and cuts picture by picture.
- Processor time at 120 in heavy 3D scenes, held keys, delay, counters that grow at double rate, whether an old 60 fps cheat exists.

## What is left, in order
1. Power on with the mod installed (`PL(tag, ips=...)`), New Game. If this fails nothing else matters.
2. Story point: finish the search in "Opening exploration" below, so that places open as places.
3. Survey of puzzles, places, events and trials (`notes/survey.py`; lists come from the file names in `vs1.fa`).
4. Movement placed by the logic, at 120 (design below, not written).
5. Pictures in between, movies, delay, processor time, 60 Hz display, counters.
6. Saving and loading on the bench's card, three random runs and one of 10 minutes.
7. `game.json`, `release/README.md` (say that any old 60 fps cheat must be off), `tools/codes.py export`, copy for the player.

## Engine (Level-5, `lxp`/`lfw`/`vs1`)
- Main loop 0x2DABE4, per step: update 0x2DFF70, draw 0x2DC920 and 0x2DC7AC, flip 0x2DBD58, tick 0x2DC8EC.
- The update: input, scripts and place code (0x2E1D20), counting steps; then from 0x2E03D0 the managers, which move everything by a float time.
- The patch leaves the first half alone and runs the managers in pieces of half a 60 Hz refresh, with a picture after each: 2 per step at 60, 4 at 30. The last piece is the original's picture at the original's time, so there is no added delay.
- Scripts of objects (0x2EDFA8) and movies run in the first piece only. Later pieces see the first piece's random numbers.
- 0x180B6C: a sprite animation advanced at least 1 unit per call; it now takes the real remainder.
- Something pressed can light up one step earlier than in the original (manager order); game memory does not change. `survey.py` compares with the neighbouring steps for this.

## Memory map
| Address | What |
|---|---|
| 0x377028 | game object: +0x910/+0x914 refresh of this/last picture, +0x918 base, +0x919 interval (1 = 60, 2 = 30), +0x924 do not wait, +0x1514 time step |
| 0x3624EC | refresh counter (handler 0x2EDE6C); the patch hides every other refresh |
| 0x38CC00 | random numbers, 4 words; 0x2548AC draws one |
| 0x329A88-0x32A000 | free end of .text: patch (736 bytes), then the bench's hooks at 0x329E00 |
| 0x3C7D00-0x3C8000 | free end of .bss: patch variables (64 bytes), then the bench's from 0x3C7D40 |
| 0x3797F4 | manager of 2D objects (updated by 0x2E2AD8); lists at +0x84 + 12 i, count at +0x8C + 12 i, object = entry+0x14 |
| 2D object | +0x34C and +0x37C position (two interpolators added, result at +0x3AC), +0x1D0 scale, 0x2F20A0 builds the matrix |

## Opening places
`Bench.goto(number, ...)` calls 0x25E630: 1100 menu, 1200,event, 1300,place, 2000 logo, 2010 title, 2011 chapter card, 2100 name entry, 3000,puzzle. Puzzles can be played after about 700 steps pressing A every 20.
- 2020 (bag) and 2010 did not finish in the survey (2020 while opening, 2010 with the patch, cut when the run was stopped or by the 70 s guard): look at both.

### Opening exploration (unfinished)
- Place scripts (`res/plc/pNNNN.xq`, read them with `notes/xq.py`) compare native 0x2523 (current phase of the story) with 0x2260 (number of a phase by name). 0x23F0 reads a flag by name.
- 0x2523 is 0x164CE0 -> 0x26B42C: a variable by name in the manager at 0x37ED68, stored at manager + 0x434 + offset; descriptor: +4 offset, +7 size.
- For the current phase the probe gave descriptor 0x88F367C, offset 0, size 2: the halfword at **0x37F19C**, 10 in a new game. That probe ran on a hook hit many times and was not cross-checked. Next: write another phase there before `goto(1300, place)`.
- The jump to event 10010 comes from the native at 0x15BC38, called by a script.

## Design for what the logic moves (not written)
- After the logic and before the managers, note for each 2D object how far the logic moved it (D). In every piece but the last draw it at P - D x (time left / step). No delay, because these pictures come before the original's.
- Only if it was visible, moved in the previous step too, and D is small (about 40 px): jumps stay jumps. Hook where 0x2F20A0 reads the position (0x2F20B4). Room for a table is the end of .bss, once the bench's variables move.
- Puzzle 20's dragged piece is not a 2D object but one of its own kind (vtable 0x35535C, position at +0x28), so other kinds need the same.

## Lessons
- Compare from a state taken after the place has loaded: from `goto` even the original differs from itself by a step or two.
- Sound (0x3AD000-0x3B2000), freed file buffers and double buffers always differ.
- `os._exit` loses what was printed: flush first. The shared `rf` core has the watchpoints; `debug=True` cannot read its states.
- Invented loop numbers can hang the emulator: `survey.py` has a 70 s guard and leaves NAME.bad.
- Stop processes by id: `pkill -f survey.py` also matches the surveys of other games.

## Files
`notes/`: `base.py` (makes the first states), `pl.py` (library), `same.py` (memory), `survey.py` (many places), `rate.py` (pictures a second), `who.py` (who writes an address), `make_ips.py`, `disa.py`, `deadcode.py`, `fa.py` (archive), `romfs.py`, `xq.py` (scripts). They need the decompressed `out/pl/code.bin` and the player's own copy of the game in `roms/`; neither is in git.
