# Apollo Justice: Ace Attorney (USA, 00040000001BD200): 120 fps

## Current status (2026-12-27)
- **Patch written** (`release/00040000001BD200/`: `exefs/code.ips` + `refresh` = 2, built by `notes/make_ips.py`, which explains every change).
- **Bench coverage finished on the Mac** (azahar-rf core of the Retroid, software renderer). **Nothing was tried on a console.**
- Next: install (ask the player first; look for an old 60 fps cheat), several launches with New Game, sound, heat, 16:9.

- **Two builds, what was checked with each** (md5 of `code.ips`):
  - `5ba849b14f135fd6a69af27e2bf09181`, **the one in `release/`**. New: pieces of a face that change size, and a solid drawing that goes from black to lit, are not
    mixed. Checked: power on with the mod installed, 3 of 3; scripts, 167 messages of scenarios 0-18 (16 of them of scenario 17, never opened before), 166 equal in
    every step; 22 lower screens and minigames, same speed and no picture missing. **Not repeated with it** (stopped for lack of time): scenario 19 and 14 messages
    of scenario 18, the other 17 places of the tour, the movies, the long random runs, `audit.py`, `grow.py` over the scripts, `look.py`.
  - `362a400e557bd09cb10f16ae4ea587f9` (commit 42f1244): everything in the table below.
- **Open: message 17_8e.** 67 of 1500 steps differ from the original (single ones at 99 and 281, then a stretch from 1107), the same with both builds; the original against itself, 0.
  The cause is not known. Next: `repeat.py`, and which words of memory differ.

### Done
- 120 different pictures a second; the game itself keeps its **60 steps a second, the same as the original in every step** (why not 120 steps: below).

### Coverage
How: same state, same keys at the same steps, original and patch, build 362a400e. "Equal" = the game's own memory in each step (pointers left out).

| Place | Result |
|---|---|
| **Scripts: 20 scenarios, 165 of 183 starting messages**, up to 25 s each with a bot pressing A | equal in every step in 165 of 165; steps/s 52.9-60.0 / 53.0-60.0 (loads included); pictures/s 120.0; the patch takes from 8.5 refreshes less to 1 more |
| Power on with the mod installed, title, New Game, random keys 90 s | 3 starts of 3 with the final build (5 of 5 with the one before), 59.5-60.0 steps/s, 118.6-119.9 pictures/s |
| Random keys: investigation menu and testimony 5 min each, x-ray, 3D evidence, a first scene 2.5 min each, episode selection 1.7 min | no stop; 118-120 pictures/s |
| Lower screens, opened one by one: point at a place, spray, powder, safe, compare fingerprints, perceive, recreate the scene, x-ray, film viewer, sound mixer, case file, episode selection, delete data, game over, examine, move, talk | equal except single steps at loads ("perceive", forced, loads all the time: 12 of 99); every picture of the original appears; what moves changes x1.7-2.0 as often (x3.8-4.0 in the two at 30) |
| Court record, 3D evidence, testimony, verdict, save, locks, present, perceive, credits, map of evidence | the same; x1.6-2.0 (locks: after a load the test's key falls one step sooner, 10 pictures differ by that) |
| Movies: every one in the script's table (46 names) | the first 15-64 pictures of each (1-2 s), never more than one picture apart from the original |
| Words of memory that grow at double rate, over 30 states, with earlier builds | only the display's own three |
| Display at 60 Hz (mod without `refresh`) | as the original, after 4 steps at half speed at power on |

The delay is not longer: the picture of a step comes in the same refresh as in the original.

### What is mixed and what is not (`audit.py`, `look.py`)
- `audit.py` read the copies of the patch in 148,500 steps (all 165 messages) and 36 menus and minigames. What moves in step after step and is not mixed: only
  screen shakes (a random place each step) and the noise of "Move". The rest are single events: things that appear, other drawings, jumps, cuts.
- `look.py` compared the pictures in between with their neighbours in three messages of every scenario. The odd ones were looked at: fast pans, panels that turn,
  cuts and flashes of one step, all right.
- The 2 messages of 165 that differed in an early build (00_80 and 02_80) were the patch's fault: movies played at double speed and the script waits for them.
  `repeat.py`: the original against itself, 4 runs, 0 steps of 1500 differ; the build before the movies' fix, 177 and 744; since that fix, 2 and 1 single steps, read
  in the middle of a long step and equal again in the next one.

### What stays at the original rate, and why
- **Logic, 60 steps a second**: see "Why pictures in between".
- **Movies**: as filmed, 15-30 pictures a second.
- **Drawings that change frame** (characters' animation, television noise in the preview of "Move"): each frame is another drawing.
- **Things that move less than a pixel per step** look the same at 400x240; with a higher internal resolution they gain.
- **Shakes**: a random place in each step; half way between two of them would be a weaker shake.
- **Jumps** (over 8 px in a step from standing still, so also the first step of a fast slide), big turns and cuts: shown without a picture in between.

### Not checked
- **Anything on a console**: speed there, sound, heat, 16:9, StreetPass, sleep and home menu.
- Of the 18 messages that did not open before: 19_80 opens but was not compared (scenario 19 has 4 messages, so there are 186 in all, not 183, and its other 3 were never seen); 17_8f hangs the original too when entered from nowhere; the other 16 are compared
  (one differs, see "Open").
- Minigames opened as screens, not inside their real scene: footprint, poison and dusting with their result were not reached (three ways in tried).
- Each movie after its first 1-2 s, the demonstration movie and 8 movies that no table names; each scene after its first 25 s; nobody played a case through.
- "Skip All Text" and fast forward: not measured apart (they are logic, and logic is equal).

## Engine and how it keeps time
- Not MT Framework (Dual Destinies, Spirit of Justice): an engine of its own over the logic of the DS game (codename GSB43DS; `.bch` pictures and
  models, `.moflex` movies). **One step per refresh of a 60 Hz display, 60 a second, and it counts steps everywhere** (whole numbers: texts, waits, fades,
  animations, cursors). With only the display at 120 Hz it goes at double speed: 60 -> 120 steps a second, measured.
- Two screens set the interval byte (0x360158) to 1 and take 30 steps a second: the case file of episode 4 and the episode selection.
- `0x1CD01C` (value x (interval + 1)) has ~150 callers, but only drawing helpers use it; the logic counts whole steps.

### Why pictures in between, and not 120 steps
There is no time to scale: some 30 main routines, 34 lower screens and 144 script commands count steps in bytes and halves, most by 1, which cannot be
halved. Running the logic every second refresh keeps it **bit for bit** the original, and everything on screen is a list of quads, models, cameras and
fades that can be averaged. So: 60 steps a second (as the original) and 120 different pictures. The real picture comes at the same moment as in
the original, the one in between 8 ms sooner: no delay added.

## The patch (`notes/make_ips.py`, everything explained there)
The main loop (0x103168) did input, tasks, animation (0x104590), build (0x104000), show (0x1CE0EC). The last three become FRAME (0x13AB00):
1. Quads, cameras, models and fades are copied each step. Each one is looked for in the copy of the last step (same serial, or, for the text window and other
   things made again in every step, the same texture and priority).
2. For each picture in between: mix, build, show. Then the real values go back, build, show. Clocks of animations (list 0x52B40C) get the time in between, and
   0x10881C / 0x1089FC run again: sliding textures and animated cameras.
3. Not mixed: what was born in this step, a jump (over 8 px and not going on from the last moves; a stop of one or two steps between them is allowed), a big
   turn, another drawing of the same texture, and what goes from clear to solid (or back) in one step: a cut. Things made again in every step are
   matched first with the same drawing of the sheet (the same letter), then with any.
4. Pictures per step = 2 x (interval + 1). A step that arrives late shows fewer, and up to two refreshes of delay are made up for.
5. A 60 Hz display is noticed (ticks per refresh, four measures in a row) and gets the original behaviour.
6. Movies go on when a picture is built (0x112E14): only in the real one, or they play at double speed.

## Memory map
| Address | What |
|---|---|
| 0x3DE8F4 | game work: +0 step counter, +8..+0xB main routine (table 0x25F9A0, 29), +0x17 episode, +0x19 script bank, +0x150 room, +0x151 scenario 0-19 |
| 0x3DEA08 | random seed |
| 0x3DF544 | script: +0xC pointer, +0x4A message; buffer 0x3EADD8 (first word = messages), system messages 0x3E85D8; commands 0x25FE38 (144) |
| 0x3E7704 | lower screens: entries of 188 bytes, first byte = which (table 0x28B788, 35), +0xB45 = index of the one in use |
| 0x360158 | drawing: +0 interval, +0xC refresh of the last picture. 0x52A0C8 +0x154/+0x158: refreshes |
| 0x4A9BE4 | scenes (8); +0x5684 quads. Quad: 0xF0 bytes, see `make_ips.py` |
| 0x4A4000 | 3D models; 0x450DC4 cameras; 0x452200 fades (2 of r g b a) |
| 0x4A4370 | movie player; 0x4A438C pictures, 0x4A44B0 its clock |
| 0x535F00 | variables of the patch (free end of .bss) |

Lower screens (`3E7704`, first byte): 1 title, 2 text, 5 investigation menu, 6 examine, 7 move, 8 talk, 11/12 court record, 13 evidence in 3D, 14 point at a place,
15 save, 16 spray, 17 powder, 18 safe, 19 compare fingerprints, 24 delete data, 26 perceive, 27 recreate the scene, 28/32 episode selection, 29 x-ray,
30 film viewer, 31 case file, 33 sound mixer, 34 game over.

## Tools (notes/)
Set up as in `docs/3DS.md`, "Shared bench". `out/aa4/code.bin` = decompressed code; `out/aa4/episel.st` = a state in the episode selection.
- `aa4.py`: the class all use. `jump(scenario, message)` starts any message of any scenario. `disa.py` disassembler; `romfs.py`, `deadcode.py`.
- `survey.py`: every message, original and patch, memory of the game compared step by step. `movies.py`: every movie.
- `repeat.py`: one message many times, original against itself, patch and older builds. `audit.py`: what is mixed, what not and why. `look.py`: the pictures in between. `grow.py`: quads whose piece of the drawing changes size.
- `dual.py` (same state and keys: logic, pictures), `tiles.py` (what stays at 60), `mids.py` (pictures in between that look wrong), `tour.py` (the three over many states).
- `counters.py`: words of memory that grow twice as fast with the patch. `movie.py`: pace of a movie by its pictures.
- `go.py`, `rout.py`, `ui.py`: do things, force a routine or open a lower screen, and look. `soak.py`: power on with the mod installed, long random runs, 60 Hz display. `moving.py`: what changes from step to step.

## Lessons (the Trilogy is next)
- **First question: does the speed double with the display at 120 Hz and no patch?** Yes = steps per refresh. Then look for the interval byte, and whether anything uses it.
- **Look for a list of quads** before thinking of changing the logic: with it, 120 pictures come without touching one line of the game, and "same speed" can be
  proved: the memory of the game has to be the same in every step.
- **To compare step by step**: see every step (one refresh at a time), set the step counter and the random seed to the same values when the scene starts, feed the keys by the
  step counter (one refresh later with the patch), leave out pointers to the heap, and run the original against itself first. Without that, everything looked different.
- **Anything that goes on when a picture is built goes at double speed** (movies here). `counters.py` finds it: memory words that grow twice as fast with the patch.
- **Colours are mixed by the weight of their opacity**: a transparent quad leaves black, and half of it is a grey veil in every flash.
- **Power on with the mod installed from the first day.** Writing the patch over a state hid that the code cave covered a function in use: the game hung at
  power on. The search for unused code followed ARM calls; **Thumb code calls with `blx`** (here the library's divide by 10, from printf) and must be scanned too.
- **Animations with a clock** (materials, cameras) are not in the lists of values: a picture in between needs the clock in between. Found because `tiles.py` said "stuck".
- **Read the patch's own copies instead of judging pictures**: a list of what was not mixed in every step of every scene, in 5 minutes, found four cases no picture
  test had shown. A thing that is unmixed two steps in a row is a fault or a shake.
- **The original against itself first**: if it never differs, any difference is the patch.
- **The time the patch itself takes shows as lost pictures**: a slow search with a lot of text cost one picture in four in the case file. Compare the gain of every
  place between builds, not only equal or not.
- **A message that "does not open" may be the bench's fault.** The room of scenario 17 asks for its first message a second time, from another place. `jump()` now
  changes the function that asks for messages (0x1AB9AC) until `started()`. (Not the Trilogy's fault: here the count of messages was read after the load.)
- **Do not copy a limit from one game to another: measure it** (`grow.py`). The Trilogy's 8 px for a corner whose drawing changes would have put the menus back to 60 here:
  their panels go 10-30 px a step. Faces (pieces of 10 px, jumps of 10, 20, 40) and blinds (7.5) are in the upper screen, scene 5, so the limit is only there.
  The hole of a face was tiny here: 49 cases compared in pictures, 10 pixels at most, in one picture.
- **From black to lit in one step is a cut** if both are solid (09_92, step 652: a grey picture in between). A flash that starts from clear is still mixed.
- One late refresh is not another display: decide the rate by several measures in a row, or at 60 Hz it loses steps.
- `stm` stores by register number, not in the order written.
- Things made again in every step have a new serial each time: match them by texture and priority.
- A jump goes to any scene by changing one word of the "start this episode" code; the lower screens open by writing one byte. Both took minutes; playing would have taken days.
- `Emu3DS.read_bytes` is quadratic: read big areas in pieces of 64 KB.
- States saved with a movie open or in the middle of a load are not good to measure: the load ends some steps sooner or later.
