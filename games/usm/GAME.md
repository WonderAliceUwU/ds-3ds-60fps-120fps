# Ultimate Spider-Man: engine notes (60 fps original, sources of the 120 fps code)

Internal ROM name `ULTSPIDERMAN`, game ID `AUSE 09CD33CA`. Not to be confused with Spider-Man 3 (`games/sm3/`), by the
same studio with a related engine that runs at 30.

## Current status
- **The original runs at 60 steps and 60 pictures a second**, 1 VBlank each. There is no 60 fps code: `codes.txt`
  is empty on purpose, and `tools/codes.py export` skips a game without codes.
- The sources here (`caves/*.s`, `notes/build_codes.py 4`) build the 120 fps code, `games/usm120/codes.txt`.
  Results, tables and what is not checked: `games/usm120/GAME.md`.

## States (clean savestates, saved with cheats OFF)
| State | What it is |
|---|---|
| 1 | suburb, "small-time crooks" |
| 2 | football field (first level) |
| 3 | park, playing as Venom |
| 4 | Chinatown, the level with Rhino |

`games/usm120/notes/host_scenes.py` makes its own states for WideMelon 120's core.

## Engine
- Main loop at 0x02000D24: `bl 0x01FFD748` (one step, in ITCM), then the buttons (0x02026DA8).
- A step: reset the 3D engine; hold the cartridge streamer; start sending the 3D lists **of the step before**; if the
  last two syncs came late, one more logic step without drawing (10 in a row at most); logic; wait for the sending; let
  the streamer go; build the lists of this step; swap; wait for the VBlank; copy the sprites. So the 3D shown is one step
  older than the logic and the sprites.
- Same limiter block as Spider-Man 3 (0x02145C24) but switched off, and nothing scales with an interval: at a forced
  120 Hz without codes the whole game runs twice as fast.
- Positions, camera and poses all change on each of the 60 steps. The poses are evaluated at any time (+4 a step), so
  at 60 there are no repeated poses to smooth.
- Culling and loading areas project points with the geometry engine and use the hardware divider (0x020667A8).

## Why the extra picture and not 120 steps
Every speed, timer, script and animation of the game counts steps of 1/60 s, with no common factor to change.
Halving the step means finding and dividing each of them. Keeping the 60 steps and drawing halfway between two gives
120 different pictures a second and leaves physics, timers and enemies untouched: the memory of the game stays the original's.
The price: the buttons are read 60 times a second. The picture is not later than in the original, it is sooner.

## Memory map
| Address | What it is |
|---|---|
| 0x02145C24 | VBlank counter. +4 target, +8 interval (0), +0xC limiter on (0) |
| 0x02145C1C, 0x02145C20 | the last sync was late, the one before too |
| 0x0213CF4C, 0x02145C04 | game steps |
| 0x02143928 | number of the level. Written in the level menu it opens any of them (3: office with one enemy near, 8: street with several) |
| 0x021475C8 | pointer to the render manager (0x023C2EEC, start condition of the codes): 7 lists, +4 array, +0xC count |
| 0x021475C0 | pointer to the cartridge streamer: +0x52 reading, +0x53 may read, +0x54 reads left in this step |
| 0x0213D4A0, 0x0213D8AC | sprites of the step, both screens. -8 entries used, -4 matrices used |
| 0x02024404 | draws a sprite object: position, x and y scale (inverse, plain), angle. +0x14 animation, +0x18 picture, +0x34, +0x35 mirrored |
| 0x0201366C, 0x02013754, 0x02013838 | draw text: range, string, letter |
| 0x02070248 | screen fades, one level a call. 0x020703D8 and 0x020313F0 wait for VBlanks in a loop |
| sprite file | 0 itself, +4 pictures (0x2C each: parts, tiles, box x y w h, count), +8 animations (0x18 each: +4 order of pictures, +0xC box, +21 how many) |
| 0x023D8B54-0x023FF000 | heap of the ARM7 in main memory, never used: 156 KB free |
| list nodes | send method at vtable +0x14: 0x01FFF144 model ([node+4]), 0x01FFC9F8 actor ([node+0xBC]), 0x0206F804 camera, 0x02083E48 shadow |
| instance | two buffers: +0x28 + 0x30 * i matrix (+0x8C = next i), +0x14 * i pose (+0x88 = next i), +0xCC model, +0xDA = 1: bones written into the model |
| camera | two blocks of 0xE0 at +4 (+0x1C4 = next): +0x30 view, +0x60 and +0xA0 projections |
| 0x0214814C | camera distance, angle... used for the loading area, 0x021475A8 points to the area |

## Code caves (free memory in use)
| Address | Purpose | Patched site |
|---|---|---|
| 0x023EB000-0x023EC590 | all the caves | see below |
| 0x023E9000-0x023EA4F0 | caves of 8c11599. Free, but save states made then return into them: write nothing here |
| 0x023E4000-0x023E87C0 | data: last step's nodes, shadows, bones, next sprites, what the extra picture overwrites | cleared by `init` |
| 0x023D9000-0x023E1040 | things drawn with sprites, this step and the last | |
| 0x020A1B00-0x020A77C0 | caves up to 0480dd7. Do not write here: save states made then still return into them | |
| `frame.s` `frame` | the step, then the extra picture, 60/120 Hz | 0x02000D24 |
| `frame.s` `start_reset`, `start_send` | STEP neither resets nor sends the 3D when it is on the screen | 0x0207D8A4, 0x020833E4 |
| `frame.s` `step_swap` | the halfway picture at the end of the step | 0x0207D890 |
| `frame.s` `send_wait` | at 120 Hz, wait until the lists are sent | 0x02083414 |
| `frame.s` `div_ready` | wait for the divider when a thread comes back | 0x0208DE30 |
| `pose.s` `pose_note` | keep the bones of the last step | 0x02085B34 |
| `frame.s` `sync` | the game's own waits for the VBlank: two at 120 Hz | 0x0205CA8C |
| `sprites.s` `note_*` | who draws each sprite | 0x02024404, 0x0201366C, 0x02013754, 0x02013838 |
| `blend.s`, `sprites.s` | everything halfway, and back | called by `frame` |

## Lessons for this game
1. **Hold the cartridge streamer around any extra 3D sending.** The SDK stops the machine if a DMA to the geometry
   engine starts while a cartridge DMA runs. It froze when something breakable loaded its pieces.
2. **Touch only models that are in the draw lists.** The logic may free a model in the step that posed it. Writing its
   bones back then breaks whatever took its memory.
3. **ARM9 at x3 or x4 breaks divisions, without codes too.** The music thread can come back between "ready" and
   reading the result, and the SDK's restore starts the division again without waiting. Original at x4: 7 wrong loading
   areas in 60 s in the park. With `div_ready`: 0. At x1 and x2: 0 without it.
4. Compare by game step, not by time: a key read one step later moves everything. With keys by step
   (`games/usm120/notes/host_steps.diff`) the heaps are equal word by word, and any other number is a clue.
5. **The loading area uses the matrices the last 3D sending left.** Resetting the 3D engine without sending again changed
   which things the game loads and, in a second, everything else. `start_reset` keeps them.
6. Compare memory only at an instant between two steps (`games/usm120/notes/same_state.py`). Copies at a fixed time
   gave hundreds of false differences, and hid the real ones. Reference: the original at ARM9 x2, at x1 it is late now and then.
7. The buttons change when the emulator starts a refresh (line 0), 71 lines after the VBlank. Reading them just after the VBlank
   wastes a refresh.
8. In `caves/*.s` a `;` inside a comment ends the line for `tools/asm.py`.
9. Test for minutes with random keys, not only short scenes: both crashes needed 20 to 50 s of play.
10. **Match sprites by the object that draws them, not by their place in OAM.** By place, a label sometimes went halfway to its
    neighbour, and nothing in the menus matched, as their number changes all the time.
11. Menu animations change every other step. Halfway between two steps is not enough there: spread each move over 4 refreshes.
12. Some movement is hidden in films (tiles that change under a sprite that stays). Look at the animations in the game's files
    (`main.gob`: blocks with zlib) before calling something still: six of the 899 slide as a whole, the rest are redrawn.
13. New codes over old ones break save states made with the old ones: the main thread waits inside a cave. Use new addresses.
14. A strange move is not always a bug: do it in the original first. The game's own hints (text in the ARM9) say what each button does.
15. When heaps differ, compare with the original one step later, and with the original at the same ARM9 speed, before looking further.
