# Phoenix Wright: Ace Attorney - Dual Destinies (USA, 00040000000F1400): 120 fps

## Current status (2026-12-25)
- **Patch written** (`release/00040000000F1400/`: `exefs/code.ips` + `refresh` = 2, built by `notes/make_ips.py`).
  Two changes: `mMaxFps` 60 -> 120, and the investigation cursor truncates to half pixels instead of whole ones.
- **Bench coverage finished on the Mac** (stock core, software renderer, 60 VBlanks/s). No other per-update counter was found, so the
  patch did not change. **Nothing was tried on the Retroid** (not connected on 2026-12-24).
- **The 120 must be real** (player's requirement): the game updates and draws 120 different images a second at the
  original speed. Frame generation off while measuring (`frame_gen_screens = 0` in the per-game ini).
- Not published: only the README row was regenerated (`tools/codes.py export`).

### Done
- **A (the game itself takes ~120 updates a second)**: everything below that the game draws in real time, menus included. There is no part of kind B.
- Seconds are the original's: the game multiplies by its own variable step, the patch only makes the step smaller.
- Keys and touches show on the screen in half the time: see "Fluidity and delay".

### Coverage
How: same savestate, same keys and touches at the same VBlanks, original and patch (`notes/dual.py`, script commands and
pictures side by side). `n/n` = script commands in the same order out of the ones run; the number after it is the largest difference in VBlanks.

| Place | Updates/s original / patch | Commands equal | Other checks |
|---|---|---|---|
| Boot, title, New Game, first movie, episode card, first lines | 60.0 / 119.7-120.1 | - | movie at 24.0, whole movie in step |
| 3D dialogue scene (courthouse lobby) | 59.9 / 119.8 | 5/5 | text and gestures at the same pace |
| Testimony, statements | 60.2 / 120.3 | 40/40, 3 | next and previous statement, life bar blinks in phase |
| Press a statement | 60.2 / 120.3 | 17/17, 6 | |
| Present wrong evidence, penalty | 60.2 / 120.3 | 22/22, 8 | |
| Judge's question, answer with evidence | 60.1 / 120.1 | no command runs | list, held key, touch |
| Mood matrix, testimony | 60.1 / 120.1 | no command runs | 7 pictures equal letter by letter |
| Mood matrix, explanation part | 60.2 / 120.2 | 16/16, 5 | 10 pictures 6 VBlanks apart equal |
| Final evidence review, two scenes | 60.2 / 120.2 | 18/18, 2 | |
| Bracelet scene (command 175) | 60.2 / 120.2 | 27/27, 4 | |
| Investigation menu, Talk, topics | 60.2 / 120.2 | 4/4, 8 | |
| Examine in 3D: cursor, camera turn, point at a thing | 60.0 / 119.9 | 16/16, 8 | cursor 2.0, 1.5 and 0.5 px per VBlank in both, full and partial tilt |
| Evidence list opened from testimony | 59.8 / 118.2 | 5/5, 1 | |
| Backlog | 59.7 / 119.5 | - | held key 7.5 px per VBlank in both |
| Save, overwrite, return to title, Continue, load | 60.1 / 119.9 | 7/7, 1 | |
| Extras | 56.9 / 112.8 (loads included) | - | |
| Losing: life bar down to empty, verdict, Try again | 59.8 / 119.6 | 90/90, 11 | bar bursts and letters fall in phase |
| Chains and locks scene (commands 227-238) | 60.1 / 120.3 | 7/7, 3 | 6 pictures equal |
| Costume screen | 48.1 / 94.7 (loads included) | - | |

- **Script of every scene**: one scene in five being compared (`survey.py`), 60 of 497 scenes, first 7.5 s: the same commands in the same order in all 60. Stopped there (guide: one of each kind is enough). 9 flagged for timing: the investigation menu waiting for a key, and a load.
- **Counters** (`notes/rates.py`: whole heap, both rates, values that move steadily): lobby, mood matrix, testimony, investigation menu, final review.
  642-913 values follow time in the last three. The ones that count updates are the global frame number 0x57AEB0, its copies in drawing objects (+0x188, the
  frame a buffer was last used) and the game's own frames-per-second counter at 0x08B80ED4 (it reads 59 in the original, **119** with the patch).
- **Commands that wait** (0x23ABA8, a closed list): all read; their step number only goes up when a condition is met, never as a clock. The timer +0x2D4 adds the variable step.
- **Random play**: the same random keys and touches at both rates, 3 seeds in the investigation menu, 1 in testimony, 1 in the final review, ~15 s each: same commands, same screens.

### Fluidity and delay (`notes/smooth.py`)
19 places, both screens, picture by picture: 12 pictures of the original against 24 of the patch over the same stretch of game time.
- **Nothing visible is stuck at 60 (or 30)**: no 8x8 tile of the "stuck" ones changes one picture yes and one no. `smooth.py` marks some tiles in backlog,
  menu_open, objection, mood, review, locks and verdict; seen one by one they are (a) glows and fades so slow that they move one colour level (8 of 255, the
  step of the screen format) every few pictures, or (b) movement that started or ended inside the stretch. There is no picture in between to draw.
- What moves by more than a pixel changes in every picture: cursor 110, camera turn 102, "Hold it!" 103, menus 80-97 changes a second on average per tile
  (original 40-52). Text appears letter by letter at the original's pace.
- From the press to the first picture that changes, in ms, original / patch. Bench, without the display and the emulator's own delay:

| Place | Original | Patch |
|---|---|---|
| Move in a menu, next line (button), cursor, camera, backlog, save, testimony | 50 | 25 |
| Open a menu entry | 50 | 17 |
| Next line (touch), press a statement, title, final review | 67 | 33 |
| Extras, next page | 67 | 42 |
| Open the evidence list (touch) | 100 | 50 |

### What stays at the original rate, and why
- Slow glows and fades: fewer than 60 changes a second in the original and in the patch, because the screen format has no level in between.
- Movies: 24 pictures a second, set by the game (the player agreed they need no more).
- Loading and saving: the rate dips while the game loads, in the original too (56.9 of 60, 112.8 of 120 with loads included). "Saving data" ends sooner.
- Small constant lead: every wait ends at the first update after its time, so each one ends 0.5-1 VBlank (8-16 ms) sooner than in the
  original. Menu changes chain several waits: up to 11 VBlanks (0.18 s) sooner. It does not build up inside a text or an animation.

### Not checked
- **Anything on the Retroid**: different images a second, 4+ launches with New Game (black screen of the old cheat), 16:9, sound by ear, heat, frame time.
- Sound against picture: the bench has no reference for music; only the start of each script command was compared.
- The scenes of the survey were run for 7.5 s each from their start, with a key pressed every 10 VBlanks: not to their end.
- Movies after the first one, end credits (opening them cold hangs the original too), downloadable content, StreetPass/SpotPass.
- Answering the mood matrix (choosing an emotion) and pointing at a spot of a picture: their explanations and lists were opened, the choice itself was not.
- Curves of hair and clothes: compared only as pictures and in `rates.py`, not joint by joint.

### Checklist of `docs/METHOD-120.md`, section 5
- [x] List of places from the game's tables (scene table, screens, special commands), each with a state: the table above.
- [x] Rate and same speed in every kind of place; random with 3 seeds in one kind only (see Not checked for the rest).
- [x] Both screens, menus, title, texts, cursors, fades.
- [x] Changes between places: loads, losing, save, load, back to title.
- [x] Real-time speeds: text, blinking bar, timers, animations, waits. Music: not checked.
- [x] One press and one touch count once: lists, statements and menus advance the same number of places in both.
- [x] Delay of keys and touch: 17-50 ms, 50-100 ms in the original.
- [x] Difficulty: no reaction windows or random damage found in what was opened; penalties take the same amount.
- [ ] Device: different images a second, sound, heat, 16:9, New Game 4+ times. `gl`: no such bench for 3DS, only the software renderer was used.
- [x] Long run: 36,000 VBlanks (10 minutes) of random play with the patch, 119.3-120.2 updates a second all along, no stop. Memory use not measured.
- [x] Patch from power-on (New Game with the IPS) and put over running states.

## How the game keeps time (MT Framework, `sMain`)
`sMain` is at `*0x57AE38` (heap, 0x08B80DE0 in every boot seen). Field names come from the property table at 0x3BF1B0.

| Offset | Name | Value | Notes |
|---|---|---|---|
| +0x2C | mFps | 30.0 | unit of the delta time: delta 1.0 = 1/30 s. Many functions read it as "frames per second" |
| +0x30 | mMaxFps | 60.0 | limiter; 24.0 while a movie plays |
| +0x34 | mActualFps | measured | updates per second, averaged over 1 s or more (0x3BFB7C) |
| +0x56 | fixed-step flag | 0 | when set, delta is always 1 |
| +0x5C | mDeltaTime | 0.5 at 60 | objects get it scaled at +0x1C |
| +0x60 | mDeltaTimeBorder | 20 | above it the delta becomes 1 (hitch) |
| +0x64 | mDeltaTimeLimite | 3 | clamp |

- Set once in the constructor 0x26C718 (`vldr` at 0x26CD50/54, literals 0x26CFA0 = 30.0 and 0x26CFA4 = 60.0).
- Limiter and delta: 0x3BFF1C..0x3C00F4. It sleeps until `elapsed * mFps >= mFps / mMaxFps`, then
  `mDeltaTime = elapsed * mFps`, all from the system tick. So the game already runs at a variable rate, and raising
  mMaxFps keeps the speed wherever code uses the delta.
- 0x38E90C (60.0 or 30.0) is **not** the limiter: 0x39F750 divides that value (+0x10C of an object) by mFps to get a
  playback rate for it.

## Why the old cheat goes black after New Game
The cheat writes 60.0 to 0x08B80E10, which is `sMain.mMaxFps`, over and over. The movie player's state machine
(0x203800; states jump table at 0x203874) does this before every movie:
1. state 2 (0x203A7C): saves mMaxFps in +0x238 and sets it to **24.0**;
2. state 3 (0x203B70): **waits until |mActualFps - 24| <= 1**, and only then starts the movie;
3. at the end (0x2036D4) it puts the saved mMaxFps back.

With the cheat rewriting 60, the measured rate stays near 60 and step 2 never ends: black screen. It gets through only
if the rate happens to measure 23-25 at that moment, which fits it being intermittent (failed 4/4 in regular Azahar RF,
1/4 in RF 120). Seen on the bench (`bench.py --cheat`). The patch changes the initial value
only, so the movie still gets its 24 and 120 comes back afterwards.

## The patch
- 0x26CFA4: 60.0 -> 120.0.
- 0x2F47E0 (cursor move, called from the investigation code 0x29652C) -> cave at 0x26C734. The original does
  `pos += int(stick * delta)`: truncating at 120 loses up to a pixel twice as often. The cave does
  `int(2 * stick * delta) / 2`, the same speed at delta 0.25 as the original at 0.5.
- The cave sits in a run of 39 no-ops (`mov r0, r0`, 0x26C730..0x26C7C8) inside the constructor, now jumped over.
- Must be used with `refresh` = 2: without it the display has only 60 VBlanks a second.

## 16:9
The Azahar forks have a 16:9 top screen (`[Layout] wide_top_screen = true`, Vulkan only) that can be set for one game
in `config/custom/00040000000F1400.ini`. It finds the game's projection in the shader uniforms, squeezes the scene by
15/16 so that more of it shows at the sides, and keeps flat (w = 1) drawing in proportion.
- The game's cameras (uCamera: near +0x30, far +0x34, aspect +0x38, fov +0x3C) use aspect 5/3 by default (0x2809D8);
  every perspective matrix is made by 0x41E838(near, far, fov, aspect).
- The matrix reaches the GPU already multiplied by the camera, x y z w reversed, in float uniforms c0-c3. That is the
  form the fork recognises since its commit 45de9bb (made for Monster Hunter 3 Ultimate, the same engine).
  `notes/projscan.py` runs the fork's test on the command lists of a savestate: on the title, every top screen matrix
  is found with ratio 1.6667 and the bottom screen ones have 1.3333, which the fork leaves alone.
- In the 3D lobby scene the scene camera (another matrix than the title's) is also found with ratio 1.6667.
- To look at on the device: things that vanish at the new side strips (the game culls for 5:3), backgrounds and fades
  drawn as a flat 400x240 picture (bars or stretching), and that the installed build includes 45de9bb.

## Tools (notes/)
- `make_ips.py OUT.ips [--code code.bin]`: builds the patch, checks the original bytes. `--base 15 --max 60` gives the
  120 fps delta on a 60 VBlank emulator, everything at half speed.
- `bench.py TAG VBLANKS [--ips F] [--keys 700:A] [--cheat] ...`: runs it, logs sMain, screenshots. The page table search
  of `emu3ds` takes 15-35 s per boot or state load in this game.

- `aa5.py`: `AA5` (load a state at 60 or with the release IPS at 120, call a function of the game, jump to a scene, open a screen, log the script).
- `scenes.py`, `romfs.py`, `kinds.py`, `handlers.py N`: scene table (971 rows, 497 with a script file), files, commands of a script, code of a command.
- `survey.py` + `compare.py`: every scene from its start at several rates, then the differences. `60+3` = the original against itself.
- `dual.py NAME STATE "w60 A T160,120 s"`: the same actions at 60 and 120. `held.py`: what a held key or the circle pad moves.
  `smooth.py [PLACE]`: what still changes at 60, and the delay of a press (~2 minutes a place).
  `rates.py STATE`: values that count updates. `soak.py STATE`: long random play.
- `projscan.py STATE`: finds the projection matrices in a savestate's GPU command lists (16:9).
- The first movie made the core's software renderer write out of range and crash (all builds, original too);
  `games3ds/tools/swguard.c` now skips such stores as well as loads.

## Lessons
- A heap address in someone else's cheat can be an engine field: read the property registration table first. MT
  Framework registers its fields by name (`mFps`, `mMaxFps`, `mDeltaTime`), with inline strings.
- Do not force a limiter from a cheat when the game changes it itself; change the initial value in the code.
- Look for `vcvt.s32` right after a multiplication by the delta: truncating per update depends on the frame rate.
  Of ~90 candidates here nearly all were vertex packing; only the cursor was real.
- Compare the original with itself before blaming the patch: a wait after a load took 52 to 62 VBlanks in the original alone (jump 0, 3, 7 VBlanks later).
- A menu that waits for a key looks like a wait that runs fast if the test presses at fixed times. Look at what the wait waits for first.
- Travel by writing `mFps` = 180 (six times the speed) and with the software renderer's triangles off; go back to 30 before touching the screen.
- "Fewer changes than 120" is not "stuck at 60": check that a tile never changes twice in a row, and how big the change is.
- A test from a savestate runs the state's code, not the IPS: write the IPS bytes over it (`AA5.load` does).
