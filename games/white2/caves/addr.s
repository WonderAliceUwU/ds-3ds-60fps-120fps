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
