@ Pokemon White 2: addresses and field map offsets used by games/black/caves/field.s (what each one is:
@ GAME.md). An odd address is Thumb. Same names as games/black/caves/addr.s.
.equ OS_WAITIRQ,     0x02079BDC   @ ARM
.equ SWAP,           0x02049AE5   @ main loop: swaps the 3D buffers if a draw asked for it (Thumb here)
.equ UPD,            0x0217FFA5   @ field logic step
.equ DRW,            0x0218015D   @ field draw
.equ TBL_LOGIC,      0x021CA020   @ the field function table's entry for UPD
.equ CAM_LOAD,       0x0204A665   @ loads a G3D camera into the 3D engine (Thumb here, ARM in Black)
.equ BALLOON_DRAW,   0x021879AD   @ draw-only part of the fieldmap+0x28 object
.equ PROLOGUE,       0x02180911   @ starts the 3D frame
.equ PRO_MODE0,      0x021810BD   @ its part for mode 0 (table entry replaced by pro_hook)
.equ FM_MMDLSYS,     0x40         @ fieldmap: map object system
.equ FM_MAPANIM,     0x50         @ fieldmap: map animations
.equ FM_CAMERA,      0xB4         @ fieldmap: G3D camera
.equ MMDLSYS_BUF,    0x1C         @ map object system: first map object
.equ GATE_BYTE,      0x1CE        @ [arg0+0x1C]: frames since the last draw (events run at 0)
.equ LOOP_SITE,      0x020051A0   @ main loop "blx OS_WaitIrq" (Thumb)
.equ LOOP_ORIG,      0xED1CF074
.equ SETTER,         0x0204EA54   @ render item position setter (Thumb here, ARM in Black)
.equ SETTER_ORIG,    0x201C6883
.equ SETTER_THUMB,   1
.equ HAS_ANIM,       0
.equ PTC_SITE,       0x0204F98E   @ particle main (0x0204F980): its call to the step function
.equ PTC_ORIG,       0xFB6F       @ second half of the bl (the first is at a non word-aligned address)
.equ PTC_CALC,       0x02050071   @ moves every particle system one step (Thumb here, ARM in Black)
.equ PTC_THUMB,      1
@ battle.s
.equ BEW,            0x021F4280   @ battle effect work (ov168)
.equ BEW_SITE,       0x021DF2C4   @ its main: the draw block
.equ BEW_ORIG0,      0xFBFEF66A
.equ BEW_ORIG1,      0xFC28F66A
.equ BEW_MCSS,       0x190        @ sprites, stage, field, camera
.equ BEW_STAGE,      0x194
.equ BEW_FIELD,      0x198
.equ BEW_CAMERA,     0x19C
.equ STAGE_DRAW,     0x021DDFDD
.equ FIELD_DRAW,     0x021DE68D
.equ MCSS_DRAW,      0x021E6BC9
.equ DRAW_START,     0x02049AC5
.equ LOOKAT,         0x02049B1D
.equ DRAW_END,       0x02049ACD
.equ PTC_COUNT,      0x02050029   @ particles: number of systems, draw all
.equ PTC_DRAW,       0x02050049
.equ PTC_SYS,        0x02141990   @ pointer to the 16 system pointers
.equ STAGE_NUM,      8            @ stage work: number of animations, first of its two models
.equ STAGE_OBJ,      0x2C
.equ MODEL_ANMS,     4            @ model object: its animations
.equ JNT_TABLE,      0x0209B2CC   @ NNS anim format table: joint calc
.equ JNT_CALC,       0x020687DD
.equ OAM_SHADOW,     0x02141BC8   @ copy of the OAM (main screen), sent in the VBlank after each turn
.equ OAM_SHADOW_B,   0x540        @ the sub screen's, from there
@ menu.s
.equ BGW,            0x0214194C   @ pointer to the library's work for the 8 layers (0x2C bytes each, from +8)
.equ BGSET_SITE,     0x02044D44   @ its place setter (0x02044D28, Thumb here, ARM in Black): before its jump table
.equ BGSET_ORIG,     0x2C076989
.equ BGSET_CASES,    0x02044D49
.equ BGSET_THUMB,    1
.equ SWAP_SITE,      0x02005176   @ main loop: its call to SWAP (Thumb bl, not word aligned)
.equ SWAP_ORIG0,     0xF044FA79
.equ SWAP_ORIG1,     0xF000FCB5
.equ VBL_SITE,       0x02005236   @ VBlank interrupt: its call to VBL_FN (Thumb bl, not word aligned)
.equ VBL_ORIG0,      0xF000B508
.equ VBL_ORIG1,      0x4B05FA31
.equ VBL_FN,         0x0200569D
.equ TASKS_SITE,     0x020051A4   @ main loop: its call to TASKS, the VBlank work (Thumb bl)
.equ TASKS_ORIG,     0xF858F000
.equ TASKS,          0x02005259
.equ TITLE_FN,       0x0219D74C   @ title: draws its 3D scene
.equ TITLE_ORIG0,    0xB083B5F0
.equ TITLE_ORIG1,    0x99009000
.equ T_TRACKCAM,     0x020162A5   @ camera from its track
.equ T_FIRST,        0x0204A5D5   @ models: number of the first, one of them, draw, animation goes on
.equ T_OBJ,          0x0204A5ED
.equ T_DRAWOBJ,      0x02049B89
.equ T_ANIM,         0x02049A91
.equ T_STATUS,       0x021A1650   @ place of its models
.equ T_TWO,          2            @ the model with two animations
.equ T_SEP,          1            @ 1 = the camera track moves outside of TITLE_FN
.equ AFF_SITE,       0x02074A78   @ G2x_SetBGAffine: its first write to the registers
.equ AFF_ORIG,       0xE5805000
.equ BGUPD,          0x02045BC1   @ library: writes the layers whose bit is set in [BGW] + 4
