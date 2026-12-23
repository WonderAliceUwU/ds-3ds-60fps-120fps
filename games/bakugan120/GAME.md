# Bakugan Battle Brawlers (USA) at 120 pictures a second (WideMelon 120)

Game ID `B6RE 189761DF`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-23, second version. Everything here was measured on the Mac in WideMelon 120's core. **Not tried on a device yet.**
- 120 different pictures a second on the upper screen in the throw, the ball's run, the arena, the turns of a battle, the
  fight of two Bakugan and the dialogues, with 60 steps a second as the original. Display and ARM9 on automatic.
- 3D on both screens: 60 pictures a second on each, 30 in the original. One 3D engine for two screens: there is no more.
- 2D layers that move (map of the city, a menu, the cards of a battle) go half way with their sprites.
- Still at 60: fades, new sprites, texts, loads. Wireless: the original (60), by the library's own mark.
- ARM9 on automatic (x4 at 120 Hz) is needed: at 120 with x2 the throw makes 53 steps a second and with x1 34, so the game slows down.
- Without the register, or with the emulator set to 60 Hz, the game is the original.

## Why this way
The game has a fixed step, one per VBlank: just uncapped at 120 Hz it plays at double speed. So the logic stays at 60 and
there is one more picture, half way between the last step and this one. A step has two VBlanks at 120 Hz:

| | VBlank S | S+1 | S+2 |
|---|---|---|---|
| work | logic (3D written down), send half-way 3D | send real 3D | next step |
| screen | | half way | the real state, when the original shows it |

The game's VBlank handler only gets to know of every second VBlank (`VB`), so its queue of VBlank work, fades, network frame and
wake-ups run 60 times a second everywhere, loads included.

## Memory for the caves
The game leaves no main RAM free: its heap takes everything up to 0x02396A60 and is made again in every scene. Two codes make it
end 0x18000 bytes sooner, and the caves live there (0x0237EA60). The other codes wait until 0x023FFDA0 (the arena's start) shows
that the heap was made that way. In the scenes played the game still had 242 KB free or more.

The memory may hold anything the first time (a saved state from before the codes). So `STEP` goes in first, clears the fields and
sets MAGIC, and the codes for all other sites are guarded by MAGIC. Without that the game crashed at the next scene.

## Main loop and hooks
| Address | What | Hook |
|---|---|---|
| 0x02020A48 | main loop; a turn starts at 0x02020A60 | |
| 0x02020AB4 | passes the number of VBlanks to wait | STEP: asks for 120 in every step (a saved state does not keep it), starts writing down |
| 0x020253A4 | VBlank handler | VB |
| 0x0202683C | SWAP_BUFFERS | SWAP: always later, from PRESENT |
| 0x02021350, 0x02021128 | waits for the VBlank | PRESENT: half-way picture, half VBlank, real picture |
| 0x020211B8, 0x02021224 | soft reset | RESET: back to 60 Hz |
| 0x02026C94 | changes the screen with the live 3D, in the VBlank work | FLIP: in every VBlank at 120 |
| 0x020290C0 | is this model on the screen? | BOX: always yes with 3D on both screens |
| 0x02029174 | draws a model (r0 = object) | MODEL: marks where each model starts |
| 0x01FF93D8, 0x01FF9328 | 3D library: commands, display lists | OPN, SENDDL |
| 0x01FFBC5C..., 0x01FFBEE0... | billboards | W_Rn, BLOCK |
| 0x01FFC7EC | mix of joints | SKIN |

The library runs from the ITCM, where codes cannot write: `ITCM` patches it from the table PATCHES in every step if needed.

- 0x020C1AFC + 0xC: 3D type. 0 none, 1 one screen, 2-4 both screens, one per VBlank with a capture. 2 with the same camera (+0x10 = +0x14) changes screen at every
  VBlank (`PROJECT`, `OTHER`: the commands are sent with the projection of the screen they are for). 3 and 4 were never seen:
  they stay as the original.
- 0x0220E580: queue of VBlank work, fn(object), a ring of 17 (+0x20 functions, +0x64 objects). `LAYERS` calls the known ones
  at the half VBlank with a copy of the object half way.
- 0x020C06E0: the wireless library is on (set by 0x0200F914).
- 0x020C26C4 / 0x020C2ACC: OAM copies, upper and lower. 0x022113C0: view matrix. 0x022F2238: the ball's place.

## The picture in between
- Models are matched by their object, in order; while the commands are the same, matrices and vertices are averaged.
- **The ball turns up to 70 degrees in a step.** The average of two turns is squashed (18% there), so the ball would have pulsed
  60 times a second. `HALFTURN` gives the exact half turn for 10 to 100 degrees.
- **A big turn goes half way only if the part was turning already** (`LASTTURN`: at most twice the last step's). Rays of light
  that go back 44 degrees once a second to start again were seen as a flash.
- View and object matrices are both averaged, so every point falls in the middle of its two places in the camera's space.
- Camera cuts (25 degrees or 32 units in a step), parts that appear, and moves over 64 units show the current place.
- Sprites: what is on the screen moves half of the way to the same drawing, mirrored the same way, in this step's list; moves
  over 24 pixels are jumps. New ones wait for the real picture: their colours and transparency only come then.
- Layers and sprites must round to the same side, else they shake against each other by a pixel (it did, in the city).
- A step of more than two VBlanks has no picture in between, and its real one waits for its place (`SHOWN`, HALFWAIT):
  otherwise sprites went back for one picture, and a scene was seen before the game made the screen black.
- With 3D on both screens the swap must wait for the right VBlank. Done at once, both screens showed the same picture.

## Checks (Mac)
| Check | Result |
|---|---|
| Memory step by step, same strokes, against the original at ARM9 x1, x2 and x4 | the throws are the same: see below |
| Polygons of each picture against the middle of its neighbours | median 0.01 pixels, 99% under 1.1; the same for real and half-way pictures |
| Half turns against the exact ones | off by 0.0007 or less |
| Sprites half way | none with a drawing of neither neighbour; off the middle only at jumps |
| City: icons against the map | 264 of 265 pictures together; the other one is where the icon appears |
| Flashes (a picture unlike two neighbours that are alike), bots in menus, 45 s each | 0, as the original (100-167 before the fixes); 0 to 2 small ones with ARM9 x2, where pictures in between are missed |
| The same in battles, 60-170 s | a few, all at the game's own shakes and fades; the original has them too |
| Touch to first change, in a menu | 25-33 ms, original 50 |
| OpenGL, throw in a battle | 586 of 587 pictures different; real ones identical to the original's |
| 3D on both screens | the real pictures are the original's; each screen new 60 times a second |
| State saved at 120 and loaded in a new session; state from before the codes; memory full of rubbish | right |

Memory: words whose value depends on the ARM9's speed in the original itself (background unpacking, network counters) are left out.
Seven throws, 260-330 steps each: in a battle straight, slow and with a curve and steering; in the tutorial also after aiming (the slow one there only against x2).
- In the battle no word differs in two of the throws. In the slow one, the buffer where the music is mixed
  (0x0228EDC0-0x02297764: same data, a step apart) and 5 words of what looks like a stack, for one step.
- In the tutorial 0 to 18 words do, for 1 to 4 steps (one, 0x020BE024, in 60): a list that is emptied, load pointers and counters.
  The ball's place, the timer and the result are the same in all steps.
- After the tutorial's throw the next scene loads, and from there both runs are a few steps apart, as the original is with itself
  at another ARM9 speed. Nothing after that point has been compared.

## Buttons and stylus
The game asks for them once per step, at its start. A step uses under 80 of the 263 lines at x4, so it starts at line 0 of the
next refresh instead of in the VBlank: what is read is one refresh newer. **Always the same line**: samples stay 1/60 s apart
and a stroke gives the same throw. Not after a step of more than two VBlanks (loads).
Tools that feed input by step must know that a step reads one refresh after it starts.

## To do
Try it on the device; two consoles in wireless; the end of a battle, the shop, tournaments, the rest of the story. A layer that moves
at 60 in a new place: find its function in the queue and add it to LAYERFN.
