# Bakugan Battle Brawlers (USA) at 120 pictures a second (WideMelon 120)

Game ID `B6RE 189761DF`. Target: WideMelon 120, whose display refreshes at 120 Hz while the game asks for it (register
0x04FFFA80). `codes.txt` is **generated** by `notes/build_codes.py` from `caves/*.s`: never edit it by hand.

## Current status
- 2026-12-23, first version. Everything here was measured on the Mac in WideMelon 120's core. **Not tried on a device yet.**
- 120 different pictures a second on the upper screen in the throw, the ball's run, the arena, the turns of a battle and the
  dialogues, with 60 steps a second as the original. Display and ARM9 on automatic.
- Still at 60: scenes with 3D on both screens (characters entering, throwing, "card won"), 2D layers that scroll, fades, loads.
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
that the heap was made that way. In the scenes played the game still had 248 KB free or more.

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
| 0x02029174 | draws a model (r0 = object) | MODEL: marks where each model starts |
| 0x01FF93D8, 0x01FF9328 | 3D library: commands, display lists | OPN, SENDDL |
| 0x01FFBC5C..., 0x01FFBEE0... | billboards | W_Rn, BLOCK |
| 0x01FFC7EC | mix of joints | SKIN |

The library runs from the ITCM, where codes cannot write: `ITCM` patches it from the table PATCHES in every step if needed.

- 0x020C1AFC + 0xC: 3D type. 0 none, 1 one screen, 2-4 both screens, one per VBlank with a capture. Only 0 and 1 are drawn at 120.
- 0x020C26C4 / 0x020C2ACC: OAM copies, upper and lower. 0x022113C0: view matrix. 0x022F2238: the ball's place.

## The picture in between
- Models are matched by their object, in order; while the commands are the same, matrices and vertices are averaged.
- **The ball turns up to 70 degrees in a step.** The average of two turns is squashed (18% there), so the ball would have pulsed
  60 times a second. `HALFTURN` gives the exact half turn for 10 to 100 degrees.
- View and object matrices are both averaged, so every point falls in the middle of its two places in the camera's space.
- Camera cuts (25 degrees or 32 units in a step), parts that appear, and moves over 64 units show the current place.
- Sprites: same drawing in the same place of the list, or the nearest one; moves over 24 pixels are jumps.
- With 3D on both screens the swap must wait for the right VBlank. Done at once, both screens showed the same picture.

## Checks (Mac)
| Check | Result |
|---|---|
| Memory step by step, same strokes, against the original at ARM9 x1, x2 and x4 | the throws are the same: see below |
| Polygons of each picture against the middle of its neighbours | median 0.01 pixels, 99% under 1.1; the same for real and half-way pictures |
| Half turns against the exact ones | off by 0.0007 or less |
| Sprites half way | none with a drawing of neither neighbour; off the middle only at jumps |
| OpenGL, throw in a battle | 586 of 587 pictures different; real ones identical to the original's |
| 3D on both screens | same pictures as the original |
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
Read once per step right after the VBlank, exactly as in the original: this is what keeps the throws the same. The real state
is shown when the original shows it and the half-way picture one refresh sooner. Reading later is possible (a step takes about 20
of 263 lines at x4) but not done.

## To do
Try it on the device; 3D on both screens; 2D layers that scroll; reading the stylus later; a field that tells wireless; both
players' Bakugan on one card; the rest of the menus and the story.
