@ Spider-Man 2, 120 fps: addresses of the game and layout of the caves' own data.
@ Code and data live in main memory that belongs to the ARM7's heap (0x023D6290-0x023FF000) and is never asked for:
@ all zeros in every state looked at. The data is never written by a code.
@   0x023D9000 REC tables, 0x023E1000 NOWHERE, 0x023E2000-0x023E3FFF free (tests), 0x023E4000 DATA, 0x023EC000 caves

@ --- the game ---
.equ STEP,        0x01FFC43C    @ one pass of the main loop: send the 3D of the last step, logic, draw lists, VBlank
.equ SEND_LISTS,  0x01FFD820    @ sends the 4 draw lists, goes on from the DMA interrupt
.equ POSE_COPY,   0x01FFD64C    @ (model, pose): copies the bones of a pose into the model
.equ START_SEND,  0x0204BD48    @ (render manager)
.equ WAIT_SEND,   0x0204BCFC    @ (render manager): waits until the lists are sent
.equ RESET_3D,    0x02055D90    @ what 0x0204AFA4 jumps to
.equ VBLANK_SYNC, 0x02038C24
.equ RENDER,      0x0215F078    @ pointer to the render manager: +0 the 4 lists (+4 array, +0xC count)
.equ VIDEO,       0x02160678    @ pointer to the video that is playing, 0 without one
.equ GAME_MODE,   0x0215B438    @ 14 play, 8 pause, 20 dialogue, 17 title
.equ IN_LEVEL,    14
.equ SYNC_FLAGS,  0x0215D6F8    @ +4: the last sync came late, +8: the one before too (both: the game runs a step undrawn)
.equ VCOUNT,      0x04000006
.equ SWAP_REG,    0x04000540
.equ DMA0_CNT,    0x040000B8
.equ STEP_SYNCED, 0x01FFC564    @ STEP comes back here from VBLANK_SYNC
.equ DRAW_SPRITE, 0x020159D0
.equ DRAW_TEXT,   0x0200CA98
.equ DRAW_STRING, 0x0200CB80
.equ DRAW_LETTER, 0x0200CC64
.equ VCOUNTER,    0x0215D704    @ VBlanks, counted in the interrupt
.equ OAM_MAIN,    0x0215B6E0    @ sprites of the step, copied to OAM after the VBlank. -8 entries used, -4 matrices
.equ OAM_SUB,     0x0215BAEC
.equ SPEED_REG,   0x04FFFA80    @ WideMelon 120: reads 2 where 120 Hz is available, write 2 for 120 Hz, 1 for 60
@ send methods (vtable +0x14) of the kinds of nodes in the lists
.equ SEND_MODEL,  0x01FFD784    @ instance = [node + 4]
.equ SEND_ACTOR,  0x01FFB95C    @ instance = [node + 0x2F4], these three
.equ SEND_ACTOR2, 0x0201BCE4
.equ SEND_ACTOR3, 0x0204C0A8
.equ SEND_SCENE,  0x0204C264    @ the camera of a scene, an animation: goes to SEND_ACTOR3 with the node - 0x5A8
.equ SEND_CAMERA, 0x02044E40
.equ SEND_SHADOW, 0x0204C390

@ --- the caves' data ---
.equ DATA,     0x023E4000
.equ MAGICV,   DATA             @ MAGIC once the area is cleared
.equ MODE,     DATA + 0x04      @ 3: 120 Hz, 120 steps a second. 2: 120 Hz, an extra picture between steps. 1: 60 Hz, the original game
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
.equ POSE_N,   DATA + 0x30      @ poses copied halfway into their model by blend.s
.equ VB_ODD,   DATA + 0x34      @ 1: the functions of the last VBlank were left out (vblank_calls)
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
.equ PHASE,    DATA + 0x78      @ 0, 1: halves of a step (MODE 3), 2: a whole one (steps.s)
.equ PLAYED,   DATA + 0x7C      @ 1: the level went on in this pass, no pause and no dialogue
.equ PUSHED,   DATA + 0x80      @ speed pushed between the two halves, and by how much
.equ PUSH_BY,  DATA + 0x84
.equ IN_PLAY,  DATA + 0x88      @ steps of play in a row
.equ LATE,     DATA + 0x8C      @ grows with every half that takes more than its VBlank, shrinks with the others
.equ REST,     DATA + 0x90      @ steps left without halves, after too many late ones
.equ REST_N,   DATA + 0x94      @ how many the next time
.equ NOW,      DATA + 0x98      @ 1: my own sending, to be waited for
.equ SOON,     DATA + 0x9C      @ play: halves with time enough still to see before sending each one at its own end
.equ SHOOK,    DATA + 0xA0      @ how far the camera shook in the last whole step
.equ SCENE,    DATA + 0xA4      @ not 0: the instance at hand is the camera of a scene
.equ CUT,      DATA + 0xA8      @ 1: that camera went to another shot in this step
.equ NODES_A,  DATA + 0xC0      @ 256 x (instance | buffer)
.equ NODES_B,  NODES_A + 0x400
.equ NODES_MAX, 256
.equ SHAD_A,   NODES_B + 0x400  @ 12 x (node, 4x3 matrix)
.equ SHAD_B,   SHAD_A + 12 * 52
.equ SHAD_MAX, 12
.equ POSES,    SHAD_B + 12 * 52 @ 16 x (model, pose), see POSE_N
.equ POSES_MAX, 16
.equ OAM_NEXT, POSES + 8 * POSES_MAX    @ the next picture of the sprites, both screens
.equ SAVE,     OAM_NEXT + 0x800  @ what the in-between picture overwrites: (words) (address, count), from the bottom up
.equ SAVE_END, SAVE + 0x6000
.equ DATA_END, SAVE_END
.equ MAGIC,    0x73326D33

@ 64 bytes for each thing drawn with sprites in a step:
@   +0 who, +8 x, +12 y, +16 first entry (main, sub), +20 first matrix (main, sub), +24 how far in x, in y it was,
@   +32 the same for its matrix (4 halfwords), +40 its matrix, +48 parts left of that way, +49 log2 of the parts,
@   +52 step of its last change, +56 its last move (x, y), +60 mirrored. +4 picture
.equ NOWHERE,  0x023E1000
.equ REC_MAX,  255
.equ REC_A,    0x023D9000
.equ REC_B,    REC_A + 0x4000
.equ MOVE_NEW, 20               @ pixels: further is a jump (equal words of a menu are 43 apart)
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
.equ MOVE_MAX, 0x1800           @ largest move in one step, running is 244
.equ BONE_MAX, 0x4000           @ the same for a bone in its model: the cars are bones that drive 6592 a step
.equ CAM_TURN, 0x200            @ the camera of a scene: it turns up to 67 and moves up to 670 a step, the cuts seen are of 1224 and
.equ CAM_MOVE, 0x800            @ 6388 or more

.equ SOON_N,   60
.equ TOO_LATE, 64               @ LATE: 16 late halves close together
.equ REST_MIN, 600              @ steps: 10 seconds
.equ REST_MAX, 9600
