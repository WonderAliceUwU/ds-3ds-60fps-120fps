@ SNAP walks the scene as the game's drawing does and writes down each object that is drawn (CUR). Each one found also in
@ the last step's list (PREV) gets the place half way; RESTORE puts the real ones back.
@ A record: object, kind << 16 | bytes of the record, then the fields. Kinds: 0 camera, 1 model, 2 sprite, 3 background,
@ 4 particles, 5 triangles drawn directly.

@ r0 = 1: go half way. Out: r0 = 0 if there must be no picture in between (camera cut, first step).
@ r4 record being written, r5 DATA, r6 last step's record or 0, r7 object, r8 scene, r9 list node, r10 where to look next
@ in PREV, r11 number of objects left; [sp] list end, [sp, #4] next object's address
SNAP:
    push  {r4-r11, lr}
    sub   sp, sp, #16
    ldr   r5, =DATA
    str   r0, [r5, #GO]
    ldr   r1, [r5, #WHICH]         @ the two lists change places
    eor   r1, r1, #1
    str   r1, [r5, #WHICH]
    ldr   r4, =LISTA
    ldr   r10, =LISTB
    cmp   r1, #0
    movne r2, r4
    movne r4, r10
    movne r10, r2
    str   r4, [r5, #CUR]
    str   r10, [r5, #PREV]
    ldr   r0, [r5, #CURN]
    str   r0, [r5, #PREVN]
    cmp   r0, #0
    streq r0, [r5, #GO]            @ no last step
    add   r0, r0, r10
    str   r0, [r5, #PREVEND]
    ldr   r0, =0x020FF554
    ldr   r0, [r0]
    cmp   r0, #0
    beq   90f
    ldr   r9, [r0, #8]
    add   r0, r0, #4
    str   r0, [sp]
1:  ldr   r0, [sp]
    cmp   r9, r0
    beq   80f
    ldr   r8, [r9, #8]
    ldrb  r0, [r8, #0xC]
    cmp   r0, #0
    beq   70f
    ldr   r7, [r8, #0x20]
    cmp   r7, #0
    beq   2f
    mov   r0, #0
    bl    CAMERA
2:  ldr   r11, [r8, #0x28]
    ldr   r0, [r8, #0x24]
    str   r0, [sp, #4]
    cmp   r11, #0
    beq   70f
3:  ldr   r1, [sp, #4]
    ldr   r7, [r1], #4
    str   r1, [sp, #4]
    cmp   r7, #0
    beq   4f
    ldrb  r0, [r7, #0x14]
    cmp   r0, #0
    beq   4f
    ldr   r0, [r5, #CUR]           @ full: the rest stays where it is
    add   r0, r0, #LISTSIZE
    sub   r0, r0, r4
    cmp   r0, #0x600
    blt   4f
    ldr   r0, [r7, #8]
    cmp   r0, #1
    bleq  MODEL
    beq   4f
    cmp   r0, #2
    bleq  SPRITE
    beq   4f
    cmp   r0, #3
    bleq  LAYER
    beq   4f
    cmp   r0, #4
    bleq  PARTS
4:  subs  r11, r11, #1
    bne   3b
70: ldr   r9, [r9, #4]
    b     1b
80: ldr   r7, =0x020FF568          @ triangles drawn directly (trails)
    ldr   r7, [r7]
    cmp   r7, #0
    blne  TRIS
90: ldr   r0, [r5, #CUR]
    sub   r0, r4, r0
    str   r0, [r5, #CURN]
    ldr   r0, [r5, #GO]
    add   sp, sp, #16
    pop   {r4-r11, pc}

@ FIND: r7 = object, r0 = kind. Writes the head of the record; r6 = the last step's record of the same object and kind, or 0.
@ Called with r4 at the new record; SIZE must be filled in by the caller through DONE. Uses r0-r3.
FIND:
    str   r7, [r4]
    str   r0, [r4, #4]
    ldr   r1, [r5, #PREVEND]
    mov   r6, r10
    mov   r2, #0
1:  cmp   r6, r1
    bcs   3f
    ldr   r3, [r6]
    cmp   r3, r7
    beq   4f
    ldr   r3, [r6, #4]
    mov   r3, r3, lsl #16
    add   r6, r6, r3, lsr #16
    b     1b
3:  cmp   r2, #0                   @ from the start, once
    bne   5f
    mov   r2, #1
    mov   r1, r10
    ldr   r6, [r5, #PREV]
    b     1b
4:  ldr   r3, [r6, #4]
    mov   r1, r3, lsl #16
    add   r10, r6, r1, lsr #16
    cmp   r0, r3, lsr #16
    bne   5f
    ldr   r3, [r5, #GO]
    cmp   r3, #0
    bxne  lr
5:  mov   r6, #0
    bx    lr

@ DONE: r1 = end of the record, r0 = kind. Closes it.
DONE:
    sub   r2, r1, r4
    orr   r2, r2, r0, lsl #16
    str   r2, [r4, #4]
    mov   r4, r1
    bx    lr

@ AVG d, a, b: d = the middle, rounded down
    .macro AVG d, a, b
    add   \d, \a, \b
    mov   \d, \d, asr #1
    .endm

@ NEAR3: r0, r1 = two triples; r2 = limit. Out: carry clear if every number moved less than the limit. Uses r3, r12.
NEAR3:
    push  {r4, r5}
    mov   r5, #3
1:  ldr   r3, [r0], #4
    ldr   r4, [r1], #4
    subs  r3, r3, r4
    rsbmi r3, r3, #0
    cmp   r3, r2
    bcs   2f
    subs  r5, r5, #1
    bne   1b
    cmn   r5, #0                   @ carry clear
2:  pop   {r4, r5}
    bx    lr

@ Camera: +0x38 up, +0x44 direction, +0x50 place, +0x60 and +0x64 sine and cosine of the field of view.
CAMERA:
    push  {r8, r9, r11, lr}
    bl    FIND
    add   r0, r7, #0x38
    add   r12, r4, #8
    ldmia r0!, {r1, r2, r3, r8, r9, r11}
    stmia r12!, {r1, r2, r3, r8, r9, r11}
    ldmia r0, {r1, r2, r3}
    stmia r12!, {r1, r2, r3}
    ldr   r1, [r7, #0x60]
    ldr   r2, [r7, #0x64]
    stmia r12!, {r1, r2}
    cmp   r6, #0
    streq r6, [r5, #GO]            @ a new camera: no picture in between
    beq   9f
    add   r0, r4, #32              @ a jump or a turn of more than 25 degrees: a cut
    add   r1, r6, #32
    mov   r2, #CUTMOVE
    bl    NEAR3
    bcs   8f
    add   r0, r4, #20
    add   r1, r6, #20
    ldr   r2, =CUTTURN
    bl    NEAR3
    bcs   8f
    add   r8, r7, #0x38
    add   r0, r6, #8
    add   r1, r4, #8
    mov   r9, #11
1:  ldr   r2, [r0], #4
    ldr   r3, [r1], #4
    AVG   r2, r2, r3
    str   r2, [r8], #4
    cmp   r9, #3
    addeq r8, r8, #4               @ (+0x5C is not one of them)
    subs  r9, r9, #1
    bne   1b
    b     9f
8:  mov   r0, #0
    str   r0, [r5, #GO]
9:  add   r1, r4, #52
    mov   r0, #0
    bl    DONE
    pop   {r8, r9, r11, pc}

@ Model: +0x1C turn (3x3), +0x40 place, +0x4C size, +0x58 animations, +0x5C texture frame. Record: +8 model, +12 turn,
@ +48 place, +60 size, +72 animations, +76 how many, then for each: name, weight, frame, flags.
@ Returns with Z set (as all of these do: the caller goes on to the next object).
MODEL:
    push  {r8, r9, r10, r11, lr}
    bl    FIND
    str   r10, [r5, #LOOK]
    ldr   r0, [r7, #0x18]
    str   r0, [r4, #8]
    add   r0, r7, #0x1C
    add   r12, r4, #12
    mov   r9, #15
1:  ldr   r1, [r0], #4
    str   r1, [r12], #4
    subs  r9, r9, #1
    bne   1b
    ldr   r8, [r7, #0x58]          @ the animations
    str   r8, [r12], #4
    cmp   r8, #0
    ldrne r9, [r8, #0x10]
    moveq r9, #0
    cmp   r9, #48
    movhi r9, #0
    str   r9, [r12], #4
    cmp   r9, #0
    beq   3f
    ldr   r8, [r8, #0xC]
2:  ldr   r2, [r8], #4
    ldr   r0, [r2, #8]
    ldr   r1, [r2, #0xC]
    ldr   r3, [r2, #0x10]
    ldr   r2, [r2, #0x1C]
    stmia r12!, {r0, r1, r3}
    str   r2, [r12], #4
    subs  r9, r9, #1
    bne   2b
3:  str   r12, [r5, #END]
    cmp   r6, #0
    beq   9f
    ldr   r0, [r6, #8]
    ldr   r1, [r4, #8]
    cmp   r0, r1
    bne   9f
    add   r0, r4, #48              @ a jump
    add   r1, r6, #48
    mov   r2, #JUMP3D
    bl    NEAR3
    bcs   9f
    bl    TURN
    add   r8, r7, #0x40
    add   r0, r6, #48
    add   r1, r4, #48
    mov   r9, #6
4:  ldr   r2, [r0], #4
    ldr   r3, [r1], #4
    AVG   r2, r2, r3
    str   r2, [r8], #4
    subs  r9, r9, #1
    bne   4b
    ldmia r0, {r2, r3}             @ the same animations?
    ldmia r1, {r8, r9}
    cmp   r9, #0
    beq   9f
    cmp   r2, r8
    cmpeq r3, r9
    bne   9f
    add   r0, r0, #8
    add   r1, r1, #8
    ldr   r8, [r8, #0xC]
5:  ldr   r10, [r8], #4            @ r10 = one of them
    ldr   r2, [r0]
    ldr   r3, [r1]
    cmp   r2, r3
    bne   6f
    ldr   r2, [r0, #4]
    ldr   r3, [r1, #4]
    AVG   r2, r2, r3
    str   r2, [r10, #0xC]
    ldr   r2, [r0, #8]
    ldr   r3, [r1, #8]
    ldr   r11, [r10, #0x14]        @ its length: it may have started again
    sub   r12, r3, r2
    cmp   r12, r11, asr #1
    subgt r12, r12, r11
    cmn   r12, r11, asr #1
    addlt r12, r12, r11
    add   r2, r12, #0x4000
    cmp   r2, #0x8000
    bcs   6f                       @ a jump
    movs  r12, r12, asr #1
    beq   6f
    subs  r3, r3, r12
    addmi r3, r3, r11
    str   r3, [r10, #0x10]
    mov   r2, #1                   @ (between two frames)
    strb  r2, [r10, #0x1D]
6:  add   r0, r0, #16
    add   r1, r1, #16
    subs  r9, r9, #1
    bne   5b
9:  ldr   r1, [r5, #END]
    mov   r0, #1
    bl    DONE
    ldr   r10, [r5, #LOOK]
    cmp   r0, r0
    pop   {r8, r9, r10, r11, lr}
    ldr   r10, [r5, #LOOK]
    bx    lr

@ TURN: the turn half way in the object. The average of two turns is a bit smaller than a turn: over 15 degrees each
@ axis gets its length back; over 90 it is a jump. r7 object, r4 and r6 records.
TURN:
    push  {r8, r9, r10, r11, lr}
    add   r8, r4, #12
    add   r9, r6, #12
    add   r10, r7, #0x1C
    mov   r11, #3
1:  bl    DOT
    cmp   r0, #0x400
    blt   9f                       @ this axis turned too much: nothing goes half way
    add   r8, r8, #12
    add   r9, r9, #12
    subs  r11, r11, #1
    bne   1b
    sub   r8, r8, #36
    sub   r9, r9, #36
    mov   r11, #3
2:  ldmia r8, {r0, r1, r2}
    ldmia r9, {r3, r12, lr}
    AVG   r0, r3, r0
    AVG   r1, r12, r1
    AVG   r2, lr, r2
    stmia r10, {r0, r1, r2}
    bl    DOT
    ldr   r1, =0xF74
    cmp   r0, r1
    bge   3f
    mov   r0, r10
    mov   r1, r10
    ldr   r12, =0x020048E8
    blx   r12
3:  add   r8, r8, #12
    add   r9, r9, #12
    add   r10, r10, #12
    subs  r11, r11, #1
    bne   2b
9:  pop   {r8, r9, r10, r11, pc}

@ r0 = [r8] . [r9]
DOT:
    push  {r4, r5, r6, r7}
    ldmia r8, {r1, r2, r3}
    ldmia r9, {r4, r5, r6}
    smull r0, r7, r1, r4
    smlal r0, r7, r2, r5
    smlal r0, r7, r3, r6
    mov   r0, r0, lsr #12
    orr   r0, r0, r7, lsl #20
    pop   {r4, r5, r6, r7}
    bx    lr

@ Sprite: +0x50 turn, +0x5C and +0x60 size, +0x6C and +0x70 place, +0x94 and +0x98 corner. Record: +8 turn, +12 size,
@ +20 place, +28 corner, then what its animation adds (many menus slide this way; it is in the sprite's view, +0x10):
@ +36 animation or 0, +40 size, +48 place (two halfwords), +52 turn and flags (view +0x7C, +0xA0, +0xA8, +0xAC).
@ Places in between are rounded up: the backgrounds round down (see LAYER).
SPRITE:
    push  {lr}
    bl    FIND
    ldr   r0, [r7, #0x50]
    ldr   r1, [r7, #0x5C]
    ldr   r2, [r7, #0x60]
    ldr   r3, [r7, #0x6C]
    ldr   r12, [r7, #0x70]
    add   lr, r4, #8
    stmia lr!, {r0, r1, r2, r3, r12}
    ldr   r0, [r7, #0x94]
    ldr   r1, [r7, #0x98]
    stmia lr!, {r0, r1}
    push  {r3, r12, lr}
    bl    SPRITEANIM
    pop   {r3, r12, lr}
    cmp   r6, #0
    beq   9f
    ldr   r0, [r6, #20]
    sub   r1, r3, r0
    add   r2, r1, #JUMP2D
    cmp   r2, #JUMP2D*2
    bcs   9f
    ldr   r2, [r6, #24]
    sub   r2, r12, r2
    add   r0, r2, #JUMP2D
    cmp   r0, #JUMP2D*2
    bcs   9f
    orr   r0, r3, r1               @ from a whole pixel to another: a whole one too (the game has two ways to draw a sprite
    sub   r3, r3, r1, asr #1       @ and they do not round alike)
    movs  r0, r0, lsl #20
    addeq r3, r3, #0x800
    moveq r3, r3, lsr #12
    moveq r3, r3, lsl #12
    orr   r0, r12, r2
    sub   r12, r12, r2, asr #1
    movs  r0, r0, lsl #20
    addeq r12, r12, #0x800
    moveq r12, r12, lsr #12
    moveq r12, r12, lsl #12
    str   r3, [r7, #0x6C]
    str   r12, [r7, #0x70]
    ldr   r0, [r6, #8]             @ the turn: 16 bits
    ldr   r1, [r4, #8]
    sub   r2, r1, r0
    mov   r2, r2, lsl #16
    mov   r2, r2, asr #17
    cmp   r2, #0
    subne r1, r1, r2
    movne r1, r1, lsl #16
    movne r1, r1, lsr #16
    strne r1, [r7, #0x50]
    ldr   r0, [r6, #12]
    ldr   r1, [r4, #12]
    AVG   r0, r0, r1
    str   r0, [r7, #0x5C]
    ldr   r0, [r6, #16]
    ldr   r1, [r4, #16]
    AVG   r0, r0, r1
    str   r0, [r7, #0x60]
9:  add   r1, r4, #56
    mov   r0, #2
    bl    DONE
    cmp   r0, r0
    pop   {pc}

@ The animation's part. Not if the image changes in this step: drawing sets it up then. Uses r0-r3, r12.
SPRITEANIM:
    push  {r8, r9, lr}
    mov   r0, #0
    str   r0, [r4, #36]
    ldr   r8, [r7, #0x10]
    cmp   r8, #0
    beq   9f
    ldr   r0, [r7, #0x40]
    ldr   r1, [r7, #0x44]
    cmp   r0, r1
    bne   9f
    ldr   r0, [r8, #0x9C]          @ it has one of its own
    cmp   r0, #1
    bne   9f
    ldr   r9, [r8, #0x7C]
    add   r0, r8, #0xA0
    ldmia r0, {r0, r1, r2, r3}
    add   r12, r4, #36
    str   r9, [r12], #4
    stmia r12, {r0, r1, r2, r3}
    cmp   r6, #0
    beq   9f
    ldr   r12, [r6, #36]
    cmp   r9, #0
    cmpne r12, r9
    bne   9f
    ldr   r12, [r6, #48]           @ how far across and down
    mov   r0, r2, lsl #16
    sub   r0, r0, r12, lsl #16
    mov   r0, r0, asr #16
    mov   r1, r2, asr #16
    sub   r1, r1, r12, asr #16
    add   r3, r0, #64
    cmp   r3, #128
    addcc r3, r1, #64
    cmpcc r3, #128
    bcs   9f                       @ it starts again
    mov   r3, r2, asr #16
    sub   r3, r3, r1, asr #1
    sub   r2, r2, r0, asr #1
    strh  r2, [r8, #0xA8]
    strh  r3, [r8, #0xAA]
    ldr   r0, [r6, #40]
    ldr   r1, [r4, #40]
    AVG   r0, r0, r1
    str   r0, [r8, #0xA0]
    ldr   r0, [r6, #44]
    ldr   r1, [r4, #44]
    AVG   r0, r0, r1
    str   r0, [r8, #0xA4]
    ldr   r0, [r6, #52]
    ldr   r1, [r4, #52]
    sub   r0, r1, r0
    mov   r0, r0, lsl #16
    sub   r1, r1, r0, asr #17
    strh  r1, [r8, #0xAC]
9:  pop   {r8, r9, pc}

@ Background: +0x18 and +0x1C place (the function that draws it rounds down).
LAYER:
    push  {lr}
    bl    FIND
    ldr   r0, [r7, #0x18]
    ldr   r1, [r7, #0x1C]
    str   r0, [r4, #8]
    str   r1, [r4, #12]
    cmp   r6, #0
    beq   9f
    ldr   r2, [r6, #8]
    ldr   r3, [r6, #12]
    sub   r2, r0, r2
    sub   r3, r1, r3
    add   r12, r2, #JUMP2D
    cmp   r12, #JUMP2D*2
    addcc r12, r3, #JUMP2D
    cmpcc r12, #JUMP2D*2
    bcs   9f
    add   r2, r2, #1               @ (this one rounds down, the sprites up)
    add   r3, r3, #1
    sub   r0, r0, r2, asr #1
    sub   r1, r1, r3, asr #1
    str   r0, [r7, #0x18]
    str   r1, [r7, #0x1C]
9:  add   r1, r4, #16
    mov   r0, #3
    bl    DONE
    cmp   r0, r0
    pop   {pc}

@ Particles: +0x1C their array ([+8] address, [+0xC] how many, 0x34 bytes each), +0x20 place, +0x2C size.
@ One of them: 3 halfwords place, +0x1C size, +0x20 turn, +0x30 bit 0 alive. Record: +8 array, +12 place, +24 size,
@ +36 how many, then for each: x y, z turn, size, flags.
PARTS:
    push  {r8, r9, r10, r11, lr}
    bl    FIND
    str   r10, [r5, #LOOK]
    add   r0, r7, #0x1C
    ldmia r0, {r1, r2, r3, r8, r9, r10, r11}
    add   r0, r4, #8
    stmia r0!, {r1, r2, r3, r8, r9, r10, r11}
    mov   r9, #0
    cmp   r1, #0
    ldrne r9, [r1, #0xC]
    ldrne r8, [r1, #8]
    cmp   r9, #64
    movhi r9, #64
    str   r9, [r0], #4
    cmp   r9, #0
    beq   2f
1:  ldr   r1, [r8]
    ldrh  r2, [r8, #4]
    ldrh  r3, [r8, #0x20]
    orr   r2, r2, r3, lsl #16
    ldr   r3, [r8, #0x1C]
    ldr   r12, [r8, #0x30]
    stmia r0!, {r1, r2, r3, r12}
    add   r8, r8, #0x34
    subs  r9, r9, #1
    bne   1b
2:  str   r0, [r5, #END]
    cmp   r6, #0
    beq   9f
    ldr   r0, [r6, #8]
    ldr   r1, [r4, #8]
    cmp   r0, r1
    bne   9f
    add   r0, r4, #12
    add   r1, r6, #12
    mov   r2, #JUMP3D
    bl    NEAR3
    bcs   9f
    add   r8, r7, #0x20
    add   r0, r6, #12
    add   r1, r4, #12
    mov   r9, #6
3:  ldr   r2, [r0], #4
    ldr   r3, [r1], #4
    AVG   r2, r2, r3
    str   r2, [r8], #4
    subs  r9, r9, #1
    bne   3b
    ldr   r2, [r0], #4
    ldr   r9, [r1], #4
    cmp   r9, r2
    movhi r9, r2
    cmp   r9, #0
    beq   9f
    ldr   r8, [r4, #8]
    ldr   r8, [r8, #8]
4:  ldr   r2, [r0, #12]            @ alive in both steps, and of the same kind
    ldr   r3, [r1, #12]
    and   r12, r2, r3
    tst   r12, #1
    beq   5f
    bl    PARTICLE
5:  add   r0, r0, #16
    add   r1, r1, #16
    add   r8, r8, #0x34
    subs  r9, r9, #1
    bne   4b
9:  ldr   r1, [r5, #END]
    mov   r0, #4
    bl    DONE
    cmp   r0, r0
    pop   {r8, r9, r10, r11, lr}
    ldr   r10, [r5, #LOOK]
    bx    lr

@ PARTICLE: r0 last, r1 this, r8 the particle. Uses r2, r3, r10-r12.
PARTICLE:
    mov   r12, #0
1:  ldrsh r2, [r0, r12]            @ no further than 4 units (of its own size)
    ldrsh r3, [r1, r12]
    subs  r2, r2, r3
    rsbmi r2, r2, #0
    cmp   r2, #0x4000
    bxcs  lr
    add   r12, r12, #2
    cmp   r12, #6
    bne   1b
    mov   r12, #0
2:  ldrsh r2, [r0, r12]
    ldrsh r3, [r1, r12]
    add   r2, r2, r3
    mov   r2, r2, asr #1
    strh  r2, [r8, r12]
    add   r12, r12, #2
    cmp   r12, #6
    bne   2b
    ldrh  r2, [r0, #6]
    ldrh  r3, [r1, #6]
    sub   r2, r3, r2
    mov   r2, r2, lsl #16
    sub   r3, r3, r2, asr #17
    strh  r3, [r8, #0x20]
    ldr   r2, [r0, #8]
    ldr   r3, [r1, #8]
    AVG   r2, r2, r3
    str   r2, [r8, #0x1C]
    bx    lr

@ Triangles drawn directly: [r7, #0x34] array, [r7, #0x38] how many, 0x34 bytes each: 4 numbers of colour, 9 of places.
@ Record: +8 array, +12 how many, then for each: the 13 numbers.
TRIS:
    push  {r8, r9, r11, lr}
    mov   r0, #5
    bl    FIND
    ldr   r8, [r7, #0x34]
    ldr   r9, [r7, #0x38]
    cmp   r9, #40
    movhi r9, #40
    add   r12, r4, #8
    stmia r12!, {r8, r9}
    ldr   r0, [r5, #CUR]
    add   r0, r0, #LISTSIZE
    sub   r0, r0, r4
    cmp   r0, #0x900
    movlt r9, #0
    strlt r9, [r12, #-4]
    cmp   r9, #0
    beq   9f
    mov   r11, r9
1:  mov   r3, #13
2:  ldr   r0, [r8], #4
    str   r0, [r12], #4
    subs  r3, r3, #1
    bne   2b
    subs  r11, r11, #1
    bne   1b
    cmp   r6, #0
    beq   9f
    str   r12, [r5, #END]
    ldr   r0, [r6, #12]
    cmp   r9, r0
    movhi r9, r0
    add   r8, r6, #16
    add   r11, r4, #16
    ldr   r6, [r7, #0x34]
    cmp   r9, #0
    beq   8f
3:  mov   r7, #0                   @ each corner on its own
4:  add   r12, r7, #16
    add   r0, r8, r12
    add   r1, r11, r12
    mov   r2, #0x2000
    bl    NEAR3
    bcs   6f
    add   r12, r7, #16
    mov   lr, #3
5:  ldr   r2, [r8, r12]
    ldr   r3, [r11, r12]
    AVG   r2, r2, r3
    str   r2, [r6, r12]
    add   r12, r12, #4
    subs  lr, lr, #1
    bne   5b
6:  add   r7, r7, #12
    cmp   r7, #36
    bne   4b
    ldr   r2, [r8, #12]
    ldr   r3, [r11, #12]
    AVG   r2, r2, r3
    str   r2, [r6, #12]
    add   r8, r8, #0x34
    add   r11, r11, #0x34
    add   r6, r6, #0x34
    subs  r9, r9, #1
    bne   3b
8:  ldr   r12, [r5, #END]
9:  mov   r1, r12
    mov   r0, #5
    bl    DONE
    pop   {r8, r9, r11, pc}

@ RESTORE: every object gets back what SNAP wrote down.
RESTORE:
    push  {r4-r11, lr}
    ldr   r5, =DATA
    ldr   r4, [r5, #CUR]
    ldr   r6, [r5, #CURN]
    add   r6, r6, r4
1:  cmp   r4, r6
    popcs {r4-r11, pc}
    ldr   r7, [r4]
    ldr   r8, [r4, #4]
    mov   r9, r8, lsl #16
    add   r9, r4, r9, lsr #16
    mov   r8, r8, lsr #16
    add   r0, r4, #8
    adr   r1, 2f
    ldr   pc, [r1, r8, lsl #2]
2:  .word R_CAMERA, R_MODEL, R_SPRITE, R_LAYER, R_PARTS, R_TRIS
R_NEXT:
    mov   r4, r9
    b     1b
R_CAMERA:
    add   r8, r7, #0x38
    mov   r2, #9
    bl    COPY
    ldmia r0, {r1, r2}
    str   r1, [r7, #0x60]
    str   r2, [r7, #0x64]
    b     R_NEXT
R_MODEL:
    add   r0, r0, #4
    add   r8, r7, #0x1C
    mov   r2, #15
    bl    COPY
    ldr   r8, [r0], #4
    ldr   r10, [r0], #4
    cmp   r10, #0
    beq   R_NEXT
    ldr   r8, [r8, #0xC]
3:  ldr   r11, [r8], #4
    ldmia r0!, {r1, r2, r3, r12}
    str   r2, [r11, #0xC]
    str   r3, [r11, #0x10]
    str   r12, [r11, #0x1C]
    subs  r10, r10, #1
    bne   3b
    b     R_NEXT
R_SPRITE:
    ldmia r0, {r1, r2, r3, r8, r10, r11, r12}
    ldr   lr, [r7, #0x94]          @ the corner was worked out again from the place half way: move it to the real one
    cmp   lr, r11
    ldrne r11, [r7, #0x6C]
    subne r11, r8, r11
    addne r11, r11, lr
    strne r11, [r7, #0x94]
    ldr   lr, [r7, #0x98]
    cmp   lr, r12
    ldrne r11, [r7, #0x70]
    subne r11, r10, r11
    addne r11, r11, lr
    strne r11, [r7, #0x98]
    str   r1, [r7, #0x50]
    str   r2, [r7, #0x5C]
    str   r3, [r7, #0x60]
    str   r8, [r7, #0x6C]
    str   r10, [r7, #0x70]
    ldr   r0, [r4, #36]
    cmp   r0, #0
    beq   R_NEXT
    ldr   r8, [r7, #0x10]
    add   r0, r4, #40
    ldmia r0, {r0, r1, r2, r3}
    add   r8, r8, #0xA0
    stmia r8, {r0, r1, r2, r3}
    b     R_NEXT
R_LAYER:
    ldmia r0, {r1, r2}
    str   r1, [r7, #0x18]
    str   r2, [r7, #0x1C]
    b     R_NEXT
R_PARTS:
    ldr   r11, [r0], #4
    add   r8, r7, #0x20
    mov   r2, #6
    bl    COPY
    ldr   r10, [r0], #4
    cmp   r10, #0
    beq   R_NEXT
    ldr   r8, [r11, #8]
4:  ldmia r0!, {r1, r2, r3, r12}
    str   r1, [r8]
    strh  r2, [r8, #4]
    mov   r2, r2, lsr #16
    strh  r2, [r8, #0x20]
    str   r3, [r8, #0x1C]
    add   r8, r8, #0x34
    subs  r10, r10, #1
    bne   4b
    b     R_NEXT
R_TRIS:
    ldr   r8, [r0], #4
    ldr   r10, [r0], #4
    mov   r2, #13
    muls  r2, r10, r2
    beq   R_NEXT
    bl    COPY
    b     R_NEXT

@ r2 words from r0 to r8
COPY:
    ldr   r1, [r0], #4
    str   r1, [r8], #4
    subs  r2, r2, #1
    bne   COPY
    bx    lr
    .ltorg
