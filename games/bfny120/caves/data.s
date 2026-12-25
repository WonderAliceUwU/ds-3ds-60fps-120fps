@ Spider-Man: Battle for New York, 120 fps: addresses of the game and layout of the caves' own data.
@ The engine is a later version of Ultimate Spider-Man's (games/usm): same draw lists, instances, camera, sprites. The caves
@ come from there, no address is the same.
@ Code and data live in the last 80 KB of the game's heap. A code lowers the end of the heap before the game creates it
@ (HEAP_END in build_codes.py), so the game never gives that memory out.
@   0x023CC000 POSES and POOL, 0x023D0000 REC tables, 0x023D8000 NOWHERE, 0x023D9000 DATA, 0x023DD800 caves

@ --- the game ---
.equ STEP,        0x02028E68    @ one pass of the main loop: send the 3D of the last step, logic, draw lists, VBlank
.equ START_SEND,  0x0209238C    @ (render manager): sends the 7 draw lists, goes on from the DMA interrupt
.equ WAIT_SEND,   0x020923C8    @ (render manager): waits until the lists are sent
.equ RESET_3D,    0x0207C3F4
.equ VBLANK_SYNC, 0x0209F0B0
.equ PARTS,       0x02161474    @ the game's parts: +8 render manager, +0xC cartridge streamer
.equ RENDER,      PARTS + 8     @ pointer to the render manager: +0 the 7 lists (+4 array, +0xC count)
.equ STREAM,      PARTS + 0xC   @ pointer to the cartridge streamer: +0x52 reading, +0x53 it may start reads, +0x54 how many are left
.equ STREAM_STOP, 0x020978C8    @ (streamer): forbids reads and waits for the one on its way
.equ STREAM_GO,   0x02097894    @ (streamer): allows one read in this step and starts it
.equ POSE_EVAL,   0x01FFC05C    @ (anim, model, time): writes the bones of a model for that time
.equ STREAM_NEXT, 0x02097828    @ (streamer): starts the next read if there may be one
.equ VCOUNT,      0x04000006
.equ SWAP_REG,    0x04000540
.equ STEP_SYNCED, 0x02028F38    @ STEP comes back here from VBLANK_SYNC
.equ DRAW_SPRITE, 0x0208E024
.equ DRAW_TEXT,   0x0208BB24
.equ DRAW_STRING, 0x0208BA5C
.equ DRAW_LETTER, 0x0208B9EC
.equ OAM_MAIN,    0x02172AF0    @ sprites of the step, copied to OAM after the VBlank. -8 entries used, -4 matrices used
.equ OAM_SUB,     0x02172EFC
.equ SPEED_REG,   0x04FFFA80    @ WideMelon 120: reads 2 where 120 Hz is available, write 2 for 120 Hz, 1 for 60
@ send methods (vtable +0x14) of the kinds of nodes in the lists
.equ SEND_MODEL,  0x01FFCDEC    @ instance = [node + 4]
.equ SEND_ACTOR,  0x01FFE510    @ instance = [node + 0xBC]
.equ SEND_ACTOR2, 0x020939B4    @ the same
.equ SEND_CAMERA, 0x020867F0
.equ SEND_SHADOW, 0x02094BC8

@ --- play (play.s) ---
.equ PAD,           0x02171C10  @ the buttons: +4 held, +8 released, +0xC pressed
.equ READ_PAD,      0x0208E64C  @ (PAD): reads them
.equ UPDATE_MODEL,  0x01FFCD60  @ update functions (vtable +8) of the things in the level's list: a model
.equ UPDATE_CAMERA, 0x02088BC8
.equ FAR_SCROLL,    0x02052E1C  @ (level): the far background follows the camera
.equ GROUPS,        0x02171B74  @ pointer to the object groups: +4... 10 pointers to groups, [+4] is an array: +4 objects, +0xC count
.equ UPDATE_ALL,    0x01FFB188  @ updates the object groups
.equ UPDATE_SOLID,  0x01FF846C  @ (object): move, collide, react, decide
.equ UPDATE_ACTOR,  0x01FFDA10  @ (object): the same and its model
.equ UPDATE_CAR,    0x02058CB8  @ update function of a kind with a model that is not an actor
.equ PLACE_MODEL,   0x01FFDDC8  @ (object): puts that model where the thing is
.equ COLLIDE,       0x01FF897C
.equ CLOCK_EVENT,   0x01FFECE4
.equ PLAYER_REACT,  0x02035A54  @ vtable +0x68 of the player's characters
.equ CAM_VARS,      0x0215FCD8  @ the camera's variables, target at +0x24, +0x28
.equ CAM_VARS_SIZE, 0x90
.equ CAM_SIZE,      0x9C0       @ of the camera from +0x1CC on, its filters
.equ MOVE,          0x020904B4  @ (mover, place): speed += acceleration, place += speed, x and y
.equ SPEED_UP,      0x02086168  @ (axis, dt = 0x100)
.equ MODEL_STEP,    0x02096C04
.equ ANIM_ADV,      0x02096D60
.equ TWEEN,         0x0200B284  @ (tween, parameters): takes a parameter of the camera to its new value, with a speed of its own
.equ PLACE_GONE,    0x0208C40C  @ destroys the object groups, when a level is thrown away
.equ ACTOR_LOOK,    0x01FFDB6C  @ inside UPDATE_ACTOR, when it is in its place: animation, matrices
.equ ANIM_END,      0x0209708C  @ (model, animation): its last frame
.equ FRAME_DATA,    0x02096F60  @ (model, kind): data of the animation for its frame
.equ DUE_MARK,      0x48414C46
.equ NEW_TAG,       0x48420000

@ --- the caves' data ---
.equ DATA,     0x023D9000
.equ MAGICV,   DATA             @ MAGIC once the area is cleared
.equ MODE,     DATA + 0x04      @ 2: 120 Hz, an extra picture between steps. 1: 60 Hz, the original game. 3: play at 120 steps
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
.equ VCOUNTER, DATA + 0x30      @ VBlanks, counted in the interrupt (vblank): the game keeps no count of its own
.equ POSE_N,   DATA + 0x34      @ models posed in this step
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
.equ POSE_P,   DATA + 0x78      @ next free word of POOL
@ play at 120 steps a second (play.s)
.equ HALF,     DATA + 0x7C      @ 1: this pass of STEP is the extra half step
.equ PLAYING,  DATA + 0x80      @ 1: the last step updated the level's objects
.equ LEVEL,    DATA + 0x84
.equ KEYS,     DATA + 0x88      @ buttons of the last whole step
.equ KEYS_NEW, DATA + 0x8C      @ those that changed since then
.equ SNAP_OK,  DATA + 0x90      @ 1: SNAP holds the camera of the last whole step
.equ CAM,      DATA + 0x94
.equ ACTORS_N, DATA + 0x98      @ objects that moved in the last whole step
.equ MOVED_N,  DATA + 0x9C      @ objects that did their half 1
.equ MOVED_P,  DATA + 0xA0
.equ HALVED_N, DATA + 0xA4      @ models that did theirs
.equ HALVED_P, DATA + 0xA8
.equ SPLIT,    DATA + 0xAC      @ 1: the object of now moves in two halves
.equ CUR,      DATA + 0xB0
.equ KIND,     DATA + 0xB4      @ what its update went through: 1 solid, 2 actor
.equ DECIDED,  DATA + 0xB8      @ the player, if it decided in half 1
.equ PRESSED,  DATA + 0xBC      @ buttons pressed and released between both halves
.equ RELEASED, DATA + 0xC0
.equ ROOT,     DATA + 0xC4      @ 3 words, for root_bone
.equ KIDS_N,   DATA + 0xD0      @ things carried by an object, updated by it in the last whole step
.equ LAG,      DATA + 0xD4      @ the object that its own decision has moved, x, y
.equ P_LATE,   DATA + 0xE0      @ play: 1: no time to send a picture in the step that makes it, the next one does, as in the original
.equ P_MISS,   DATA + 0xE4      @ grows with every picture left out, shrinks with the others
.equ P_QUIET,  DATA + 0xE8      @ steps in a row, the late way, with time enough
.equ P_COST,   DATA + 0xEC      @ scanlines that the sending takes, the worst of late
.equ CAM_LAG,  DATA + 0xF0      @ what the camera frames with the player: the object, how far its own decision moved it, x, y
.equ P_USED,   DATA + 0x100     @ play: scanlines from the buttons to the picture sent, the worst of late: 0 the half step, + 4 the whole one
.equ LINES_PLAY, 156            @ from line 2 to the VBlank, less MARGIN and SPARE: with more than this the buttons are not waited for
.equ NODES_A,  DATA + 0x110     @ 192 x (instance | matrix buffer | pose buffer << 1)
.equ NODES_B,  NODES_A + 0x300
.equ NODES_MAX, 192
.equ SHAD_A,   NODES_B + 0x300  @ 12 x (node, 4x3 matrix)
.equ SHAD_B,   SHAD_A + 12 * 52
.equ SHAD_MAX, 12
.equ OAM_NEXT, SHAD_B + 12 * 52 @ the next picture of the sprites, both screens
.equ SAVE,     OAM_NEXT + 0x800  @ what the in-between picture overwrites: (words) (address, count), from the bottom up
.equ SAVE_END, 0x023DD7F0        @ a character in full is 1.8 KB
.equ POSES,    0x023CC000       @ 32 x (model, its bones in POOL, | 1 while they are blended)
.equ POSES_MAX, 32
.equ POOL,     POSES + 8 * POSES_MAX   @ bones of the last step
.equ POOL_END, 0x023D0000
.equ MAGIC,    0x62666E79

@ 64 bytes for each thing drawn with sprites in a step:
@   +0 who, +8 x, +12 y, +16 first entry (main, sub), +20 first matrix (main, sub), +24 how far in x, in y it was,
@   +32 the same for its matrix (4 halfwords), +40 its matrix, +48 parts left of that way, +49 log2 of the parts,
@   +52 step of its last change, +56 its last move (x, y), +60 mirrored. +4 picture
.equ NOWHERE,  0x023D8000
.equ REC_MAX,  255
.equ REC_A,    0x023D0000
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

@ Tables of play, in the place of REC_B: play notes no sprites
.equ SNAP,     REC_B
.equ ACTORS,   REC_B + 0xC00
.equ ACTORS_MAX, 256
.equ MOVED,    REC_B + 0x1000
.equ HALVED,   REC_B + 0x1400
.equ HALVED_MAX, 256
.equ KIDS,     REC_B + 0x1C00   @ (thing, the object that carries it, its class, 0)
.equ KIDS_MAX, 32
.equ LAG_MAX,  0x800

@ An in-between value is only drawn when both ends are close, across a cut (camera, turn, teleport) it stays whole.
.equ TURN_MAX, 0xE00            @ largest change of a rotation element (4096 = 1): about 50 degrees in one step
.equ MOVE_MAX, 0x1800           @ largest move in one step, running is 230
