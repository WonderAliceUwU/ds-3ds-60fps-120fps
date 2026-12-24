@ The picture in between. The game's logic keeps its 60 steps a second; at 120 Hz a step lasts two VBlanks:
@
@   VBlank SV                SV+1                     SV+2
@   | wait, logic, draw 1/2  | draw the real state    |
@   |                        | shows: 1/2 way         | shows: the real state (when the original shows it)
@
@ The way in, always at the same addresses: the stub reads the first two and the hooks branch to the others. A
@ savestate holds the hooks it was made with.
TABLE:
    .word STEP, FRAME
    b     OBJ
    b     BILL
    b     ADVANCE
    b     LINE
    b     BGANIM
    b     PEN
    b     VBL
    b     OAMB
    b     EXEC
    b     TAIL
    b     WAVE
    b     PART

@ STEP: instead of the main loop's `bl 0x020014C0` (reads buttons and stylus, runs the logic). r0 = the game.
STEP:
    push  {r4-r10, lr}
    mov   r4, r0
    ldr   r5, =DATA
    ldr   r1, =MAGICV
    ldr   r0, [r5, #MAGIC]
    cmp   r0, r1
    beq   1f
    mov   r0, #0                  @ first time, or a savestate of another version
    mov   r2, #MAGIC
0:  str   r0, [r5, r2]
    add   r2, r2, #4
    cmp   r2, #HDREND
    blo   0b
    str   r1, [r5, #MAGIC]
    ldr   r1, =FLAT
    str   r0, [r1]
    ldr   r2, =FLAT + FLATSIZE
    str   r0, [r2]
@ The other hooks are put in from here, when the caves are known to be in place. Three are in ITCM, where
@ Action Replay codes cannot write. The game's own instruction goes back in with nothing to do: PASS = 0.
1:  str   r4, [r5, #GAMEP]
    adr   r6, HOOKS
    adr   r2, TABLE + 8
2:  ldmia r6!, {r0, r1}           @ address, the game's instruction
    cmp   r0, #0
    beq   3f
    ldr   r3, [r0]
    cmp   r3, r1
    bne   7f
    sub   r1, r2, r0
    sub   r1, r1, #8
    mov   r1, r1, lsl #6
    mov   r1, r1, lsr #8
    orr   r1, r1, #0xEA000000     @ b
    str   r1, [r0]
7:  add   r2, r2, #4
    b     2b
3:  add   r7, r5, #VB
    ldr   r0, [r5, #HZ]
    cmp   r0, #0
    beq   5f
@ A step that took too long ends on the grid of 60 pictures a second, as in the original.
    ldr   r0, [r7]
    ldr   r8, [r5, #SV]
    sub   r1, r0, r8
    tst   r1, #1
    beq   4f
    bl    WAITVB
    ldr   r0, [r7]
4:  str   r0, [r5, #SV]
    sub   r1, r0, r8
    cmp   r1, #2
    blt   5f                      @ the step before was at 60
    bl    LATER
    cmp   r0, #0
    bne   8f
    ldr   r0, [r5, #SV]
@ The stylus is sampled four times a picture and the game averages the last four samples. At 120 Hz these
@ cover half the time: they are replaced by every second one of the last eight, as far apart as in the original.
    bl    RING
    ldr   r7, [r5, #PENVB]
    mov   r1, r7
    add   r2, r5, #PEN2           @ this VBlank's two, then the one's before
    b     9f
8:  bl    RING                    @ the step waited: the sample that has just come, and the one of two before...
    ldr   r7, [r5, #PENVB]
    add   r7, r7, #2
    cmp   r7, #5
    subhs r7, r7, #5
    add   r1, r0, r7, lsl #3
    ldmia r1, {r2, r3}
    add   r1, r5, #PEN3
    stmia r1, {r2, r3}
    mov   r2, r1
    mov   r1, r7
9:  mov   r3, #4
0:  ldmia r2!, {r8, r9}
    add   r12, r0, r1, lsl #3
    stmia r12, {r8, r9}
    subs  r1, r1, #1
    addmi r1, r1, #5
    subs  r3, r3, #1
    bne   0b
    b     6f
5:  mov   r7, #0
    str   r7, [r5, #LATE]
    mvn   r7, #0
6:  str   r7, [r5, #PENLAST]
    mov   r0, r4
    pop   {r4-r10, lr}
    ldr   pc, =0x020014C1

@ The logic and the picture in between usually need less than half of the time up to the next VBlank. So the step
@ waits for the first stylus sample of the next picture (line 2) and reads buttons and stylus then: what it draws is
@ shown at the same time as without waiting, and comes from an input one picture (8.3 ms) newer.
@ Not when the last steps were too slow (HOLD, set by FRAME) or the stylus is not being sampled. Returns r0 = LATE.
LATER:
    push  {r4, r6-r8, lr}
    mov   r4, #0
    ldr   r6, [r5, #LATE]
    str   r4, [r5, #LATE]
    mov   r0, #192
    str   r0, [r5, #VSTART]
    ldrh  r0, [r5, #PEN3 + 12]
    ldr   r7, [r5, #PENUP]
    cmp   r0, #0
    add   r7, r7, #1              @ steps with the stylus up
    movne r7, #0
    str   r7, [r5, #PENUP]
    ldr   r0, [r5, #HOLD]
    subs  r0, r0, #1
    strpl r0, [r5, #HOLD]
    movpl r1, #0
    movmi r1, #1                  @ with the stylus up: wait, unless the steps are slow
    cmp   r7, #4                  @ a step in which this changes is a picture longer or shorter: not in a stroke, nor
    movlo r1, r6                  @ while the logic can still be using the end of one
    ldr   r0, [r5, #KIND]
    cmp   r0, #1                  @ only in the field and its menus: other scenes write fades straight to the
    movne r1, #0                  @ registers, which would show in the middle of a picture
    cmp   r1, #0
    beq   3f
    ldr   r0, [r5, #PENON]
    cmp   r0, #0
    beq   3f
    ldr   r6, =0x04000006
    ldr   r7, =0x020F8954
    ldr   r8, [r5, #PENVB]
1:  mrs   r3, cpsr
    orr   r1, r3, #0x80
    msr   cpsr_c, r1              @ no interrupt between the question and the halt; it still ends the halt
    ldrh  r0, [r6]
    cmp   r0, #40
    blo   2f
    cmp   r0, #192
    blo   4f                      @ late already: no more waiting
    b     5f
2:  ldrh  r1, [r7]
    subs  r1, r1, r8
    addmi r1, r1, #5
    cmp   r1, #2
    bhs   4f
5:  mov   r0, #0
    mcr   p15, 0, r0, c7, c0, 4   @ halt until an interrupt, as the game does while it waits
    msr   cpsr_c, r3
    b     1b
4:  msr   cpsr_c, r3
    str   r0, [r5, #VSTART]
    mov   r4, #1
    str   r4, [r5, #LATE]
3:  mov   r0, r4
    pop   {r4, r6-r8, pc}

HOOKS:                            @ in the order of TABLE
    .word 0x01FF838C, 0xE92D4FF0, 0x01FFEF2C, 0xE92D47F0, 0x01FF8B04, 0xE92D4030, 0x020218AC, 0xE92D4FF0
    .word 0x02055D08, 0xE92D4FF0, 0x020CD4FC, 0xE59F0004, 0x020B1118, 0xE92D4000
    .word 0x020292A0, 0xE92D4070, 0x020B6780, 0xE92D4000, 0x020B1174, 0xE12FFF1E, 0x01FFEC6C, 0xE92D4000, 0x02026978, 0xE1D0E0F8
    .word 0

@ PEN: hook at 0x020CD4FC, which entry of the ring of stylus samples is the last. When STEP has set the ring, it is
@ the one it saw, even if another sample arrives before the game reads them.
PEN:
    ldr   r0, =DATA
    ldr   r0, [r0, #PENLAST]
    cmp   r0, #0
    bxge  lr
    ldr   r0, =0x020F8954
    ldrh  r0, [r0]
    bx    lr

@ VBL: hook at 0x020B1118, the game's VBlank interrupt. Counts them (the count at 0x027FFC3C is the ARM7's and may
@ come late) and at 120 Hz keeps the last stylus sample but one and the one two before it.
VBL:
    push  {r4-r9, lr}
    ldr   r5, =DATA
    ldr   r1, [r5, #VB]
    add   r1, r1, #1
    str   r1, [r5, #VB]
    ldr   r1, [r5, #HZ]
    cmp   r1, #0
    beq   1f
    bl    RING
    ldr   r1, =0x020F8954
    ldrh  r1, [r1]
    ldr   r2, [r5, #PENVB]
    str   r1, [r5, #PENVB]
    subs  r2, r2, r1
    str   r2, [r5, #PENON]        @ not 0: samples are coming
    add   r4, r5, #PEN3 + 8       @ for a step that waits: the last one, the one two before, and the last one before
    ldmia r4, {r6, r7}
    str   r6, [r4, #16]
    str   r7, [r4, #20]
    add   r3, r0, r1, lsl #3
    ldmia r3, {r6, r7}
    subs  r2, r1, #2
    addmi r2, r2, #5
    add   r3, r0, r2, lsl #3
    ldmia r3, {r8, r9}
    stmia r4, {r6-r9}
    subs  r2, r1, #1
    addmi r2, r2, #5
    subs  r3, r1, #3
    addmi r3, r3, #5
    add   r2, r0, r2, lsl #3
    add   r3, r0, r3, lsl #3
    add   r4, r5, #PEN2
    ldmia r4, {r6-r9}
    add   r4, r4, #16
    stmia r4, {r6-r9}
    ldmia r2, {r6, r7}
    ldmia r3, {r8, r9}
    sub   r4, r4, #16
    stmia r4, {r6-r9}
1:  pop   {r4-r9, lr}
    push  {lr}
    ldr   pc, =0x020B111C

@ r0 = the ring of stylus samples: 5 entries of 8 bytes (x, y, touched, invalid).
RING:
    ldr   r0, =0x020F1874
    ldr   r0, [r0]
    add   r0, r0, #0x20
    bx    lr

@ How many lines the step took, to know whether the next one can wait.
LINES:
    ldr   r0, =0x04000006
    ldrh  r0, [r0]
    ldr   r1, [r5, #VSTART]
    subs  r0, r0, r1
    addmi r0, r0, #256
    addmi r0, r0, #7
    cmp   r0, #150
    movhi r0, #60
    strhi r0, [r5, #HOLD]
    bx    lr

@ The scenes by their draw. 1 = the field, 2 = others with things to mix in 3D, -1 = stays at 60. Not here = 0.
SCENES:
    .word 0x0210A859, 1
    .word 0x020FC335, 2           @ title
    .word 0x020FA3A1, 3           @ what is shown before the title, if its overlay is the one there
    .word 0x021030FD, -1          @ wireless
    .word 0x020FA9E0, -1          @ credits: names one pixel a step, in sprites put by DMA over the game's list
    .word 0, 0

WAITVB:
    ldr   r12, =0x02000305
    bx    r12

@ FRAME: instead of the main loop's `bl 0x02001494` (draws the scene). r0 = the game.
@ - Register 0x04FFFA80 (WideMelon 120) reads 2 where 120 Hz can be had. Anywhere else this only jumps to the
@   game's function, so the game is the original.
@ - Scenes with something to mix in 3D (SCENES) are drawn twice, the rest once. Not when another scene is waiting to
@   start or L+R+START+SELECT (reset) is held.
FRAME:
    push  {r4-r10, lr}
    mov   r4, r0
    ldr   r5, =DATA
    ldr   r6, =0x04FFFA80
    add   r7, r5, #VB
    ldr   r0, [r6]
    cmp   r0, #2
    bne   plain
    ldr   r0, [r4, #0x130]
    cmp   r0, #0
    beq   leave
    ldr   r0, [r0]
    ldr   r0, [r0, #0x1DC]
    adr   r2, SCENES
1:  ldr   r1, [r2], #8
    cmp   r1, #0
    beq   2f
    cmp   r1, r0
    bne   1b
    ldr   r1, [r2, #-4]
    cmp   r1, #3                  @ several scenes have their drawing at this address, each in its overlay
    bne   2f
    ldr   r0, =0x020FA3A0
    ldr   r0, [r0]
    ldr   r12, =0x4B016B40
    cmp   r0, r12
    moveq r1, #2
    movne r1, #0
2:  ldr   r0, [r5, #KIND]
    str   r1, [r5, #KIND]
    cmp   r1, #-1
    beq   leave
    cmp   r1, r0
    movne r0, #0                  @ another scene: nothing to mix with
    strne r0, [r5, #NOLD]
    strne r0, [r5, #CAMOK]
    strne r0, [r5, #LINEOK]
    cmp   r1, #2
    bleq  TITLEIN
    ldr   r0, =0x020F18C8         @ scene manager: the scene to start
    ldr   r0, [r0]
    ldr   r0, [r0, #0x6C]
    cmp   r0, #0
    bne   leave
    ldr   r0, =0x04000130
    ldrh  r0, [r0]
    mvn   r0, r0
    and   r0, r0, #0x30C
    cmp   r0, #0x30C
    beq   reset
    mov   r0, #2
    str   r0, [r6]
    ldr   r0, [r5, #HZ]
    cmp   r0, #0
    bne   1f
    mov   r0, #1                  @ first step: the display changes at the next VBlank
    str   r0, [r5, #HZ]
    ldr   r0, [r7]
    add   r0, r0, #1
    str   r0, [r5, #SV]
    b     real
1:  ldr   r0, [r7]
    ldr   r1, [r5, #SV]
    sub   r0, r0, r1
    tst   r0, #1
    movne r0, #60
    strne r0, [r5, #HOLD]
    bne   real                    @ the logic took too long for the picture in between
    ldr   r1, [r5, #KIND]
    cmp   r1, #0
    bne   3f
    bl    LINES                   @ the 2D is all there is to mix: this scene is drawn once, for the second picture
    bl    WAITVB
    b     real
3:  ldr   r0, [r5, #NOLD]
    cmp   r0, #0
    beq   real                    @ nothing to mix with
    mov   r0, #0
    str   r0, [r5, #QORD]
    str   r0, [r5, #GLOWAT]
    str   r0, [r5, #NSKIP]
    mov   r0, #1
    str   r0, [r5, #PASS]
    ldr   r1, [r5, #KIND]
    cmp   r1, #1
    bleq  CAMHALF
    mov   r0, r4
    bl    DRAW
    ldr   r1, [r5, #KIND]
    cmp   r1, #1
    bleq  CAMBACK
    mov   r0, #0
    str   r0, [r5, #PASS]
    bl    LINES
    ldr   r1, =0x04000600         @ the drawing goes through a queue: until it is through, or it is too late
0:  ldr   r0, [r1]
    tst   r0, #0x08000000
    beq   0f
    ldr   r0, [r7]
    ldr   r2, [r5, #SV]
    sub   r0, r0, r2
    tst   r0, #1
    beq   0b
0:
    ldr   r0, [r7]
    ldr   r1, [r5, #SV]
    sub   r0, r0, r1
    tst   r0, #1
    beq   2f
    mov   r0, #60
    str   r0, [r5, #HOLD]
    mov   r0, #0                  @ too long: this picture takes the place of the real one
    str   r0, [r5, #NOLD]
    str   r0, [r5, #CAMOK]
    ldr   r0, [r5, #GLOWAT]
    cmp   r0, #0
    ldrne r1, [r5, #GLOWNEW]
    strne r1, [r0, #0xB4]
    pop   {r4-r10, lr}
    b     BGLATE
2:  add   r0, r4, #0x14000        @ swap, as the main loop does
    ldr   r1, [r0, #0x6E4]
    ldr   r0, [r0, #0x6E8]
    orr   r1, r1, r0, lsl #1
    ldr   r0, =0x04000540
    str   r1, [r0]
    bl    WAITVB
    mov   r0, #1
    str   r0, [r5, #HALFDONE]
    ldr   r12, =0x020C3CA8        @ G3X_Reset, as at the start of a turn
    blx   r12
real:                             @ the real picture; what it draws is kept for the next one in between
    mov   r0, #2
    str   r0, [r5, #PASS]
    mov   r0, #0
    str   r0, [r5, #NNEW]
    str   r0, [r5, #LINEOK]
    str   r0, [r5, #QORD]
    ldr   r1, [r5, #KIND]
    cmp   r1, #1
    bleq  CAMKEEP
    mov   r0, r4
    bl    DRAW
    mov   r0, #0
    str   r0, [r5, #PASS]
    str   r0, [r5, #HALFDONE]
    str   r0, [r5, #CUR]
    ldr   r0, [r5, #NNEW]
    ldr   r1, [r5, #KIND]
    cmp   r1, #2
    moveq r0, #1
    str   r0, [r5, #NOLD]
    pop   {r4-r10, pc}

leave:                            @ back to 60 Hz, once this step has lasted as long as in the original
    ldr   r0, [r5, #HZ]
    cmp   r0, #0
    beq   plain
    ldr   r0, [r7]
    ldr   r1, [r5, #SV]
    sub   r0, r0, r1
    tst   r0, #1
    bleq  WAITVB
reset:
    mov   r0, #1
    str   r0, [r6]
plain:
    mov   r0, #0
    str   r0, [r5, #HZ]
    str   r0, [r5, #NOLD]
    str   r0, [r5, #CAMOK]
    str   r0, [r5, #LINEOK]
    ldr   r1, =FLAT
    str   r0, [r1]
    ldr   r1, =FLAT + FLATSIZE
    str   r0, [r1]
    mov   r0, r4
    pop   {r4-r10, lr}
DRAW:
    ldr   pc, =0x02001495
    .ltorg
