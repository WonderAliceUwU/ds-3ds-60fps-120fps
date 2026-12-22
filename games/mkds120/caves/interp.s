@ What is drawn half way: every object's drawn values are replaced by the average of this step's and the last
@ step's while the picture in between is drawn, and put back after it.

@ WALK: r9 = 0 only keep this step's values, 1 keep them and put the averages, 2 put this step's back.
@ r10 = number of the step. Lists do not change between 1 and 2. Uses r0-r3, r8, r11, r12.
WALK:
    push  {r4-r7, lr}
    ldr   r5, =BUF
    ldr   r0, =0x0217AA4C         @ camera
    ldr   r0, [r0]
    ldr   r1, =D_CAM
    mov   r2, r5
    bl    OBJ
    add   r5, r5, #CAMSZ
    ldr   r0, =0x0217ACF8         @ karts
    ldr   r6, [r0]
    ldr   r0, =0x021759A0
    ldr   r0, [r0]
    ldrb  r7, [r0, #0x3D0]
    cmp   r7, #8
    movhi r7, #8
1:  subs  r7, r7, #1
    blt   2f
    mov   r0, r6
    ldr   r1, =D_DRV
    mov   r2, r5
    bl    OBJ
    add   r6, r6, #0x5A0
    add   r6, r6, #8
    add   r5, r5, #DRVSZ
    b     1b
2:  ldr   r5, =BUFMOBJ            @ course objects
    ldr   r0, =0x0217B4D0
    ldr   r0, [r0]
    cmp   r0, #0
    beq   4f
    ldr   r6, [r0]
    ldrh  r7, [r0, #4]
    cmp   r7, #MAXMOBJ
    movhi r7, #MAXMOBJ
3:  subs  r7, r7, #1
    blt   4f
    ldr   r0, [r6], #4
    ldr   r1, =D_MOBJ
    mov   r2, r5
    bl    OBJ
    add   r5, r5, #MOBJSZ
    b     3b
4:  ldr   r5, =BUFITEM            @ items: 14 sets
    ldr   r0, =0x027E00CC
    ldr   r6, [r0]
    mov   r4, #14
5:  ldr   r7, [r6, #0x10]         @ in use
    ldr   r8, [r6, #4]
    cmp   r7, #30
    movhi r7, #30
    mov   r11, r5
6:  subs  r7, r7, #1
    blt   7f
    ldr   r0, [r8], #4
    ldr   r1, =D_ITEM
    mov   r2, r11
    bl    OBJ
    add   r11, r11, #ITEMSZ
    b     6b
7:  ldr   r0, [r6, #8]            @ size of the set
    mov   r1, #ITEMSZ
    mla   r5, r0, r1, r5
    add   r6, r6, #0x44
    subs  r4, r4, #1
    bne   5b
    pop   {r4-r7, pc}

@ OBJ: r0 object, r1 its ranges (byte offset, words; the first is the position), r2 its buffer: address, step,
@ values. A new object, or one that moved more than CUT on an axis (respawn, camera cut), is drawn as it is.
OBJ:
    push  {r4-r8, r11, lr}
    cmp   r9, #2
    beq   back
    ldmia r2, {r3, r4}
    stmia r2!, {r0, r10}
    mov   r11, #0
    cmp   r9, #1
    bne   1f
    add   r4, r4, #1
    cmp   r3, r0
    cmpeq r4, r10
    moveq r11, #3                 @ values to compare with CUT, plus 1 << 31 while averaging
    orreq r11, r11, #0x80000000
1:  cmp   r11, #0
    beq   3f
    ldrh  r3, [r1]                @ test the position first
    add   r3, r0, r3
    mov   r4, #0
2:  ldr   r5, [r3, r4]
    ldr   r6, [r2, r4]
    subs  r5, r5, r6
    rsbmi r5, r5, #0
    cmp   r5, #CUT
    movhs r11, #0
    add   r4, r4, #4
    cmp   r4, #12
    blo   2b
3:  ldrh  r3, [r1], #2
    ldrh  r4, [r1], #2
    cmp   r4, #0
    popeq {r4-r8, r11, pc}
    add   r3, r0, r3
4:  ldr   r5, [r3]
    ldr   r6, [r2]
    str   r5, [r2], #4
    cmp   r11, #0
    subne r7, r5, r6
    addne r5, r6, r7, asr #1
    strne r5, [r3]
    add   r3, r3, #4
    subs  r4, r4, #1
    bne   4b
    b     3b
back:
    add   r2, r2, #8
5:  ldrh  r3, [r1], #2
    ldrh  r4, [r1], #2
    cmp   r4, #0
    popeq {r4-r8, r11, pc}
    add   r3, r0, r3
6:  ldr   r5, [r2], #4
    str   r5, [r3], #4
    subs  r4, r4, #1
    bne   6b
    b     5b

@ Values that drawing itself moves on: they go back after the picture in between, so a step still moves them once.
SAVE:
    ldr   r0, =DATA + KEEP
    ldr   r1, =KEEPL
1:  ldr   r2, [r1], #4
    cmp   r2, #0
    ldrne r3, [r2]
    strne r3, [r0], #4
    bne   1b
    ldr   r2, =0x0217AA34         @ race state: pictures drawn
    ldr   r2, [r2]
    ldr   r3, [r2, #8]
    str   r3, [r0]
    bx    lr
UNDO:
    ldr   r0, =DATA + KEEP
    ldr   r1, =KEEPL
1:  ldr   r2, [r1], #4
    cmp   r2, #0
    ldrne r3, [r0], #4
    strne r3, [r2]
    bne   1b
    ldr   r2, =0x0217AA34
    ldr   r2, [r2]
    ldr   r3, [r0]
    str   r3, [r2, #8]
    bx    lr
KEEPL:
    .word 0x0217B6DC              @ angle of the item boxes (a halfword and its neighbour)
    .word 0

D_CAM:  .hword 0x24, 3, 0x00, 9, 0x30, 12, 0x78, 4, 0x90, 6, 0, 0
D_DRV:  .hword 0x80, 9, 0xBC, 3, 0x120, 24, 0x404, 2, 0x414, 2, 0x4CC, 1, 0x4F0, 3, 0, 0
D_MOBJ: .hword 0x04, 21, 0, 0
D_ITEM: .hword 0x50, 9, 0x94, 12, 0xF0, 3, 0, 0
    .ltorg
