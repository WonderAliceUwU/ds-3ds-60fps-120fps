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
    streq r0, [r0, #SHOWN]         @ the game's own VBlank work runs now: sprites of this step may be on the screen already
    moveq r1, #0
    streq r1, [r0, #HREADY]        @ a picture in between that came too late is not shown any more
    bxeq  lr
    ldr   r1, [r0, #HREADY]        @ the half VBlank: the sprites half way, and wake up who waits in PRESENT
    cmp   r1, #0
    streq r1, [r0, #LAYOBJ]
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
    push  {lr}
    bl    LAYERS
    pop   {lr}
    ldr   r4, =DATA
    ldr   r0, [r4, #DUAL]
    cmp   r0, #0
    beq   1f
    ldr   r5, =0x020C1AFC          @ 3D on both screens: the live 3D changes to the other screen here too
    ldr   r6, [r5]
    ldr   r7, [r5, #8]
    mov   r0, #0
    strb  r0, [r5]                 @ (a new type of 3D waits for its own VBlank)
    ldr   r0, [r4, #NEXT]
    str   r0, [r4, #SCR]
    str   r0, [r5, #8]
    mov   r0, r5
    ldr   r12, =0x02026890
    blx   r12
    str   r6, [r5]
    str   r7, [r5, #8]
    ldr   r0, =0x020C2ACC          @ the 12 sprites that show the captured picture
    ldr   r1, =0x07000400
    mov   r2, #12
3:  ldmia r0!, {r3, r5}
    str   r3, [r1], #4
    strh  r5, [r1], #4
    subs  r2, r2, #1
    bne   3b
1:  ldr   r0, =0x027E3FF8
    ldr   r1, [r0]
    orr   r1, r1, #1
    str   r1, [r0]
    pop   {r4-r8, pc}

@ LAYERS: 2D layers that move. The game places them from its queue of VBlank work, fn(object). At the half VBlank the
@ same function gets a copy of the object with its place half way. Known functions: LAYERFN (address, the sum of its
@ first and third words, where the places are in the object: two halfwords, 4 bytes apart; bits of
@ the first one under a pixel, + 0x100 to round up).
LAYERS:
    push  {r4-r9, lr}
    ldr   r4, =0x0220E580          @ +0 where it is written, +1 where it is read, +0x20 functions, +0x64 objects
    ldrb  r5, [r4, #1]
1:  ldrb  r0, [r4]
    cmp   r0, r5
    beq   8f
    add   r6, r4, r5, lsl #2
    ldr   r7, [r6, #0x20]
    ldr   r8, [r6, #0x64]
    ldr   r6, =LAYERFN
2:  ldmia r6!, {r0, r1, r2, r12}
    cmp   r0, #0
    beq   3f
    cmp   r0, r7
    bne   2b
    ldr   r3, [r7]
    ldr   r9, [r7, #8]
    add   r3, r3, r9
    cmp   r3, r1
    beq   4f
3:  add   r5, r5, #1
    cmp   r5, #17
    moveq r5, #0
    b     1b
4:  ldr   r3, =DATA                @ found: r7 function, r8 object, r2 its places
    ldr   r9, [r3, #LAYOBJ]
    str   r8, [r3, #LAYOBJ]
    add   r4, r8, r2
    ldrh  r5, [r4]
    ldrh  r6, [r4, #4]
    ldrh  r0, [r3, #LAYOLD]
    ldrh  r1, [r3, #LAYOLD+2]
    strh  r5, [r3, #LAYOLD]
    strh  r6, [r3, #LAYOLD+2]
    cmp   r9, r8
    bne   9f                       @ the first time: nothing to go half way from
    mov   r0, r0, lsl #16          @ in whole pixels, and rounded as the sprites that go with the layer (their average
    mov   r0, r0, asr #16          @ is rounded up; a layer that moves the other way, down). Else they shook by a pixel.
    mov   r5, r5, lsl #16
    mov   r5, r5, asr #16
    mov   r9, r12, lsr #8
    and   r12, r12, #0xFF
    sub   r3, r0, r5
    add   r3, r3, #0x400           @ (a jump: where it is now)
    cmp   r3, #0x800
    bcs   5f
    mov   r0, r0, asr r12
    add   r0, r0, r5, asr r12
    add   r0, r0, r9
    mov   r5, r0, asr #1
    mov   r5, r5, lsl r12
5:
    sub   r1, r1, r6
    mov   r1, r1, lsl #16
    mov   r1, r1, asr #17
    add   r9, r1, #0x200
    cmp   r9, #0x400
    movcs r1, #0
    add   r6, r6, r1
    sub   sp, sp, #8
    strh  r5, [sp]
    strh  r6, [sp, #4]
    sub   r0, sp, r2
    blx   r7
    add   sp, sp, #8
    b     9f
8:  ldr   r3, =DATA
    mov   r0, #0
    str   r0, [r3, #LAYOBJ]
9:  pop   {r4-r9, pc}
    .ltorg
LAYERFN:
    .word 0x0221B67C, 0xE1D026BC + 0xE59F1060 - 0x100000000, 0x6C, 4   @ map of the city: three layers
    .word 0x02224EDC, 0xE1D03DFA + 0xE59F2018 - 0x100000000, 0xDA, 0   @ a menu that slides in
    .word 0x0225F080, 0xE92D4008 + 0xE1D010F0 - 0x100000000, 0, 0x100   @ battle: the cards slide in
    .word 0

@ FLIP: the call to 0x02026890 in the game's VBlank work (r0 = object: which screen has the live 3D). The game changes
@ it in every step; at 120 Hz it changes in every VBlank, but the game's own mark goes on as it was.
FLIP:
    ldr   r1, =DATA
    ldr   r2, [r1, #DUAL]
    cmp   r2, #0
    beq   1f
    ldrb  r2, [r0]
    cmp   r2, #0                   @ a new type of 3D: as the game does
    bne   1f
    push  {r4, r5, r6, lr}
    mov   r4, r0
    ldr   r5, [r0, #8]
    ldr   r2, [r1, #NEXT]
    str   r2, [r1, #SCR]
    str   r2, [r0, #8]
    ldr   r12, =0x02026890
    blx   r12
    eor   r5, r5, #1
    str   r5, [r4, #8]
    pop   {r4, r5, r6, pc}
1:  ldr   r12, =0x02026890
    bx    r12

@ BOX: entry of 0x020290C0 (is this model on the screen?; r0 = object). What is written down is for both screens: yes.
BOX:
    ldr   r12, =DATA
    ldr   r12, [r12, #DUAL]
    cmp   r12, #0
    movne r0, #1
    bxne  lr
    push  {r3, r4, lr}             @ the instruction replaced
    ldr   r12, =0x020290C4
    bx    r12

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
    str   r0, [r4, #SHOWN]
    str   r0, [r4, #SWAPREQ]
    ldr   r5, =0x04FFFA80
    ldr   r0, =0x020C06E0          @ the wireless library is on: the original, at 60
    ldrh  r0, [r0]
    cmp   r0, #0
    movne r0, #1
    strne r0, [r5]
    ldreq r0, [r5]
    cmp   r0, #2
    movne r0, #0
    strne r0, [r4, #HZ]
    strne r0, [r4, #VALID]
    strne r0, [r4, #DUAL]
    bne   run
    mov   r0, #2                   @ asked in every step: a saved state brings these fields back, but not the display's rate
    str   r0, [r5]
    ldr   r0, [r4, #HZ]
    cmp   r0, #0
    moveq r0, #1
    streq r0, [r4, #HZ]
    bl    ITCM
    ldr   r1, =0x020C1AFC          @ which screens have 3D: 1 = one of them, 2 = both with one camera
    ldrb  r3, [r1]
    cmp   r3, #0
    ldrne r0, [r1, #4]
    ldreq r0, [r1, #12]
    mov   r2, #0
    cmp   r0, #2
    bne   3f
    cmp   r3, #0
    ldreq r2, [r1, #0x10]
    ldreq r3, [r1, #0x14]
    cmpeq r2, r3
    movne r2, #0
    moveq r2, #1
    moveq r0, #1
3:  ldr   r3, [r4, #DUAL]
    str   r2, [r4, #DUAL]
    cmp   r3, r2                   @ another way to show it: nothing to go half way from
    movne r3, #0
    strne r3, [r4, #VALID]
    ldrne r3, [r1, #8]
    eorne r3, r3, #1
    strne r3, [r4, #SCR]
    cmp   r0, #1
    movhi r0, #0
    strhi r0, [r4, #VALID]
    bhi   run
    mov   r0, #1
    str   r0, [r4, #REC]
    bl    STREAM_NEW
run:
    ldr   r0, [r4, #MAGIC]         @ Buttons and stylus are read once, soon after this: start the step at line 0 instead of
    ldr   r1, =0x424B3132          @ in the VBlank, so what is read is one refresh newer. Always the same line: with a wait
    cmp   r0, r1                   @ that changes, a stroke's samples would not be 1/60 s apart and the throw not the same.
    ldreq r0, [r4, #HZ]
    cmpeq r0, #2
    ldreq r0, [r4, #LONG]          @ Not after a long step (a load): then the game may make the screen black right at the
    cmpeq r0, #0                   @ start of the step, and one picture got out before it.
    bne   2f
    mov   r1, #0x04000000
1:  ldrh  r0, [r1, #6]             @ VCOUNT
    cmp   r0, #192
    bcs   1b
2:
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
    ldr   r0, [r4, #SHOWN]
    str   r0, [r4, #LONG]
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
    bne   8f
    bl    HALFWAIT
8:  bl    DOSWAP
    b     9f
3:  bl    STREAM_END
    ldr   r12, =0x01FF92A4         @ what the library still keeps (matrices)
    blx   r12
    bl    CAMCUT
    ldr   r0, [r4, #DUAL]
    cmp   r0, #0
    blne  PROJECT
    ldr   r0, [r4, #HZ]
    cmp   r0, #2
    ldreq r0, [r4, #VALID]
    cmpeq r0, #1
    bne   5f
    ldr   r0, [r4, #PHASE]
    cmp   r0, #0                   @ the time of the picture in between is over
    ldreq r0, [r4, #SHOWN]         @ (a step of more than two VBlanks: going back to half way was seen as a flash)
    cmpeq r0, #0
    bne   5f
    bl    OTHER
    ldr   r0, [r4, #DUAL]
    cmp   r0, #0
    bleq  OAMHALF
    ldr   r0, [r4, #DUAL]
    cmp   r0, #0
    ldrne r0, [r4, #NEXT]
    blne  DUALOAM
    bl    STREAM_HALF
    bl    DOSWAP
    ldr   r0, [r4, #PHASE]
    cmp   r0, #0
    moveq r0, #1
    streq r0, [r4, #HREADY]
5:  ldr   r0, [r4, #HZ]            @ (with no picture in between too: else the scene is seen before the game's VBlank
    cmp   r0, #2                   @ work of this step, which may make the screen black)
    bleq  HALFWAIT
    ldr   r0, [r4, #DUAL]
    cmp   r0, #0
    bleq  OAMKEEP
    ldr   r0, [r4, #SENT]
    cmp   r0, #0
    bne   6f
    ldr   r0, =0x020C1AFC
    ldrb  r1, [r0]
    cmp   r1, #0                   @ a new type of 3D comes: the screen that the game meant
    ldrne r0, [r0, #8]
    ldreq r0, [r4, #SCR]
    eoreq r0, r0, #1
    movne r5, #0                   @ (and its sprites)
    moveq r5, #1
    bl    FORSCREEN
    ldr   r0, [r4, #DUAL]
    cmp   r0, #0
    beq   7f
    cmp   r5, #0
    beq   7f
    ldr   r0, [r4, #VALID]
    cmp   r0, #0
    bleq  DUALKEEP
    ldr   r0, [r4, #VALID]
    cmp   r0, #0
    ldrne r0, [r4, #NEXT]
    blne  DUALSHOW
7:  bl    STREAM_REAL
6:
    bl    DOSWAP
    mov   r0, #1
    str   r0, [r4, #VALID]
    mov   r0, #0
    str   r0, [r4, #REC]
9:  pop   {r0, r4-r11, lr}
    ldr   r12, =0x0205251C
    bx    r12
@ The projections of both screens, from the game's own function (0x0202655C: r0 = object, writes PROJSRC).
@ This step's stream: only the places that hold the one of its screen are the screen's.
PROJECT:
    push  {r4-r9, lr}
    ldr   r5, =0x020C1AFC
    mrs   r8, cpsr                 @ (the VBlank work reads the object too)
    orr   r0, r8, #0x80
    msr   cpsr_c, r0
    ldr   r6, [r5, #8]
    ldrb  r7, [r5]
    mov   r0, #0
    strb  r0, [r5]
    mov   r9, #0
1:  str   r9, [r5, #8]
    mov   r0, r5
    ldr   r12, =0x0202655C
    blx   r12
    ldr   r0, =PROJSRC
    add   r1, r4, #PROJ
    add   r1, r1, r9, lsl #6
    mov   r2, #16
2:  ldr   r3, [r0], #4
    str   r3, [r1], #4
    subs  r2, r2, #1
    bne   2b
    add   r9, r9, #1
    cmp   r9, #2
    bne   1b
    str   r6, [r5, #8]
    mov   r0, r5
    ldr   r12, =0x0202655C
    blx   r12
    strb  r7, [r5]
    msr   cpsr_c, r8
    ldr   r5, [r4, #CUR]           @ keep the good places
    ldr   r7, [r5, #12]
    add   r8, r5, #STRPROJ
    mov   r9, #0
    add   r6, r4, r6, lsl #6
    add   r6, r6, #PROJ
3:  subs  r7, r7, #1
    bmi   5f
    ldr   r0, [r8], #4
    mov   r1, #60
4:  ldr   r2, [r0, r1]
    ldr   r3, [r6, r1]
    cmp   r2, r3
    bne   3b
    subs  r1, r1, #4
    bpl   4b
    add   r1, r5, #STRPROJ
    str   r0, [r1, r9, lsl #2]
    add   r9, r9, #1
    b     3b
5:  str   r9, [r5, #12]
    pop   {r4-r9, pc}

@ OTHER: what is sent now is for the screen that does not have the live 3D. FORSCREEN: for the screen r0.
OTHER:
    ldr   r0, [r4, #SCR]
    eor   r0, r0, #1
FORSCREEN:
    ldr   r1, [r4, #DUAL]
    cmp   r1, #0
    bxeq  lr
    push  {r5-r9, lr}
    str   r0, [r4, #NEXT]
    add   r5, r4, r0, lsl #6
    add   r5, r5, #PROJ
    ldr   r6, [r4, #CUR]
    bl    1f
    ldr   r6, [r4, #VALID]
    cmp   r6, #0
    popeq {r5-r9, pc}
    ldr   r6, [r4, #PREV]
    bl    1f
    pop   {r5-r9, pc}
1:  ldr   r7, [r6, #12]
    add   r6, r6, #STRPROJ
2:  subs  r7, r7, #1
    bxmi  lr
    ldr   r8, [r6], #4
    mov   r9, #60
3:  ldr   r0, [r5, r9]
    str   r0, [r8, r9]
    subs  r9, r9, #4
    bpl   3b
    b     2b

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
