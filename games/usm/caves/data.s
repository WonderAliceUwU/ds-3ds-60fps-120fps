@ Ultimate Spider-Man, 120 fps: addresses of the game and layout of the caves' own data.
@ Code and data live in main memory that belongs to the ARM7's heap (0x023D8B54-0x023FF000) and is never asked for:
@ all zeros in every state looked at. The data is never written by a code.
@   0x023D9000 REC tables, 0x023E1000 NOWHERE, 0x023E2000-0x023E3FFF free (tests), 0x023E4000 DATA, 0x023EB000 caves
@ Up to commit 0480dd7 they were in start-up code at 0x020A1B00-0x020A77C0. A save state made then can have the main
@ thread waiting inside the old code: it is still there in the state, so nothing may be written on it.

@ --- the game ---
.equ STEP,        0x01FFD748    @ one pass of the main loop: send the 3D of the last step, logic, draw lists, VBlank
.equ SEND_LISTS,  0x01FFF214    @ sends the 7 draw lists, goes on from the DMA interrupt
.equ POSE_EVAL,   0x01FFE38C    @ (anim, model, time): writes the bones of a model for that time
.equ START_SEND,  0x020833E4    @ (render manager)
.equ WAIT_SEND,   0x02083398    @ (render manager): waits until the lists are sent
.equ RESET_3D,    0x02093148    @ what 0x0207D8A4 jumps to
.equ VBLANK_SYNC, 0x0205CA8C
.equ STREAM,      0x021475C0    @ pointer to the cartridge streamer: +0x53 it may start reads, +0x54 how many are left
.equ STREAM_STOP, 0x020867D4    @ (streamer): forbids reads and waits for the one on its way
.equ STREAM_GO,   0x02086810    @ (streamer, the old +0x53): starts the next read
.equ WIRELESS_ON, 0x0208B6F8    @ 0 without wireless
.equ RENDER,      0x021475C8    @ pointer to the render manager: +0 the 7 lists (+4 array, +0xC count)
.equ SYNC_FLAGS,  0x02145C18    @ +4: the last sync came late, +8: the one before too (both: the game runs a step undrawn)
.equ VCOUNT,      0x04000006
.equ SWAP_REG,    0x04000540
.equ STEP_SYNCED, 0x01FFD8B8   @ STEP comes back here from VBLANK_SYNC
.equ DRAW_SPRITE, 0x02024404
.equ DRAW_TEXT,   0x0201366C
.equ DRAW_STRING, 0x02013754
.equ DRAW_LETTER, 0x02013838
.equ VCOUNTER,    0x02145C24    @ VBlanks, counted in the interrupt
.equ OAM_MAIN,    0x0213D4A0    @ sprites of the step, copied to OAM after the VBlank
.equ OAM_SUB,     0x0213D8AC
.equ SPEED_REG,   0x04FFFA80    @ WideMelon 120: reads 2 where 120 Hz is available, write 2 for 120 Hz, 1 for 60
@ send methods (vtable +0x14) of the four kinds of nodes in the lists
.equ SEND_MODEL,  0x01FFF144    @ instance = [node + 4]
.equ SEND_ACTOR,  0x01FFC9F8    @ instance = [node + 0xBC]
.equ SEND_CAMERA, 0x0206F804
.equ SEND_SHADOW, 0x02083E48

@ --- the caves' data ---
.equ DATA,     0x023E4000
.equ MAGICV,   DATA             @ MAGIC once the area is cleared
.equ MODE,     DATA + 0x04      @ 2: 120 Hz, an extra picture between steps. 1: 60 Hz, the original game
.equ DUE,      DATA + 0x08      @ VBlank at which the current step should end
.equ NODES_N,  DATA + 0x0C      @ entries in the current NODES table
.equ NODES_C,  DATA + 0x10      @ the current NODES table (the other is the last step's)
.equ NODES_ON, DATA + 0x14      @ entries in the last step's
.equ NODES_OC, DATA + 0x18
.equ SHAD_N,   DATA + 0x1C      @ the same for shadows
.equ SHAD_C,   DATA + 0x20
.equ SHAD_ON,  DATA + 0x24
.equ SHAD_OC,  DATA + 0x28
.equ SAVE_P,   DATA + 0x2C      @ top of the SAVE stack
.equ POSE_N,   DATA + 0x30      @ models posed in this step
.equ POSE_P,   DATA + 0x34      @ next free word of POOL
.equ CURSOR,   DATA + 0x38      @ where the last node was found in the last step's table
.equ SENT,     DATA + 0x3C      @ 1: the lists as they are now have been sent whole
.equ IN_STEP,  DATA + 0x40      @ 1: inside STEP
.equ COST,     DATA + 0x44      @ scanlines that the halfway picture takes, the worst of late
.equ USED,     DATA + 0x48      @ scanlines from the buttons to the halfway picture done, the worst of late
.equ T0,       DATA + 0x4C      @ scanlines left when the buttons were read
.equ OLD_WAY,  DATA + 0x50      @ 1: no time for the halfway picture inside the step, it goes after the whole one
.equ MISSES,   DATA + 0x54      @ grows with every halfway picture left out, shrinks with the others
.equ QUIET,    DATA + 0x58      @ steps in a row, the old way, with time enough for the new one
.equ BLEND_T,  DATA + 0x5C      @ scanlines that blending takes
.equ REC_N,    DATA + 0x60      @ things drawn with sprites in this step
.equ REC_C,    DATA + 0x64      @ their table
.equ REC_O,    DATA + 0x68      @ the last step's
.equ REC_ON,   DATA + 0x6C
.equ STEPS,    DATA + 0x70      @ steps, counted
.equ RHYTHM,   DATA + 0x74      @ log2 of the parts of a first move: like the last moves seen
.equ LATE,     DATA + 0x78      @ VBlanks that the last step came late
.equ NODES_A,  DATA + 0xC0      @ 192 x (instance | matrix buffer | pose buffer << 1)
.equ NODES_B,  NODES_A + 0x300
.equ NODES_MAX, 192
.equ SHAD_A,   NODES_B + 0x300  @ 12 x (node, 4x3 matrix)
.equ SHAD_B,   SHAD_A + 12 * 52
.equ SHAD_MAX, 12
.equ OAM_NEXT, SHAD_B + 12 * 52 @ the next picture of the sprites, both screens
.equ SAVE,     OAM_NEXT + 0x800  @ what the in-between picture overwrites: (words) (address, count), from the bottom up
.equ SAVE_END, SAVE + 0x1000
.equ POSES,    SAVE_END         @ 32 x (model, its bones in POOL, | 1 while they are blended)
.equ POSES_MAX, 32
.equ POOL,     POSES + 8 * POSES_MAX   @ bones of the last step
.equ POOL_END, 0x023E87C0
.equ MAGIC,    0x75736D32

@ 64 bytes for each thing drawn with sprites in a step:
@   +0 who, +8 x, +12 y, +16 first entry (main, sub), +20 first matrix (main, sub), +24 how far in x, in y it was,
@   +32 the same for its matrix (4 halfwords), +40 its matrix, +48 parts left of that way, +49 log2 of the parts,
@   +52 step of its last change, +56 its last move (x, y), +60 mirrored, and FILM (sprites.s). +4 picture
.equ NOWHERE,  0x023E1000
.equ REC_MAX,  255
.equ REC_A,    0x023D9000
.equ REC_B,    REC_A + 0x4000
.equ MOVE_NEW, 48               @ pixels: further is a jump
.equ MOVE_ON,  160              @ when it goes on the way it was going

.equ LINES,    263              @ scanlines of a refresh, the VBlank starts at 192
.equ MARGIN,   10               @ lines kept free: the geometry engine ends after the sending does

.equ WORST,    240
.equ SPARE,    24               @ and this many more to read the buttons late, or to go back to the new way
.equ TO_LINE0, 71               @ lines from the VBlank to the start of the next refresh
.equ LINES_LATE, 156            @ LINES - TO_LINE0 - MARGIN - SPARE = 158, a value that fits
.equ LINES_NOW, 320             @ up to 57 lines after the second VBlank
.equ IE,       0x04000210

@ An in-between value is only drawn when both ends are close, across a cut (camera, turn, teleport) it stays whole.
.equ TURN_MAX, 0xE00            @ largest change of a rotation element (4096 = 1): about 50 degrees in one step
.equ MOVE_MAX, 0x1800           @ largest move in one step, running is 230
