# Phoenix Wright: Ace Attorney - Spirit of Justice (USA, 000400000018F400): 120 fps

## Current status (2026-12-26)
- **Patch written** (`release/000400000018F400/`: `exefs/code.ips` + `refresh` = 2, built by `notes/make_ips.py`, which explains every change).
- **Bench coverage finished on the Mac** with the emulator of the Retroid (azahar-rf core at 81734a133, display at 120 Hz, software renderer).
- **Nothing was tried on the Retroid.** Its cheat file for this game has `[60 FPS]` enabled: it writes `mMaxFps` = 60 all the time
  and must be turned off before trying the mod.
- Next: install (ask the player first), 4+ launches with New Game, sound against picture in the first movie, heat, 16:9.

### Done
- **A (the game itself takes ~120 updates a second)**: everything below, menus and minigames included. The original takes **30**, so
  the patch is x4 (Dual Destinies was x2 from 60, the same engine): each thing that counts updates is 4 times too fast, and more of them showed.
- **Kept at their own rate**: full-screen movies and the credits over one (see "What stays").

### Coverage
How: same state, same keys and touches at the same moments, original and patch (`notes/dual.py`). VB = 1/60 s.

| Place | Updates/s original / patch | Script commands | Other checks |
|---|---|---|---|
| **All 818 scenes** that have a script, first 11.7 s each with a bot pressing A | 29.5 / 110.5 (loads included) | same order in 812 scenes; in the other 6 the bot, which presses at the same moment, picks another option of a menu | all with the final patch |
| Power on, title, New Game, first movie | 30 / 118-120 | same | movie at 24 pictures/s in both; 5 cold starts |
| Dialogue, text | 30.0 / 120 | 8/8 | letter by letter at the same pace |
| Testimony, cross-examination, present evidence, penalty | 30.0 / 119.6-120 | same | pictures equal |
| Mood matrix (start, matrix, talk) | 30.0 / 120 | same | value speeds, median x1.000 |
| Visions: watching and pointing | 30.0 / 120 | 9/9 | the vision plays 6 pictures in 12 VB in both |
| Point at something in a movie | 30.0 / 120 | same | cursor 24 px in 6 VB in both; fast forward 1204 pictures in 90 VB in both |
| Revised insights list | 30 / 120 | - | rows 32 VB, marker 14 VB in both (8 and 3 without the fix) |
| Psychology scenes (commands of the kokoro family) | 30 / 120 | same | |
| Investigation menu, talk, move, court record, evidence and profile lists, page turn | 30 / 119.5 | same | slides last the same |
| Examine: cursor with full and partial tilt, camera | 30 / 120 | same | 24, 18 and 12 px in 6 VB in both |
| Examine and pointing at a picture: cursor dragged with the pen | 30 / 120 | same | drag of 80 px at 1, 2 and 4 px/VB: 106-118 px in the original, 117-118 with the patch (26-30 before point 11); the camera turns as far |
| Fingerprints: rotation, cursor, active area, dusting | 30 / 120 | same | same number of powder pixels at the end |
| Puzzle box, wall, top view | 30 / 120 | same | 15.75 degrees in 6 VB in both |
| Court opens, interval, guilty, not guilty, date card | 30 / 115-120 | 11/11, 8/8 | |
| **Watching a witness** (perceive): eye with stick, cross and touch, a miss | 30.1 / 120.1 | 7/7 | eye in the same place in every picture |
| **Examining a piece of evidence in 3D** in a real scene: zoom with X and with the bar, turning, cursor | 30.1 / 120.3 | same | zoom 3.0 every 6 VB in both |
| Pointing at a picture of the evidence ("where was...?"), both of the game | 30.1 / 120.1 | 25/25, 25/25 | |
| **Losing a case**: verdict to the end, "Try again", load and back in the trial | 29.7-30.0 / 114.5-119.0 (loads included) | 51/51, 18/18 | "Return to Title" not pressed |
| **Saving** in an empty slot and **over a slot**, and back to the game (emulated SD card) | 30.1 / 119.9 | - | the slot shows the new time in both |
| Locks (psyche-locks): the effect at the start and the texts | 30.1 / 120.1 | 12/12 | the chains themselves were not drawn, see "Not checked" |
| Extras (illustrations, movies, costumes, event pictures), add-ons, logo | 22-30 / 83-118 (loads included) | - | pictures equal |

- **Where the time goes**: 11,349 waits between commands compared; mean 0.7 VB sooner (2.8 before the two waits of 2026-12-26, patch points 9 and
  10). Longest chains now: guilty 9 VB sooner (was 23), "Take that!" with a penalty 15 (was 24; 7 of them come before its first command: the answer to the button), opening the
  investigation menu 16 of 210 (was 64), the first load of a scene up to 18. A text or an animation never gets shorter.
  The rest is left: a wait for all of it would also delay the answers to a button. The other suspect, "run in the next update" (82 classes have the same loop),
  was built for 80 of them and measured: no difference in the five chains nor in 106 scenes, for 160 more changes in the code. Taken out.
- **Counters**: `counters.py` made every "load, subtract 1, store" of the code report its value; a sweep of the engine's own
  "wait N updates" field (+0x3C of a unit): 339 places set it, always to 0 or 1.
- **Random play** with the patch: 45,000 VB (12.5 min) in the investigation menu and as many in a cross-examination, 6,000 in the point-out movie:
  119.3-120.3 updates/s all along, no stop. Again 45,000 VB in the first two with the final patch: 119.2-120.3, no stop; and 2 cold starts. Memory use not measured.

### Fluidity and delay (`notes/smooth.py`)
19 places. What moves changes in 60-110 pictures a second per 8x8 tile (25-31 in the original). The tiles it marks as stuck are slow fades,
the testimony caption that advances one pixel 40 times a second, and the credits. From the press to the first picture that changes, original / patch in ms:
cursor 17 / 8, next line 67 / 17, page of evidence 83 / 8, testimony 267 / 25, puzzle box 100 / 33, insight list 100 / 8, vision 167 / 8.
With the final patch again (each value depends on the moment of the press): next line 33 / 8, testimony 267 / 17, evidence 83 / 8, puzzle box 100 / 33,
witness 17 / 8, investigation menu 17-117 / 8-33 in six moments (the same with and without points 9 and 10).

### What stays at the original rate, and why
- **Movies**: 24 or 30 pictures a second, as filmed; while one fills the screen the game waits for it. Letting the game go on was tried: nothing new to
  draw, and the four times more updates took time from the decoder, which fell ~25 pictures behind in two heavy passages.
- **Credits** (text over a movie): 30, by the same wait. They use the class of the other movies; letting only them go needs room for code that is not there now.
- **Loads**: the rate dips, as in the original.
- **Film grain and screen shake** change 30 times a second on purpose: a new random value each time, 120 a second would look like another effect.

### Not checked
- **Anything on the Retroid**: speed there, sound by ear, heat, 16:9.
- Each scene after its first 11.7 seconds; nobody played a case through.
- The chains and locks of a psyche-lock on the screen: the script runs and its object goes through its states, but nothing is drawn and the command
  that breaks one never ends, in the original too (its character is not in the scene). Three ways in tried: from another episode, with the number of locks set
  (+0x1038 of `*0x65A1D4`), and through the place's own start.
- Finding the right spot when watching a witness (only a miss was tried).
- StreetPass/SpotPass, downloadable episodes.

## How the game keeps time (MT Framework, `sMain`)
`sMain` is at `*0x67A218` (0x08AF7580 on the heap). Constructor 0x2A181C.

| Offset | Name | Original | Notes |
|---|---|---|---|
| +0x2C | mFps | 30.0 | unit of the delta: 1.0 = 1/30 s |
| +0x30 | mMaxFps | 30.0 | limiter; what the old cheat writes (0x08AF75B0) |
| +0x34 | mActualFps | measured | |
| +0x5C | mDeltaTime | 1.0 | recalculated in the limiter's busy loop: reading it from outside gives halves. Units have theirs at +0x1C |

Other globals: sArea `*0x67A3E0`, app `*0x67A42C`, pads `*0x67A418` (held keys +0x155.., stick +0xAC/+0xB0).

## The patch
1. Limiter: constructor, `mMaxFps` = 120. 2. Investigation cursor truncation. 3. Screen shake. 4. Film grain. 5. Insight list.
6. Evidence zoom and active area. 7. Movies with a cursor: the wait for the next picture (`sMovie::move` 0x47BC3C) becomes a question.
8. Fast forward and rewind of those movies. The docstring of `make_ips.py` has the addresses. 
9. Script player: 2/30 s after each command that waits (0x24949C). 10. Bottom screen panel: the last 2/30 s of its opening and closing (0x2CA530).
11. Examination cursor dragged with the pen: literal 0x364050 1.5 -> 6.0 (found by reading, from the Dual Destinies session; measured here).
The waits of 9 and 10 are skipped while a button or the screen is held, so an answer is never later than before. All the no-op runs found are full; the zeros after the end
of the code (0x5DB0C4-0x5DC000, same page) are free from 0x5DB224 on, and the bench hooks use 0x5DB800 up.

## Tools (notes/)
Set up as in `docs/3DS.md`, "Shared bench". `out/aa6/code.bin` = decompressed code; `out/aa6/title.st` = a state on the title; then `classes.py`.
- `aa6.py`: the class all use (one step is always 1/60 s; loads a state and puts the IPS over it; script log; jump to a scene; open a screen). `AA6_IPS=file` tries another patch.
- `survey.py`, `compare.py`: every scene, then the differences. `cover.py`, `places.py`, `kinds.py`, `handlers.py`, `romfs.py`: which scenes have what.
- `enter.py`: **any script of the game at any label**, places no scene opens by itself. `waits.py`: what the script waits for, step by step.
- `mkat.py`: states inside scenes. `dual.py`: same actions, two rates, pictures. `boot.py`: from power on, in real time.
- `speeds.py`: speed of every moving value of the heap. `series.py`: one value over time. `rates.py`, `counters.py`: values that count updates.
  `held.py`: what a held key moves. `states.py`, `trace.py`, `steps.py`: states over time. `who.py`: who writes an address.
- `smooth.py`, `motion.py`, `soak.py`. `quake.py`, `insight_list.py`, `zoom.py`, `drag.py` (pen): one effect each.

## Lessons (also for the other games of this engine)
- Stick and keys are speeds (times the delta is right); the way of the pen is a distance (times the delta is wrong). Test drags, not only taps and the stick.
- **Look for the same places first**: screen shake (uQuakeEffect), film grain (uTVNoiseFilter), +-1 per update while a key is held (evidence zoom, active
  area, lists), fixed part of the way per update (`x += 1/16`), loops of two states (fast forward: a jump every 2 updates), `vcvt.s32` after the delta.
- **Rate per scene, not only on average**: 18 of 818 scenes ran at exactly 30 because of the movie wait. Sort the survey by updates a second.
- A scene number is not an index: 0x4B81A8 wants the place in the chapter's list, which 0x54D678 gives. Check that the scene that opens is the one asked
  for (compare its first commands with its script). A first survey opened the wrong one in some, in both rates alike, and looked perfect.
- **A place no scene opens**: do not play up to it. The script player loads any file at any label if one writes its fields (`enter.py`); enter at the
  start label of the place first, or its characters are missing and the game stops.
- **Chains that end early** come from few places, not from everywhere: measure which command loses the time (`waits.py`) before touching the general mechanism.
- Write the patch over a state before any frame runs: what the emulator already compiled does not change. A state saved inside a wait
  returns into the patched code: keep that `svc` at its address.
- Movies are read by the host: test them in real time (`boot.py`), or they seem slow in both.
- Two test processes with the same tag share the emulated SD card and break each other.
- `mMaxFps` high also in places the original held at 30 by waiting for something else: search what else the main thread waits for.
