# Spider-Man 2 at 120 fps (WideMelon 120)

Internal ROM name `SPIDER-MAN 2`, game ID `AS2E C15D283F` (USA). The codes are **generated**:
`.venv/bin/python games/sm2120/notes/build_codes.py` writes `codes.txt` from `caves/*.s`. Never edit it by hand.
Same engine as Ultimate Spider-Man (Vicarious Visions "Alchemy"): read `games/usm/GAME.md` too.

## Current status
**In play the game takes 120 steps a second (way A); menus, dialogue, pause, story and touch minigames keep 60 steps and get a real
picture halfway (way B).** Codes: 1643 lines, one cheat, caves 023EC000-023ED784. Not tried on the Retroid. The version with B everywhere is
commit `29dd803`. "How it works" and "Measured" below were written for that version: they still hold for mode 2, and this section wins for play.

### Way A in play (caves/steps.s, frame.s, data.s)
- MODE (023E4004): 3 = play at 120, 2 = way B, 1 = original. Mode 3 needs two level steps in a row, game mode [0215B438] = 14 and REST = 0.
- PHASE (023E4078): 0 first half, 1 second half, 2 whole step (then everything does what the original does).
- Both halves: half move, half animation, the hero's buttons and decisions, camera, scenery, drawing. Once a pair: clocks, counters,
  acceleration, contacts between objects, what everybody but the hero decides, sprite films.
- 64 late halves send play back to mode 2 for 600 steps, doubling up to 9600 (LATE, REST).
- ITCM sites are written by `patch_itcm` in every step, because the codes cannot reach ITCM.

### Measured in play (x4 against the original at x2; scripts in notes/steps/)
| Check | Result |
|---|---|
| Different pictures a second, 15 places | 117-120 at ARM9 x4 and x2. At x1: 113-119, but thugs and ch11 60, ch13 69 |
| Button delay (right, B) | 50 ms original, 25 ms codes |
| Fixed scenes (run, jump, swing, fight) | same states within 1 step, clocks equal |
| Hands off, 900 steps, 9 places | same hits, damage and final health; hits within 0-2 steps (one 21) |
| Random, 600 steps, 45 runs | clocks equal but one (street seed 5: 1368 / 1477, paths had parted before), health equal in 39, travel +2.9 % |
| Slow motion (`slow.py`) | jump height and length as the original after the fix (before: 4344 units off) |
| Sounds, pushes, alarms (`events.py`), 12 places | 470 original, 464 codes |
| Random, 40 s, 22 runs | no hang, longest still picture as the original |
| 28 touch minigames, `logic` | same 484 steps, one word differs (02161808, not looked into). 3 of them compared by pictures: equal |

These random and hands-off rows, and the picture and delay rows, were run BEFORE the last fixes (slow-motion jump, alarms, frame sounds).

### Fixed last
- The title's waving background on the lower screen stood still: DISPSTAT was written whole and lost the HBlank interrupt.
- Jumps in slow motion were too high (01FFC2A8 counted whole steps in each half).
- An object's alarm (01FFB534) rings when the level tick EQUALS its hour, and the tick is the same in both halves: it rang twice.
- Sounds tied to an animation frame (0204CE64, track 3) were heard twice: each frame lasts two halves.

### To do, in this order
1. **Deaths.** In the 40 s random runs the codes reach game mode 12 (then title) where the original goes on playing: ch04 seed 1 at 34 s,
   ch11 seed 2 at 31 s, ch13 seed 1 at 25 s (there the original dies too, at 32 s). Three of three on the side of the codes: chance, or
   difficulty. Follow health and hits with `rnd.py`, many more seeds, and count deaths on both sides. Those runs had the alarm bug fixed.
2. Repeat traj, hands off, random, rate and shake with the final codes.
3. Dialogue reached from the title in random play (title seed 2, 26-28 s): 60 pictures a second in mode 2, not explained.
4. Flashes in random play: ch13 30 against 5 and title 15 against 3 (pictures not looked at). ch07p 55 against 20 is the blink after a hit,
   same rhythm as the original, but it lost one blink at a change of state.
5. Saving, a chapter from start to end, death and level end, game mode 25 (02013394), turning the codes on in mid-play, 60 Hz equal to the
   original with these codes, 10 minutes of random play, `gl`, the crate case at x1, wall crawling.

### Game facts
Chapter number 0215B3D4 (0-13, bosses in 5, 7, 9, 11, 13). Game mode 0215B438: 14 play, 8 pause, 20 dialogue, 17 title, 18 story,
24 touch minigame, 12 seen just before going back to the title. Stats 0215B3EC (health, 700 full). Level tick 021581B0, chapter clock 0215B440,
countdown 0215B444. Hero vt 02115998, update 0202A424, x/y +298/+29C, state +388, alarm hour +35C, hidden (blink) +361.
`notes/steps/chapters.py` opens any chapter, `minigames.py` any touch minigame.

## How it works
- `0x04FFFA80` gets 2 in every step if it reads 2 (120 Hz available). Without it the game runs as the original, at 60.
- A step has two refreshes: in the first the lists go out halfway (`blend.s`), every word is then restored; in the second
  they go out whole. The original sends a step's 3D at the start of the next one, so buttons are seen sooner here.
- The engine keeps two buffers of every matrix, pose and camera. Halfway = the mean of both. What jumps is not mixed: a turn
  of about 50 degrees, a move of 0x1800 in one step (0x4000 for bones, because cars move about 0x19C0 a step that way).
- Not enough time (ARM9 at x1): only the whole picture. The step rate is kept.
- Late buttons: they are read when the emulator renews them, if the step leaves enough time. As in Ultimate Spider-Man.
- While a video plays the code goes back to 60 Hz.
- Sprites and text are followed by the object that draws them (`sprites.s`).

Different from Ultimate Spider-Man: 4 draw lists instead of 7, poses double-buffered inside the instance (no notes needed),
no cartridge streamer seen, no wireless, no title films.

## Measured
**Pictures** (`notes/host_scenes.py`): original at ARM9 x2, this at x4. "Whole": pictures that must be the original's: equal
ones, then median and worst number of different pixels (of 49,152). "Halfway": distance to the neighbours over the distance
between them, and pictures further from one neighbour than these are from each other.

| Scene | Steps/s, original / 120 | Different images/s | At 120 Hz | Whole | Halfway |
|---|---|---|---|---|---|
| walk: run left | 59.8 / 59.5 | 60.0 / 119.0 | 100 % | 0 of 56, 2217, 2637 | 0.79, 0 of 59 |
| jump: run and jump | 59.8 / 59.5 | 60.0 / 119.0 | 100 % | 1 of 68, 1108, 2056 | 0.77, 0 of 71 |
| swing: web swing | 59.8 / 59.6 | 60.0 / 119.4 | 100 % | 1 of 68, 218, 1037 | 0.62, 0 of 71 |
| crate: break a crate | 59.8 / 59.5 | 60.0 / 118.8 | 100 % | 2 of 86, 247, 538 | 0.64, 0 of 89 |
| fight: blows | 59.4 / 59.2 | 59.6 / 118.4 | 100 % | 18 of 134, 337, 12763 | 0.58, 2 of 137 |
| web: webs and other buttons | 59.8 / 59.6 | 60.0 / 119.4 | 100 % | 7 of 158, 392, 3890 | 0.60, 1 of 161 |

- The step rate reads 0.3 lower at 120 because the count starts one step in. The level's clock shows the same time.
- The whole pictures looked at differ in lamp glow, flashes and animated textures, one step apart. Hero and scenery are the same.

**Where it does not reach 120, and why**

| What | Different images/s | Why |
|---|---|---|
| videos | about 15 | their recorded rate; the original shows the same |
| dialogue and story screens, pause menu | 4-13 | still pictures; the original shows the same |
| fades between pages | about 98 in that second | the fade has one level a step, and pages load |
| random play at x4 / x2 | 117-119 | deaths and loads |
| random play in a fight at x1 | 67 and 96 (two runs) | no time for the halfway picture |

**Logic** (`notes/same_state.py`): the heap (624,640 words) at the same instant between two steps, same buttons, against the
original at x2.
- jump 2 words, fight 938-972, web 580-734: all but 2-3 are bones the game computes while sending, ahead by exactly one step.
  At x1, where the order of sending is the original's, only 2-4 words differ.
- crate 15-16, walk 13-14: the VBlank counter and other counters, and the matrices of one object that is no longer drawn, left at
  step 200 instead of 199 (walk; they do not grow from step 200 to 300).
- crate at x1: 733 words, 95-104 of them one step ahead. A step undrawn swaps the buffers; not traced to the end.

**Button delay** (`notes/latency.py`, ms from the press to the first picture that changes, mean of 8 phases):

| Button | Original x2 | Now x4 |
|---|---|---|
| jump, swing, turn, start running | 42.3 | 17.3 |
| attack | 42.3 | 17.3 |
| web shot (Y) | 42.3 | 25.6 |

At x2 (ARM9), jump and attack: 17.3 too.

**Others**
- Cold boot, 72 s with the same buttons: logos, video, title, story, first level. Videos and logos at the original's pace;
  the level's opening comes less than a second sooner.
- Sound over those 72 s: same length, same number of silences, loudness close second by second (what moves is the shift above).
- Pause, move, resume: same as the original, the clock stops and goes on.
- Without 120 Hz: 158 of 176 pictures are the original's pixel by pixel, at most 117 pixels differ in the others.
- Random keys (`--soak`): 4 runs of 30 s and 4 of 45 s, x4, x2 and x1, without a freeze, through a death, "mission failed"
  and the level loading again.

## Not checked
- The Retroid: real speed, how it feels, battery.
- Every level after the first, bosses, the other two videos (`Level4Intro`, `Level14end`), the ending. The chapter menu only
  opens the first one without a save.
- Saving with the codes on. Sessions longer than about a minute.
- Scenes with more models or characters than the tables of `data.s` hold: the rest would move at 60.
- The touch screen.

## Tools
`HOST` = `widemelon-120/tools/host` built with `games/usm120/notes/host_steps.diff` applied to a copy of its `host.cpp`
(that diff has a few of Ultimate Spider-Man's addresses, in lines these scripts do not use). The states are made from power-on
by script, with the original game, in `out/sm2120/`: nothing to keep.

## Memory map
| Address | What it is |
|---|---|
| 0200094C | main loop: `bl STEP` at 0200095C, buttons at 02000964 (`bl 02017590`) |
| 01FFC43C | STEP |
| 0215D6F4 | steps done |
| 0215D704 | VBlank counter; +4 target, +0xC limiter on, +0x10 callbacks, +0x30 how many |
| 0215D6F8 | sync flags (+4, +8) |
| 02038C24 | wait for the VBlank |
| 0215F078 | pointer to the renderer (023C39A4 once started: start condition of the codes) |
| 01FFD820 / 0204BD48 / 0204BCFC | send lists / start sending / wait for it |
| 02055D90, 0204AF90 | 3D reset (through 0204AFA4), buffer swap |
| 01FFD64C, 0204D0DC | copy a pose, evaluate a pose |
| 01FFD784 | draw a model (instance at node+4) |
| 01FFB95C, 0201BCE4, 0204C0A8 | draw a character (instance at node+0x2F4) |
| 02044E40 | camera: two blocks of 0xA0 at +4, index +0x144, view +0x30, projection +0x60 |
| 0204C390 | shadow, matrix at +8 |
| instance | two blocks of 0x40: +0 pose, +4 matrix 4x3; index +0x80, changed +0x84, model +0xAC, +0xBA pose copied by the logic |
| 0215B6E0, 0215BAEC | sprite tables of both screens in RAM |
| 020159D0, 0200CA98, 0200CB80, 0200CC64 | draw sprite, text, string, letter |
| 02160678 | non-zero while a video plays |
| 0200125C, 0200C4AC, 0204E7AC | VBlank callbacks: wave effect, a counter, video clock |
| 02067714 | module parameters of the SDK |

## Code caves (free memory in use)
All in the ARM7 heap, 023D6290-023FF000, where nothing was seen to be written.

| Address | Purpose |
|---|---|
| 023D9000, 023DD000 | sprite tables |
| 023E1000 | a place to send things nobody reads |
| 023E2000 | only `same_state.py`'s stop |
| 023E4000 | data (`data.s`) |
| 023EC000-023ED1F4 | code (limit 023F0000) |

Patched sites: 0200095C frame, 0204BD78 send_wait, 0204AFA4 start_reset, 0204BD48 start_send, 0204AF90 step_swap,
02038C24 sync, 02038DD0 vblank_calls, 020159D0 / 0200CA98 / 0200CB80 / 0200CC64 sprites and text, 02051628 div_ready.

## To do
- [ ] Try on the Retroid (ARM9 x2 recommended).
- [ ] Later levels and bosses, with a save further on.

## Lessons for this game
1. The game calls a list of functions at every VBlank, one of them the clock of the videos. At 120 Hz they ran twice as fast: they
   are now called one VBlank in two.
2. During videos the original makes only 30-37 steps a second. Forced to two refreshes a step, the logo after them came about
   2 s early. Going back to 60 Hz while a video plays fixed it.
3. Compare against the original at ARM9 x2: at x1 it is late in fights by itself, and that looks like a fault of the codes.
4. A car is one character whose bones move 0x19C0 a step. With the limit for models it was taken as a jump and moved at 60.
5. Look at the end of a random run that "stops": it was the level loading after a death.
