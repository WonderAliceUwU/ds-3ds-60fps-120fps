# Spider-Man 2 at 120 fps (WideMelon 120)

Internal ROM name `SPIDER-MAN 2`, game ID `AS2E C15D283F` (USA). The codes are **generated**:
`.venv/bin/python games/sm2120/notes/build_codes.py` writes `codes.txt` from `caves/*.s`. Never edit it by hand.
Same engine as Ultimate Spider-Man (Vicarious Visions "Alchemy"): read `games/usm/GAME.md` too.

## Current status
**In play the game takes 120 steps a second (way A); menus, dialogue, pause, story and touch minigames keep 60 steps and get a real
picture halfway (way B).** Codes: 1808 lines, one cheat, caves 023EC000-023ED9DC (1655 words). **Ready to be tried on the Retroid, not tried yet.** The version with B
everywhere is commit `29dd803`. "How it works" and "Measured" below were written for it: they still hold for mode 2; this section wins for play.

### Second pass, 2026-12-25
Fixed: **a change of shot in a dialogue showed one picture (8 ms) from a place halfway between the two cameras.** The camera of a scene is an
animation of two bones, each judged alone with the limit of the cars (0x4000 a step), and a cut may move them only 0x18F4. Now the bones of
that camera have their own limits (0x800 and 0x200; it moves up to 0x250 and turns up to 0x43) and a cut in any of them leaves the whole
picture as the new step (`scene_cut` in blend.s). Chapter 7: 2 of its 3 cuts had it, now none; `cuts.py`.

| Check (all: ARM9 automatic or x4, original at x2 or x4) | Result |
|---|---|
| OpenGL against the software renderer in the same picture, 21 places (`glsame.py`) | The 12-18 % is not a fault. The two renderers sample a texture at other points, and **the original has the same distance**: in play 8-37 % of the pixels in both, never more than 0.7 apart between original and codes. In squares of 8 x 8, worst picture 4-25 % in both. Lower screen 0.00. The rest of the old figure is that the two runs are not at the same half step |
| OpenGL, things shown or missing in one picture, 24 places (`glflash.py`) | no more than the original in 22 places; ch03 and ch11 have lights that blink in both. No GL error |
| Parts of the chapters (`parts.py`) | only the first chapter has more than one: 3. The two new ones: 117 and 119 new pictures a second (x1 115, 119), OpenGL as far from the software one as the original, 40 s of random buttons x 2 seeds without a stop. With them the 16 parts of the story have been opened |
| OpenGL at x4 size, looked at: street, ch03, ch05p, ch11, ch13 | nothing missing, doubled or out of order |
| 28 of 28 touch minigames, 9 s each, the switch dragged about (`minirun.py`) | no stop. RAM equal in every step while they last (72-516 steps), but the music queue (02163308...) in 1 or 2 steps of 516 in 11 of them. 18 were solved at the same step as the original, 2 more after the compared steps in both, 8 in neither. Word 02161808 of the first pass: state of the sound channels, written by the ARM7 |
| Switch dragged at 1.5 px a step, 3 boards (`minidrag.py`) | 104-112 new pictures of 152: a move of one pixel has nothing in between |
| Saving (`saving.py`) | 512 bytes, 3 slots, written when a part of a chapter ends. Five parts ended by request: 448 bytes written each time, identical after the first; after five, only the times and the checksum differ (5 bytes). Each opens the other's save: percentage, grade, chapter 4 in play. Erasing leaves the same bytes |
| Enemies, hands off, 900 steps, 12 places (`enemies.py`) | 7 bodies that move: path 446291 and 445916 units, same top speeds, 61 and 63 decisions, longest waits equal |
| Fights that do not end: health held at 700, 8 places x 8 seeds x 40 s (`brawl.py`) | hits taken 498 and 470, health 39805 and 37730, enemies gone 192 and 192 |
| 10 minutes of random buttons from ch01 | no stop, longest still picture 0.5 s, 106-113 new pictures a second |
| `final.sh` over the final codes | as the table below. The "seconds stuck at 60" of `random` are story pages with a still drawing |

### Not checked
- The device: real speed, how it feels, battery.
- Chapters played from start to end, the last parts of bosses, the end of the game.
- Damage the hero does, as a number: the enemies' health was not found in memory after three tries. The enemies gone in `brawl.py` are the only figure.
- Widescreen 3D with these codes, and emulator states saved with the codes on.
- Difficulty at ARM9 x1, where the busiest fights stay at about 60 pictures.

### Way A in play (caves/steps.s, frame.s, data.s)
- MODE (023E4004): 3 = play at 120, 2 = way B, 1 = original. Mode 3 needs two level steps in a row, game mode [0215B438] = 14 and REST = 0.
- PHASE (023E4078): 0 first half, 1 second half, 2 whole step (then everything does what the original does).
- Both halves: half move, half animation, the hero's buttons and decisions, camera, scenery, drawing. Once a pair: clocks, counters,
  acceleration, contacts between objects, what everybody but the hero decides, sprite films, volume fades.
- Each half's 3D goes out at its own end (`play_swap`) and the buttons are read after line 2 (`late_buttons`): 16.7 ms.
  Without time for it (SENT = 0) it waits 60 halves (SOON) before trying again.
- 64 late halves send play back to mode 2 for 600 steps, doubling up to 9600 (LATE, REST).
- ITCM sites are written by `patch_itcm` in every step, because the codes cannot reach ITCM.

### Done, with coverage (final codes, `notes/steps/final.sh`; ARM9 x4 against the original at x2)
| Check | Result |
|---|---|
| Different pictures a second, 15 places in play | x4 and x2: 117-120. x1: thugs 61, ch11 60, ch13 64, ch04 107, the rest 115-120 |
| Dialogue, intro, opening pan (ch05 ch07 ch10 ch12 intro opening) | 114-120 (original 59-60). x1: intro and ch10 60 |
| Title and its menus | 90 up, 95 down, fades included (original 44) |
| Lower screen in play | 60: only the clock of hundredths changes |
| Button delay (`delay.py`), street and ch09 | right, B, A 50 -> 16.7 ms; Y, X (measured in street) 50 -> 25 ms |
| Fixed scenes (`traj.py`: run, wall, jump, swing, fight) | same states within 1 step, clocks equal, jump 150 units higher of 6504 |
| Slow motion (`slow.py`), 4 scenes | same length within 2 steps, same health |
| Hands off, 900 steps, 9 places (`rnd.py`) | same hits, damage and health; hits within 2 steps, one 21 |
| Falls at edges (`edge.py`), 24 cases | same places, most within 0.1 s |
| Deaths in random play (`deaths.py`) | seeds 1-6, 40 s, 4 places: 17 original, 19 codes. Seeds 7-16, 25 s, 3 places: 12 and 13. Health lost a second 20.5 and 20.9. Chance |
| Shake, 15 places | 3D half under 0.06 px. Sprites: 0-6 odd groups a place, 28-54 in the three boss fights (particles) |
| Random, 40 s, 3 seeds in ch01, ch07p, mg02, title | no hang. Runs part after a pause menu, because buttons are seen at another moment |
| Random, 10 minutes from ch01 | no hang, longest still picture 0.5 s, 106-113 new pictures a second with pauses and loads |
| OpenGL | see the second pass |
| Power-on to the first level | same pace, the level 1 s sooner; the video at its 15 pictures a second |
| Codes turned on in mid-play | 120 of 120 in the second second |
| Pause opened and closed fast, street and ch11 | ends in play. Every press answers (24 of 24), the original misses some (16) |
| 60 Hz with the codes on | title 120 of 120 pictures equal, street 111, ch07p 77; at most 300 pixels differ. Not traced |

### What still changes at 60 or less while it moves, and why (`notes/steps/at60.py`)
| What | Rate | Why |
|---|---|---|
| Clock of hundredths, lower screen and countdown | 60 | a number a step, nothing in between |
| Fire, sparks, glows, explosions (sprite films, animated textures) | 60 or less | drawings one after another; their position does move at 120 |
| Hero's blink after a hit | 1 step in 4 hidden | on or off, same rhythm |
| Fades between pages | 60 levels a second | one brightness level a step |
| What enemies and objects decide, contacts | 60 | a step's decision; at 120 they would hit twice as often. Their movement and poses are at 120 |
| Turn of loose pieces (debris) | 60 | runs once a pair. It has something in between: not looked for yet, the first thing to do if this goes on |
| Menus, dialogue, touch minigames: the game's steps | 60 | way B: pictures at 120, decisions at 60 |
| Cursor of the dialogues | 5 | as the original |
| Videos | 15 | their recorded rate |

### Tools
`HOST` = `widemelon-120/tools/host` built with `games/usm120/notes/host_steps.diff` applied to a copy of its `host.cpp`
(that diff has a few of Ultimate Spider-Man's addresses, in lines these scripts do not use). The states are made from power-on
by `notes/steps/states.py`, with the original game, in `out/sm2120/st/` (a minute): nothing to keep.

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
| 021F1EDC | the object of the game modes: +0x2C request, +0x30 its argument, answered by 02013F24. 0x29 ends a part of a chapter and saves, 0x2B-0x46 touch minigames 1-28 |
| 0215B3D4, 0215B3D8 | chapter and part, from 0 |
| 020198BC | save |
| 02067714 | module parameters of the SDK |

## Code caves (free memory in use)
All in the ARM7 heap, 023D6290-023FF000, where nothing was seen to be written.

| Address | Purpose |
|---|---|
| 023D9000, 023DD000 | sprite tables |
| 023E1000 | a place to send things nobody reads |
| 023E2000 | only `same_state.py`'s stop |
| 023E4000 | data (`data.s`) |
| 023EC000-023ED9DC | code (limit 023F0000) |

Patched sites: 0200095C frame, 0204BD78 send_wait, 0204AFA4 start_reset, 0204BD48 start_send, 0204AF90 step_swap,
02038C24 sync, 02038DD0 vblank_calls, 020159D0 / 0200CA98 / 0200CB80 / 0200CC64 sprites and text, 02051628 div_ready.
The ones of way A and the counters: `SITES` in `notes/build_codes.py`, each with its reason. ITCM ones: `patch_itcm`.

## To do
- [ ] Try on the Retroid (ARM9 x2 recommended).

## Lessons for this game
1. The game calls a list of functions at every VBlank, one of them the clock of the videos. At 120 Hz they ran twice as fast: they
   are now called one VBlank in two.
2. During videos the original makes only 30-37 steps a second. Forced to two refreshes a step, the logo after them came about
   2 s early. Going back to 60 Hz while a video plays fixed it.
3. Compare against the original at ARM9 x2: at x1 it is late in fights by itself, and that looks like a fault of the codes.
4. A car is one character whose bones move 0x19C0 a step. With the limit for models it was taken as a jump and moved at 60.
5. Look at the end of a random run that "stops": it was the level loading after a death.
6. Page changes: for one step a dim piece of the new page can show before the fade starts. The original does it too (9 of 156 changes in random
   play, 17 of 164 with the codes, where it lasts half as long).
7. A script called `grp.py` hides Python's own module and stops every script of its folder: it is `groups.py` now.
