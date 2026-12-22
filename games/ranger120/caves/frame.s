@ The picture in between. The game's logic keeps its 60 steps a second; at 120 Hz a step lasts two VBlanks:
@
@   VBlank SV                SV+1                     SV+2
@   | logic, draw 1/2 way    | draw the real state    |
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
@ The other hooks are put in from here, when the caves are known to be in place. Three are in ITCM, where
@ Action Replay codes cannot write. The game's own instruction goes back in with nothing to do: PASS = 0.
1:  adr   r6, HOOKS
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
@ The stylus is sampled four times a picture and the game averages the last four samples. At 120 Hz these
@ cover half the time: they are replaced by every second one of the last eight, as far apart as in the original.
    sub   r1, r0, r8
    cmp   r1, #2
    blt   5f                      @ the step before was at 60
    bl    RING
    ldr   r7, [r5, #PENVB]
    mov   r1, r7
    add   r2, r5, #PEN2           @ this VBlank's two, then the one's before
    mov   r3, #4
0:  ldmia r2!, {r8, r9}
    add   r12, r0, r1, lsl #3
    stmia r12, {r8, r9}
    subs  r1, r1, #1
    addmi r1, r1, #5
    subs  r3, r3, #1
    bne   0b
    b     6f
5:  mvn   r7, #0
6:  str   r7, [r5, #PENLAST]
    mov   r0, r4
    pop   {r4-r10, lr}
    ldr   pc, =0x020014C1

HOOKS:                            @ in the order of TABLE
    .word 0x01FF838C, 0xE92D4FF0, 0x01FFEF2C, 0xE92D47F0, 0x01FF8B04, 0xE92D4030, 0x020218AC, 0xE92D4FF0
    .word 0x02055D08, 0xE92D4FF0, 0x020CD4FC, 0xE59F0004, 0x020B1118, 0xE92D4000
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
    str   r1, [r5, #PENVB]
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

WAITVB:
    ldr   r12, =0x02000305
    bx    r12

@ FRAME: instead of the main loop's `bl 0x02001494` (draws the scene). r0 = the game.
@ - Register 0x04FFFA80 (WideMelon 120) reads 2 where 120 Hz can be had. Anywhere else this only jumps to the
@   game's function, so the game is the original.
@ - Only the field, which is also where captures happen, is drawn twice; not when another scene is waiting to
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
    ldr   r1, =0x0210A859         @ the field's draw
    cmp   r0, r1
    bne   leave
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
    bne   real                    @ the logic took too long for the picture in between
    ldr   r0, [r5, #NOLD]
    cmp   r0, #0
    beq   real                    @ nothing to mix with
    mov   r0, #0
    str   r0, [r5, #GLOWAT]
    str   r0, [r5, #NSKIP]
    mov   r0, #1
    str   r0, [r5, #PASS]
    bl    CAMHALF
    mov   r0, r4
    bl    DRAW
    bl    CAMBACK
    mov   r0, #0
    str   r0, [r5, #PASS]
    ldr   r0, [r7]
    ldr   r1, [r5, #SV]
    sub   r0, r0, r1
    tst   r0, #1
    beq   2f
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
    bl    CAMKEEP
    mov   r0, r4
    bl    DRAW
    mov   r0, #0
    str   r0, [r5, #PASS]
    str   r0, [r5, #HALFDONE]
    str   r0, [r5, #CUR]
    ldr   r0, [r5, #NNEW]
    str   r0, [r5, #NOLD]
    ldr   r0, [r5, #FLIP]
    eor   r0, r0, #1
    str   r0, [r5, #FLIP]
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
    mov   r0, r4
    pop   {r4-r10, lr}
DRAW:
    ldr   pc, =0x02001495
    .ltorg
