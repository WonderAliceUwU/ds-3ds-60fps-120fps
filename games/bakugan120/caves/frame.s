@ One step of the game is one 60th of a second. At 120 Hz it lasts two VBlanks, and the game only gets to know of every
@ second one (VB): its queue of VBlank work, fades, network frame and wake-up run 60 times a second, as in the original.
@
@   real VBlank                   half VBlank                 real VBlank
@   | logic (3D written down)     | send the real 3D          |
@   | send the half-way 3D        |                           |
@   |                             | shows: half way           | shows: the real state (when the original shows it)
@
@ Register 0x04FFFA80 (WideMelon 120) reads 2 where 120 Hz can be had; writing 2 asks for it, writing 1 goes
@ back to 60. Anywhere else HZ stays 0 and every hook only does what the game did.

@ VB: site 0x020253A4 (the game's VBlank handler, after its push {r4-r8, lr}), was `ldr r5, =0x0220E580`.
VB:
    ldr   r5, =0x0220E580
    ldr   r0, =DATA
    ldr   r1, [r0, #HZ]
    cmp   r1, #0
    bxeq  lr
    cmp   r1, #1                   @ asked for in this step: this VBlank still ends a long picture
    moveq r1, #2
    streq r1, [r0, #HZ]
    moveq r1, #0
    streq r1, [r0, #PHASE]
    bxeq  lr
    ldr   r1, [r0, #PHASE]
    eors  r1, r1, #1
    str   r1, [r0, #PHASE]
    bxeq  lr
    ldr   r1, [r0, #HREADY]        @ the half VBlank: the sprites half way, and wake up who waits in PRESENT
    cmp   r1, #0
    beq   1f
    mov   r1, #0
    str   r1, [r0, #HREADY]
    ldr   r0, =HALFOAM
    mov   r1, #0x07000000
    mov   r2, #0x800
2:  ldmia r0!, {r3-r8, r12, lr}
    stmia r1!, {r3-r8, r12, lr}
    subs  r2, r2, #32
    bne   2b
1:  ldr   r0, =0x027E3FF8
    ldr   r1, [r0]
    orr   r1, r1, #1
    str   r1, [r0]
    pop   {r4-r8, pc}

@ STEP: site 0x02020AB4, was `bl 0x02025390` (r0 = game updates in this step; the start of each turn of the main loop).
STEP:
    push  {r4-r6, lr}
    mov   r6, r0
    ldr   r4, =DATA
    ldr   r0, [r4, #MAGIC]
    ldr   r1, =0x424B3132
    cmp   r0, r1
    beq   1f
    mov   r0, #0                   @ first time since the memory was taken: the other hooks only come after this
    mov   r2, #0x100
2:  subs  r2, r2, #4
    str   r0, [r4, r2]
    bne   2b
    str   r1, [r4, #MAGIC]
    b     run
1:  ldr   r0, =0x02021350          @ the last of them is not there yet
    ldr   r0, [r0]
    ldr   r1, =0xEB00722E
    cmp   r0, r1
    beq   run
    mov   r0, #0
    str   r0, [r4, #REC]
    str   r0, [r4, #SWAPREQ]
    ldr   r5, =0x04FFFA80
    ldr   r0, [r5]
    cmp   r0, #2
    movne r0, #0
    strne r0, [r4, #HZ]
    strne r0, [r4, #VALID]
    bne   run
    mov   r0, #2                   @ asked in every step: a saved state brings these fields back, but not the display's rate
    str   r0, [r5]
    ldr   r0, [r4, #HZ]
    cmp   r0, #0
    moveq r0, #1
    streq r0, [r4, #HZ]
    bl    ITCM
    ldr   r1, =0x020C1AFC          @ which screens have 3D: 1 = one of them
    ldrb  r0, [r1]
    cmp   r0, #0
    ldrne r0, [r1, #4]
    ldreq r0, [r1, #12]
    cmp   r0, #1
    movhi r0, #0
    strhi r0, [r4, #VALID]
    bhi   run
    mov   r0, #1
    str   r0, [r4, #REC]
    bl    STREAM_NEW
run:
    mov   r0, r6
    ldr   r12, =0x02025390
    pop   {r4-r6, lr}
    bx    r12

@ ITCM: the 3D library runs from the ITCM, where codes cannot write: its sites are patched from here (table PATCHES:
@ address, original word, new word).
ITCM:
    ldr   r0, =PATCHES
    ldmia r0, {r1-r3}
    ldr   r12, [r1]
    cmp   r12, r3
    bxeq  lr
1:  ldmia r0!, {r1-r3}
    cmp   r1, #0
    bxeq  lr
    ldr   r12, [r1]
    cmp   r12, r2
    streq r3, [r1]
    b     1b

@ SWAP: site 0x0202683C, was `str r1, [r0]` (SWAP_BUFFERS). At 120 Hz the swap waits for PRESENT: done here, it
@ would show at the half VBlank, half a step before the game changes the rest of the picture.
SWAP:
    push  {r4, lr}
    ldr   r4, =DATA
    ldr   r12, [r4, #HZ]
    cmp   r12, #0
    streq r1, [r0]
    strne r1, [r4, #SWAPV]
    movne r12, #1
    strne r12, [r4, #SWAPREQ]
    pop   {r4, pc}

@ RESET: sites 0x020211B8 and 0x02021224, were `bl 0x02007300` (soft reset): back to 60 Hz.
RESET:
    ldr   r1, =DATA
    mov   r2, #0
    str   r2, [r1, #HZ]
    ldr   r1, =0x04FFFA80
    ldr   r2, [r1]
    cmp   r2, #2
    moveq r2, #1
    streq r2, [r1]
    ldr   r12, =0x02007300
    bx    r12

@ PRESENT: sites 0x02021350 and 0x02021128, were `bl 0x0203DC10` (r0 = object: wait for the VBlank).
PRESENT:
    push  {r0, r4-r11, lr}
    ldr   r4, =DATA
    ldr   r0, [r4, #HZ]
    cmp   r0, #0
    ldreq r0, [r4, #REC]
    cmpeq r0, #0
    beq   9f
    ldr   r0, [r4, #REC]
    cmp   r0, #0
    bne   3f
    ldr   r0, [r4, #HZ]            @ 3D on both screens: only swap at the right VBlank
    cmp   r0, #2
    bne   7f
    bl    HALFWAIT
7:  bl    DOSWAP
    b     9f
3:  bl    STREAM_END
    ldr   r12, =0x01FF92A4         @ what the library still keeps (matrices)
    blx   r12
    bl    CAMCUT
    ldr   r0, [r4, #HZ]
    cmp   r0, #2
    ldreq r0, [r4, #VALID]
    cmpeq r0, #1
    bne   5f
    ldr   r0, [r4, #PHASE]
    cmp   r0, #0                   @ the time of the picture in between is over
    bne   5f
    bl    OAMHALF
    bl    STREAM_HALF
    bl    DOSWAP
    mov   r0, #1
    str   r0, [r4, #HREADY]
    bl    HALFWAIT
5:  bl    OAMKEEP
    ldr   r0, [r4, #SENT]
    cmp   r0, #0
    bleq  STREAM_REAL
    bl    DOSWAP
    mov   r0, #1
    str   r0, [r4, #VALID]
    mov   r0, #0
    str   r0, [r4, #REC]
9:  pop   {r0, r4-r11, lr}
    ldr   r12, =0x0205251C
    bx    r12
HALFWAIT:                          @ until the half VBlank has gone by
    push  {lr}
1:  ldr   r0, [r4, #PHASE]
    cmp   r0, #0
    popne {pc}
    mov   r0, #1
    mov   r1, #1
    ldr   r12, =0x02004828         @ OS_WaitIrq(1, VBlank)
    blx   r12
    b     1b
DOSWAP:
    ldr   r0, [r4, #SWAPREQ]
    cmp   r0, #0
    ldrne r0, [r4, #SWAPV]
    ldrne r1, =0x04000540
    strne r0, [r1]
    bx    lr

@ The camera cut: nothing is half way in this step. r4 = DATA. The library keeps its view matrix at 0x022113C0.
@ A cut: one of the three axes turned over about 25 degrees, or the place moved over CUT.
CAMCUT:
    push  {r4-r11, lr}
    ldr   r5, =0x022113C0
    add   r6, r4, #CAM
    mov   r7, #1
    mov   r8, #3
1:  mov   r9, #0                   @ dot product of a column of both
    mov   r10, #0
2:  ldr   r0, [r5, r10]
    ldr   r1, [r6, r10]
    mla   r9, r0, r1, r9
    add   r10, r10, #12
    cmp   r10, #36
    bne   2b
    cmp   r9, #0xE80000            @ of 0x1000000
    movlt r7, #0
    add   r5, r5, #4
    add   r6, r6, #4
    subs  r8, r8, #1
    bne   1b
    ldr   r5, =0x022113C0
    add   r6, r4, #CAM
    mov   r10, #36
3:  ldr   r0, [r5, r10]
    ldr   r1, [r6, r10]
    subs  r0, r0, r1
    rsbmi r0, r0, #0
    cmp   r0, #CUT
    movgt r7, #0
    add   r10, r10, #4
    cmp   r10, #48
    bne   3b
    str   r7, [r4, #MIX]
    ldmia r5!, {r0-r3, r8, r9}
    stmia r6!, {r0-r3, r8, r9}
    ldmia r5!, {r0-r3, r8, r9}
    stmia r6!, {r0-r3, r8, r9}
    pop   {r4-r11, pc}
    .ltorg
