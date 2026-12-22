@ What is drawn half way: every object's drawn values are replaced by the average of this step's and the last
@ step's while the picture in between is drawn, and put back after it.

@ WALK: r9 = 0 only keep this step's values, 1 keep them and put the averages, 2 put this step's back.
@ r10 = number of the step. Lists do not change between 1 and 2. Uses r0-r3, r8, r11, r12.
WALK:
    push  {r4-r7, lr}
    ldr   r5, =BUF
    ldr   r0, =0x0217AA4C         @ camera
    ldr   r0, [r0]
    cmp   r9, #1
    bleq  CAMCUT
    ldr   r1, =D_CAM
    mov   r2, r5
    bl    OBJ
    cmp   r9, #1
    bleq  EYE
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
3:  subs  r7, r7, #1
    blt   4f
    ldr   r0, =BUFITEM - MOBJMAX  @ (room for the longest)
    cmp   r5, r0
    bhi   4f
    ldr   r0, [r6], #4
    ldrh  r2, [r0]                @ its type: some draw more than the common values
    ldr   r3, =TYPES
    ldr   r1, =D_MOBJ
5:  ldrh  r4, [r3], #4
    cmp   r4, #0
    beq   6f
    cmp   r4, r2
    bne   5b
    ldrh  r4, [r3, #-2]
    add   r1, r1, r4
6:  mov   r2, r5
    bl    OBJ                     @ leaves r2 after the values
    mov   r5, r2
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
    ldr   r4, =PARTSETS           @ particles: up to three sets, each a list of emitters with two lists
7:  ldr   r0, [r4], #4
    cmp   r0, #0
    popeq {r4-r7, pc}
    ldr   r0, [r0]
    cmp   r0, #0
    beq   7b
    ldr   r5, [r0, #4]
8:  cmp   r5, #0
    beq   7b
    ldr   r6, [r5, #8]
    bl    PARTS
    ldr   r6, [r5, #0x14]
    bl    PARTS
    ldr   r5, [r5]
    b     8b

@ CAMCUT: r0 camera, r5 its buffer. After a cut (another camera, a jump, or a turn of more than some 11 degrees in
@ one step; the smooth ones stay under 7) nothing is averaged (r9 = 0): karts half way in a view that is not would
@ jump for one picture. Keeps r0.
CAMCUT:
    ldmia r5, {r1, r2}
    add   r2, r2, #1
    cmp   r1, r0
    cmpeq r2, r10
    bne   3f
    add   r1, r5, #8              @ kept: position (3 words), +0x00 (9), the matrix
    add   r2, r0, #0x24
    mov   r11, #3
    mov   r12, #CUT
1:  ldr   r3, [r1], #4
    ldr   r4, [r2], #4
    subs  r3, r3, r4
    rsbmi r3, r3, #0
    cmp   r3, r12
    bhs   3f
    subs  r11, r11, #1
    bne   1b
    cmp   r12, #0x300             @ then the rotation
    bxeq  lr
    add   r1, r1, #36
    add   r2, r0, #0x30
    mov   r11, #9
    mov   r12, #0x300
    b     1b
3:  mov   r9, #0
    bx    lr

@ EYE: the averaged camera matrix gets its translation worked out again, -(eye * rotation), as the game does. The
@ averaged rotation is rounded by up to half a unit (1/8192) and the world's coordinates multiply it by a hundred
@ or more: the average of the translations knows nothing of that, and the kart, 3 units away, shook by up to 1.5 pixels.
EYE:
    push  {r5, r6, r7, lr}
    ldr   r0, =0x0217AA4C
    ldr   r0, [r0]
    add   r1, r0, #0x30           @ rotation: 9 words, then the translation
    add   r5, r0, #0x9C           @ eye
    mov   r4, #3
1:  ldmia r5, {r2, r3, r12}
    ldr   r7, [r1, #12]           @ a column of the rotation
    ldr   r8, [r1, #24]
    ldr   r6, [r1], #4
    mov   r0, #0x800
    mov   r11, #0
    smlal r0, r11, r2, r6
    smlal r0, r11, r3, r7
    smlal r0, r11, r12, r8
    mov   r0, r0, lsr #12
    orr   r0, r0, r11, lsl #20
    rsb   r0, r0, #0
    push  {r0}
    subs  r4, r4, #1
    bne   1b
    pop   {r2, r3, r12}           @ z, y, x
    str   r12, [r1, #24]
    str   r3, [r1, #28]
    str   r2, [r1, #32]
    pop   {r5, r6, r7, pc}

@ PARTS: r6 = first particle of a list. They have no fixed place in any list, so each one's buffer is found from
@ its address; when two share one, the second is drawn as it is. Buffer: address, step, age, and the values.
PARTS:
    push  {r4, r5, r7, r8, r11, lr}
    ldr   r8, =BUFPART
1:  cmp   r6, #0
    popeq {r4, r5, r7, r8, r11, pc}
    mov   r0, r6, lsr #2
    ldr   r1, =0xF0F1             @ / 17 (a particle is 0x44 bytes)
    mul   r2, r1, r0
    mov   r0, r2, lsr #20
    and   r0, r0, #NPART - 1
    mov   r1, #PARTSZ
    mla   r7, r1, r0, r8
    ldmia r7, {r0, r1, r2}        @ address, step, age
    ldrh  r3, [r6, #0x26]
    cmp   r9, #2
    beq   5f
    cmp   r1, r10                 @ another particle's in this very step?
    beq   4f
    mov   r11, #0
    cmp   r9, #1
    bne   2f
    add   r1, r1, #1
    cmp   r0, r6
    cmpeq r1, r10
    bne   2f
    add   r2, r2, #1
    cmp   r3, r2                  @ not one step older: a new one in the same memory
    moveq r11, #1
2:  str   r6, [r7]
    str   r10, [r7, #4]
    str   r3, [r7, #8]
    add   r7, r7, #12
    ldr   r1, =D_PART
3:  ldrb  r0, [r1], #1
    cmp   r0, #0
    beq   4f
    ldr   r2, [r6, r0]
    ldr   r3, [r7]
    str   r2, [r7], #4
    cmp   r11, #0
    beq   3b
    cmp   r0, #0x20               @ rotation
    subne r3, r2, r3
    subne r2, r2, r3, asr #1
    strne r2, [r6, r0]
    bne   3b
    sub   r3, r2, r3
    mov   r3, r3, lsl #16
    sub   r2, r2, r3, asr #17
    strh  r2, [r6, r0]
    b     3b
4:  ldr   r6, [r6]
    b     1b
5:  cmp   r0, r6                  @ put back
    cmpeq r1, r10
    bne   4b
    add   r7, r7, #12
    ldr   r1, =D_PART
6:  ldrb  r0, [r1], #1
    cmp   r0, #0
    beq   4b
    ldr   r2, [r7], #4
    str   r2, [r6, r0]
    b     6b

@ OBJ: r0 object, r1 its ranges (byte offset, words; the first is the position), r2 its buffer: address, step,
@ values. A count with bit 15 is one word whose low half is an angle (16 bits, a full turn);
@ with bit 14, one word that is only put back (drawing changes it). A new object, or one that moved more than CUT on an axis (respawn, camera cut), is drawn as it is.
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
    tst   r4, #0xC000
    bne   8f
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
8:  ldr   r5, [r3]
    ldr   r6, [r2]
    str   r5, [r2], #4
    cmp   r11, #0
    beq   3b
    tst   r4, #0x4000
    bne   3b
    sub   r7, r5, r6              @ the short way round, halved
    mov   r7, r7, lsl #16
    mov   r7, r7, asr #17
    sub   r7, r5, r7
    strh  r7, [r3]
    b     3b
back:
    add   r2, r2, #8
5:  ldrh  r3, [r1], #2
    ldrh  r4, [r1], #2
    cmp   r4, #0
    popeq {r4-r8, r11, pc}
    add   r3, r0, r3
    bic   r4, r4, #0xC000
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
    push  {r3, lr}
    ldr   r12, =0x020B2EC1        @ paused? (a Thumb function)
    blx   r12
    cmp   r0, #0
    ldreq r2, =0x0217B6DC         @ drawing turns the boxes 0xCA: half of it for each picture
    ldreqh r3, [r2]
    subeq r3, r3, #0x65
    streqh r3, [r2]
    pop   {r3, pc}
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
    .word 0x0217B4A4              @ polygon ids handed out in turn
    .word 0
PARTSETS:
    .word 0x0217B024, 0x0217B02C, 0x0217B01C, 0
D_PART: .byte 0x08, 0x0C, 0x10, 0x38, 0x3C, 0x40, 0x30, 0x20, 0, 0, 0, 0    @ position, origin, size, rotation

D_CAM:  .hword 0x24, 3, 0x00, 9, 0x30, 12, 0x78, 4, 0x90, 6, 0, 0
D_DRV:  .hword 0x80, 9, 0xBC, 3, 0x120, 24, 0x184, 12, 0x384, 0x4001, 0x3A4, 0x8001, 0x404, 2, 0x414, 2, 0x4CC, 1, 0x4F0, 3, 0, 0
D_MOBJ: .hword 0x04, 21, 0, 0
D_WATER: .hword 0x04, 21, 0xB0, 6, 0, 0             @ two sheets of water, each at its place
D_CAR:  .hword 0x04, 21, 0x10C, 0x8001, 0, 0        @ wheels
D_SPIN: .hword 0x04, 21, 0xA0, 0x8001, 0, 0
D_BALL: .hword 0x04, 21, 0xD4, 4, 0, 0              @ quaternion
D_HANG: .hword 0x04, 21, 0x7C, 1, 0xAC, 1, 0, 0
D_RISE: .hword 0x04, 21, 0xA4, 1, 0, 0
D_TURN: .hword 0x04, 21, 0xA4, 0x8001, 0, 0
D_LEAN: .hword 0x04, 21, 0x7C, 1, 0, 0              @ the angle is the high half: a plain word wraps right
D_FIRE: .hword 0x04, 21, 0xB4, 12, 0x204, 8, 0x344, 8, 0x484, 8, 0x5C4, 8, 0, 0     @ up to 5 bars of 2 balls
TYPES:  .hword 0x001, D_WATER - D_MOBJ, 0x003, D_WATER - D_MOBJ, 0x006, D_WATER - D_MOBJ, 0x009, D_WATER - D_MOBJ
        .hword 0x195, D_CAR - D_MOBJ, 0x19A, D_CAR - D_MOBJ, 0x19C, D_CAR - D_MOBJ, 0x1B0, D_SPIN - D_MOBJ
        .hword 0x1A5, D_BALL - D_MOBJ, 0x158, D_HANG - D_MOBJ, 0x157, D_RISE - D_MOBJ
        .hword 0x19D, D_TURN - D_MOBJ, 0x154, D_LEAN - D_MOBJ, 0x1AF, D_FIRE - D_MOBJ, 0, 0
D_ITEM: .hword 0x50, 9, 0x94, 12, 0xF0, 3, 0, 0
    .ltorg
