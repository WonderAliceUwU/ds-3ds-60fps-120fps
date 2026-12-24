# Spider-Man: Battle for New York at 120 fps (WideMelon 120)

Game ID `AC9P DE182785`, internal name `SMBFNY`, European ROM. The codes are **generated**:
`.venv/bin/python games/bfny120/notes/build_codes.py` writes `codes.txt` from `caves/*.s`. Never edit it by hand.

## Current status
- 2026-12-24, first version, complete: 1295 words of caves. **Measured on a computer only**, in WideMelon 120's core. Not tried on the Retroid.
- The original already runs at 60 steps and 60 different pictures a second. **The logic is not run at 120**: it keeps its own
  60 steps, untouched, and the game itself sends one more real 3D picture between two steps, with everything halfway
  (camera, models, poses, bones, shadows, sprites, menus). It is the approach of `games/usm120`, same engine.
- 118-120 different pictures a second in play at ARM9 x4, 116-120 at x2, 98-119 at x1. All 22 missions tried, a few seconds each.
- Without 120 Hz (register `0x04FFFA80` does not read 2) the game runs as the original, at 60.
- Next: try it on the Retroid. See "Not checked".

## How it works
- The engine is a later version of Ultimate Spider-Man's (Vicarious Visions "Alchemy"): same 7 draw lists, instances with two
  buffers, camera, sprites. No address is the same. Read `games/usm120/GAME.md`, "How it works", for the order of the two
  pictures, the late buttons and what happens when there is no time for the halfway one.
- Different here: no catch-up step and no delta time (the limiter block at 0x02178CE4 is off), no VBlank count in the game
  (`vblank` counts them in its interrupt), the sending has to be waited for (`start_send`), the cartridge streamer's
  reads left for the step have to be kept (`send_lists`).
- **Characters with +0xDE = 1** (Spider-Man, the bosses) get their bones written straight into the model, with no second buffer.
  `pose.s` keeps the last step's just before (site 0x02096D0C). Without it, a Spider-Man standing still showed the new
  pose in the halfway picture already: 85 different pictures a second instead of 120.

### Memory: the codes need 80 KB of the game's heap
- A code lowers the end of the main heap (literal 0x02028E44, 0x023E0000 -> 0x023CC000) before the game creates it, about 8
  frames after power-on. Every other code waits for that literal.
- The heap is **not** half empty, as it looks at the start of a level: the game keeps every animation it loads and fills the heap
  in 20-40 s of fighting. When it is full it throws the oldest out and goes on. With the end at 0x023CC000, at 0x023A0000 and at
  0x02390000 it goes on the same. The original with the smaller heap: 0 pixels of difference at steps 1500, 2600 and 3400 of a fight,
  the last two with the heap full.
- The code only does it while the game is starting (pointer 0x0216147C still 0). **With a save state made without the codes the
  game stays at its original 60**: checked with two. Its heap reaches the old end, and with the caves there it would fill them with
  animations and hang. Saves of the game itself (cartridge) have nothing to do with this.
- From power-on with the codes, 120 s with 75 of them of random fight in mission 2: the heap fills up to 0x023CBF24 and stops there.
- There is no other room: 0x023E0000 up belongs to the ARM7 (its code is there) and the ARM9 may not touch it.

## Measured
`notes/measure.py` (needs a computer build of the core, `notes/host_steps.diff`). Random buttons, one second in each mission.

**Different pictures a second** (steps a second between brackets; 59.1 instead of 59.8 is the sum starting one step in):

| Scene | Original x1 | 120 x4 | 120 x2 | 120 x1 |
|---|---|---|---|---|
| Goblin: running | 60 | 120 | 120 | 117 |
| Goblin: running and jumping | 60 | 120 | 119 | 118 |
| Goblin: street fight | 59 | 119 | 118 | 105 |
| Goblin: climbing walls | 60 | 120 | 119 | 117 |
| mission 0 | 59 (59.8) | 118 (59.1) | 118 (59.1) | 114 (59.6) |
| mission 1 | 59 (59.2) | 118 (59.6) | 118 (59.5) | 116 (59.2) |
| mission 2 | 60 (59.8) | 119 (59.6) | 118 (59.6) | 112 (59.6) |
| mission 3 | 60 (59.8) | 120 (59.1) | 117 (59.1) | 102 (59.6) |
| mission 4 | 59 (59.8) | 118 (59.1) | 117 (59.1) | 112 (59.6) |
| mission 5 | 60 (59.3) | 120 (59.1) | 120 (59.6) | 117 (59.1) |
| mission 6 | 60 (59.8) | 120 (59.1) | 120 (59.1) | 117 (59.6) |
| mission 7 | 60 (59.8) | 118 (59.6) | 116 (59.6) | 115 (59.6) |
| mission 8 | 60 (59.8) | 120 (59.1) | 119 (59.1) | 114 (59.6) |
| mission 9 | 60 (59.8) | 120 (59.1) | 118 (59.1) | 113 (59.6) |
| mission 10 | 60 (59.8) | 120 (59.1) | 120 (59.1) | 119 (59.6) |
| mission 11 | 60 (59.8) | 120 (59.1) | 117 (59.1) | 114 (59.6) |
| mission 12 | 58 (58.8) | 118 (59.6) | 116 (59.6) | 98 (58.5) |
| mission 13 | 60 (59.8) | 120 (59.1) | 120 (59.1) | 118 (59.6) |
| mission 14 | 60 (57.2) | 120 (58.0) | 118 (58.5) | 109 (57.5) |
| mission 15 | 60 (59.8) | 120 (59.1) | 119 (59.1) | 117 (59.6) |
| mission 16 | 60 (59.8) | 120 (59.1) | 120 (59.1) | 115 (59.6) |
| mission 17 | 60 (59.8) | 120 (59.6) | 120 (59.6) | 116 (59.6) |
| mission 18 | 60 (59.8) | 119 (59.1) | 118 (59.6) | 110 (59.6) |
| mission 19 | 60 (59.8) | 120 (59.1) | 119 (59.1) | 116 (59.6) |
| mission 20 | 59 (59.8) | 118 (59.1) | 118 (59.1) | 117 (59.6) |
| mission 21 | 60 (59.8) | 119 (59.1) | 119 (59.1) | 113 (59.6) |

**Where it does not reach 120, and why**
- Nothing moves (a mission's opening message, pause, a menu at rest): the picture is the same, in the original too.
- Steps too long for two pictures (many enemies, ARM9 at x1): the halfway picture of that step is left out.
- Menus, logos, intro and comic panels: what slides gets its halfway place (77-100 % of the changes in the seconds where things
  slide, 162 changes in 4 s against 87). Fades and drawings that change instead of moving keep their rate: nothing is in between.
- Effects that change their drawing (flashes, animated textures) change 60 times a second.

**Whole pictures against the original's**, pixel by pixel at x4: all equal in missions 0, 1, 6, 8, 9, 10, 17-20 and on running and climbing;
in the others a median of 0 to 2,700 of 49,152 pixels. Seen in the pictures: the characters whose bones are written straight, shadows
and flashes. The original sends its 3D while the logic already writes the next step, so it shows part of the next one, and how much
depends on the speed: the original at x4 differs from itself at x1 as much. Here each picture is of one step.

**Logic**: memory at the same step and buttons, original against codes, word by word:
- 22 missions, 200 steps: only the cartridge cache, the music and old stack contents differ, and the bones the game computes while
  sending, one step ahead.
- Mission 2, 3000 steps with the heap full, x4 and x2: **0 words of the heap differ**. Mission 7, 2400 steps: 1 word, not traced.
- So speed, jumps, blows, timers, enemies and camera are the original's.

**Nothing hangs**: 22 missions, 40 s each of random buttons with pauses, x2: with deaths, "retry" and quitting to the menu.
Every load is at the same step as in the original and takes the same or up to 0.2 s less.

**Buttons**: from the press to the first changed pixel, mission 0, A, B and right: 58 ms in the original, 16 at x4 and x2, 25 at x1.

**Sound**: 25 s of mission 2 without silences over 0.3 ms, same loudness second by second.
**Power-on**: works, same screens; every fade is at the same step as the original.
**Without 120 Hz, codes on**: 73 of 90 pictures equal to the original's, the others differ in up to 149 pixels (the same cause as above).

## Memory map
| Address | What |
|---|---|
| 0x02000DA8 | main loop: `bl STEP`, then 0x02000DB0 reads the buttons |
| 0x02028E68 | STEP: sends the last step's 3D, logic (0x02028EC8), clears and fills the draw lists, swap (0x02028F30), VBlank, sprites |
| 0x0209238C / 0x020923C8 | start sending the lists / wait for it |
| 0x020978C8 / 0x02097894 / 0x02097828 | cartridge streamer: stop / one read allowed / start the next |
| 0x0209F0B0 | wait for the VBlank, also used by fades and loads. 0x0209EFDC: the interrupt |
| 0x02161474 | parts of the game: +8 render manager, +0xC streamer |
| 0x021614F4 / 0x021614F8 | mission 0-21 / part of it. Table 0x020B1A8C, 0x1C each |
| 0x02172AF0 / 0x02172EFC | sprites of the step, main / sub screen |
| 0x01FFC05C | writes the bones of a model: (animation, model, time) |
| instance | +0x28 + 0x30 * i matrix (+0x8C = next i), +0x14 * i pose (+0x88 = next i), +0xD0 model, +0xDE = 1: bones written straight |
| camera | two blocks of 0xE0 at +4, +0x1C4 = next, in each +0x30 view, +0x60 and +0xA0 projections |
| senders | model 0x01FFCDEC, actor 0x01FFE510 and 0x020939B4, camera 0x020867F0, shadow 0x02094BC8 |
| sprites | 0x0208E024 object, 0x0208BB24 text, 0x0208BA5C string, 0x0208B9EC letter |
| 0x0217A700-0x023E0000 | main heap |

The first level (mission 0) is played as Green Goblin, Spider-Man comes from mission 1 on. To enter any mission: write its number at
0x021614F4 and start a new game.

## Caves
| Where | What |
|---|---|
| 0x023CC000-0x023D0000 | bones of the last step |
| 0x023D0000-0x023D8040 | things drawn with sprites, this step and the last |
| 0x023D9000-0x023DDFF0 | data, and what the halfway picture overwrites |
| 0x023DE000-0x023DF43C | code: `frame.s`, `blend.s`, `pose.s`, `sprites.s`. Sites and originals in `build_codes.py` |
| 0x023DFB00-0x023E0000 | tests (`measure.py`) |

## Not checked
- The Retroid: real speed, how it feels, battery.
- **The first level from start to end**, and the end of any level: buttons were scripted or random, no mission was finished. The missions were
  entered by writing their number, so the way from one to the next and the comics between them are not seen.
- Saving with the codes on, and sessions of more than two minutes.
- Goals, bosses and scripted scenes that random buttons do not reach. The stylus powers.
- Wireless: strings of a multiplayer mode are in the game, but nothing registers for the wireless messages of the ARM7 and no menu
  for it was seen. The codes do not check for it.
- Scenes with more than 192 models or 32 characters: what does not fit would move at 60.

## Lessons
1. "Free" memory at the start of a level proves nothing: look again after a minute of play. A cache fills what there is.
2. States for testing must be made with the same heap as the codes, or the test hangs where the real thing does not.
3. A halfway picture equal to the next whole one is something with a single buffer: compare the pose buffers of what is drawn (all
   equal while the picture moves), then look for who writes the model.
4. A whole picture far from the original's: compare the original with itself at another ARM9 speed first. After a halfway picture is left
   out the even and odd ones change places, too.
