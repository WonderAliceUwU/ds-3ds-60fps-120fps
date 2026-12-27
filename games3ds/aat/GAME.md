# Phoenix Wright: Ace Attorney Trilogy (USA, 0004000000138F00): 120 fps

## Current status (2026-12-27)
- **Patch written** (`release/0004000000138F00/`: `exefs/code.ips` + `refresh` = 2, built by `notes/make_ips.py`, which explains every change).
- **Bench coverage finished on the Mac** (azahar-rf core of the Retroid, software renderer). **Nothing was tried on a console.**
- Next: install (ask the player first; look for an old 60 fps cheat), several launches with New Game, sound, heat, 16:9.

### Done
- 120 different pictures a second in the three games and their selection menu; each game keeps its **60 steps a second, the same as the original in every step**.

### Coverage (all with the final build)
| Place | Result |
|---|---|
| **First message of the 80 scenarios** (35 + 22 + 23), 25 s each with a bot pressing A | game memory equal in every step in 80 of 80, 120,000 steps; steps/s 59.4-60.0 in the original, 59.6-60.0 with the patch |
| **Messages at 20, 40, 60 and 80 % of every scenario** (320 entries, 296 different messages), 8 s each | equal in every step in 320 of 320, 160,000 steps; steps/s 59.2-60.1 / 59.3-60.0 |
| Power on with the mod installed, New Game in each of the three games, 60 s | 59.4-60.0 steps/s, 118.6-120.0 pictures/s |
| Save in an investigation, power off, Continue, in each of the three games (bench SD card) | the same scene and message; the other two games' files do not change |
| Random keys and touches: 5 min each in an investigation of games 2 and 3, a trial and the fifth episode of game 1; 2.5 min in the menu; 3 power-ons of 90 s | no stop; 119.2-120.0 pictures/s in play, 117.2 in the first 30 s of a power on (the original also loses steps there: 58.8 of 60) |
| Screens opened one by one, pen dragged and keys: evidence in 3D, move, court record, point at a place, save, compare fingerprints, luminol, powder, blood traces, jar (2), keypad, video, screen 22, investigation menu, game selection (3), episode selection (3) | every picture of the original appears in all; memory equal (when a game starts from the selection menu its step counter restarts, and only up to there can be compared); what moves changes x1.2-2.0 as often, but x1.0 in the powder and the fifth episode's scene, where only the slow arrow moves |
| Erase all data | the same pictures in the same order, one step (1/60 s) later after the card has been written; the original against itself has no difference |
| What is mixed (`audit.py`, the patch's own copies): 200,000 steps of the 80 scenarios and the 320 messages | nothing that moves step after step stays unmixed, but the specks of old film in the opening of game 3's fourth episode: a random place each step. 81 quads at most, room for 512 |
| Pictures in between, looked at with the patch: 80 scenarios and 45 of the 320 messages, 60 steps each (7,500 steps drawn, 3,355 with movement) | no hole, double picture or dark flash left; the 104 marked as odd are fast pans, cuts and buttons that change colour (the biggest ones looked at by eye, not all) |
| Display at 60 Hz (mod without `refresh`) | as the original in 4,490 of 4,490 steps, after 3-4 steps lost at power on |
| Words of memory that grow at double rate | only the display's own three, in 9 states of the three games |

### What stays at the original rate, and why
- **Logic, 60 steps a second**: everything is counted in whole steps (same reason as Apollo Justice).
- **Drawings that change frame** (characters' animation, frames of the video): each frame is another drawing.
- **Things that move one pixel or less per step** (slow pans, the arrow): they are mixed, but half a pixel does not show at 400x240; with a higher internal resolution they gain.
- **Jumps, cuts and flashes of one step**, and random places: shown without a picture in between.
- **A flat grey picture of one step** that the original shows at some changes of character: it is there too, in the same step, for 1/120 s instead of 1/60.
- **The "Witness Testimony" sign**: its position is part of each drawing, and the drawings change every two steps.
- There are no movies in this title.

### Not checked
- **Anything on a console**: speed there, sound, heat, 16:9, sleep and home menu.
- Each scene after its first 25 s; nobody played a case through. Psyche-locks were not looked at apart. Lower screens 17, 18, 19, 3, 9, 12 and 20 opened by number stay still or crash the original too.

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
- **"Impossible" places may be the bench's fault.** 28 of 320 messages crashed the original too and 2 differed with the patch: the bench chose the number with
  the message count of the script loaded *before*, so it asked for messages that do not exist, and the game read its own list of quads as text (with heap
  addresses in it, which the patch moves). Now the game does the sum once the script is loaded (`aat.py`, `jump`): 320 of 320 start and are equal.
- **A piece of a character that changes size must not be mixed.** The rule for panels that open (same corner of the drawing, more of it each step) also took the
  pieces of a face that changes, and left a hole for one picture. A panel's corner moves 6-7 px a step and a piece's 12 or more: the limit is 8 (`grow.py`).
- **A colour that goes from black to lit in one step is a cut**, like the opacity: a background under a blind went dark for one picture when the blind left.
- Picture tests of whole scenes do not see these: look at the pictures in between that are out of the range of their neighbours (`look.py`, `mids.py`).
- Keys must be pressed by the game's own step counter (`AAT.bot`); from outside, a late step gets them in another step.
- Bench runs need the computer plugged in: on battery it sleeps and a run of one minute takes half an hour.
