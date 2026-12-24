@ Pokemon Black: addresses and field map offsets used by field.s (what each one is: GAME.md, memory map).
@ An odd address is Thumb. White 2 has its own list with the same names (games/white2/caves/addr.s).
.equ OS_WAITIRQ,     0x0208459C   @ ARM
.equ SWAP,           0x02047990   @ main loop: swaps the 3D buffers if a draw asked for it (ARM)
.equ UPD,            0x02188759   @ field logic step
.equ DRW,            0x02188911   @ field draw
.equ TBL_LOGIC,      0x021D36D0   @ the field function table's entry for UPD
.equ CAM_LOAD,       0x02048AD0   @ loads a G3D camera into the 3D engine
.equ BALLOON_DRAW,   0x0219047D   @ draw-only part of the fieldmap+0x28 object
.equ PROLOGUE,       0x02189085   @ starts the 3D frame
.equ PRO_MODE0,      0x021897DD   @ its part for mode 0 (table entry replaced by pro_hook)
.equ FM_MMDLSYS,     0x38         @ fieldmap: map object system
.equ FM_MAPANIM,     0x48         @ fieldmap: map animations
.equ FM_CAMERA,      0xA4         @ fieldmap: G3D camera
.equ MMDLSYS_BUF,    0x18         @ map object system: first map object
.equ GATE_BYTE,      0x1C8        @ [arg0+0x1C]: frames since the last draw (events run at 0)
.equ LOOP_SITE,      0x020051A0   @ main loop "blx OS_WaitIrq" (Thumb)
.equ LOOP_ORIG,      0xE9FCF07F
.equ SETTER,         0x0204F638   @ render item position setter
.equ SETTER_ORIG,    0xE5903008
.equ SETTER_THUMB,   0
.equ HAS_ANIM,       1            @ anim.s is installed (gift-box cutscene)
.equ PTC_SITE,       0x02050BFC   @ particle main (0x02050BE8): its call to the step function
.equ PTC_ORIG,       0xEB00025C
.equ PTC_CALC,       0x02051574   @ moves every particle system one step
.equ PTC_THUMB,      0
@ battle.s
.equ BEW,            0x0220AF20   @ battle effect work (ov094)
.equ BEW_SITE,       0x021F7954   @ its main: the draw block
.equ BEW_ORIG0,      0xE806F650
.equ BEW_ORIG1,      0xE83EF650
.equ BEW_MCSS,       0x190        @ sprites, stage, field, camera
.equ BEW_STAGE,      0x194
.equ BEW_FIELD,      0x198
.equ BEW_CAMERA,     0x19C
.equ STAGE_DRAW,     0x021F69B1
.equ FIELD_DRAW,     0x021F6DD5
.equ MCSS_DRAW,      0x021FEE9D
.equ DRAW_START,     0x02047964
.equ LOOKAT,         0x020479D8
.equ DRAW_END,       0x02047970
.equ PTC_COUNT,      0x02051504   @ particles: number of systems, draw all
.equ PTC_DRAW,       0x02051534
.equ PTC_SYS,        0x02146A88   @ pointer to the 16 system pointers
.equ STAGE_NUM,      4            @ stage work: number of animations, first of its two models
.equ STAGE_OBJ,      0x24
.equ MODEL_ANMS,     8            @ model object: its animations
.equ OAM_SHADOW,     0x02146CC8   @ copy of the OAM (main screen), sent in the VBlank after each turn
.equ OAM_SHADOW_B,   0x540        @ the sub screen's, from there
@ menu.s
.equ BGW,            0x02146A44   @ pointer to the library's work for the 8 layers (0x2C bytes each, from +8)
.equ BGSET_SITE,     0x02040654   @ its place setter (0x02040618): the jump table that writes the registers
.equ BGSET_ORIG,     0x908FF106
.equ BGSET_CASES,    0x0204065C
.equ BGSET_THUMB,    0
.equ SWAP_SITE,      0x02005176   @ main loop: its call to SWAP (Thumb blx, not word aligned)
.equ SWAP_ORIG0,     0xF042FA4B
.equ SWAP_ORIG1,     0xF000EC0C
.equ VBL_SITE,       0x0200520E   @ VBlank interrupt: its call to VBL_FN (Thumb bl, not word aligned)
.equ VBL_ORIG0,      0xF000B508
.equ VBL_ORIG1,      0x4B05FA17
.equ VBL_FN,         0x02005641
.equ TASKS_SITE,     0x020051A4   @ main loop: its call to TASKS, the VBlank work (Thumb bl)
.equ TASKS_ORIG,     0xF844F000
.equ TASKS,          0x02005231
.equ ANIM4,          0x023DE700   @ anim.s in the 120 fps overworld
.equ TITLE_FN,       0x021B9DD0   @ title (ov088): draws its 3D scene
.equ TITLE_ORIG0,    0x1C04B5F8
.equ TITLE_ORIG1,    0x682088A1
.equ T_TRACK,        0x020115C1   @ camera track: goes on, camera from it
.equ T_TRACKCAM,     0x02011B8D
.equ T_FIRST,        0x020489F4   @ models: number of the first, one of them, draw, animation goes on
.equ T_OBJ,          0x02048A18
.equ T_DRAWOBJ,      0x02047A60
.equ T_ANIM,         0x02047910
.equ T_STATUS,       0x021BD538   @ place of its models
.equ T_TWO,          0            @ the model with two animations
.equ T_SEP,          0            @ 1 = the camera track moves outside of TITLE_FN
.equ AFF_SITE,       0x0207D61C   @ G2x_SetBGAffine: its first write to the registers
.equ AFF_ORIG,       0xE5805000
.equ BGUPD,          0x02041B94   @ library: writes the layers whose bit is set in [BGW] + 4
