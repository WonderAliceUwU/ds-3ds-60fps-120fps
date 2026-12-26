@ The only part in main memory: the VBlank interrupt's first instructions, at 0x02000000. The codes cannot write to ITCM, so they leave
@ a piece of 1 KB at STAGE each time, with its number, and this copies it. When all of them are there, the game's calls are changed.
@ STAGE, TOTAL, TAG and BASE come from notes/build_codes.py.
    .syntax unified
    .arm
    .text
    .global VBL, PART
VBL:                                @ 0x0201D4A8 (was push {r3, lr})
    push  {r3, lr}
    ldr   r0, PART
    ldr   r1, =TAG
    subs  r2, r0, r1
    blo   2f
    cmp   r2, #TOTAL
    beq   3f
    bhi   2f
    ldr   r3, =STAGE
    ldr   ip, [r3], #4
    cmp   ip, r0
    bne   2f
    ldr   r1, =BASE
    add   r1, r1, r2, lsl #10
    mov   r2, #1024
1:  ldr   ip, [r3], #4
    str   ip, [r1], #4
    subs  r2, r2, #4
    bne   1b
    add   r0, r0, #1                @ only now: the codes may come in again in the middle of the copy
    str   r0, PART
2:  ldr   pc, =0x0201D4AC
3:  bl    vblank
    b     2b
PART: .word 0                       @ TAG + how many pieces are in place
    .ltorg
