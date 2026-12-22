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
