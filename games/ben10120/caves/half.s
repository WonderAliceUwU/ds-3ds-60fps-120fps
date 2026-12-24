@ Half way: the camera, the 2D layers, and the place of every object as its draw function gets it.

@ r0 = last, r1 = now: r0 = half of the way back, in whole pixels (0x1000), or 0 if it is a jump.
@ Whole pixels: the 2D layers have no others, and an object that stands on the ground must not shake against them.
.macro HALFBACK
    sub   r0, r0, r1
    add   r12, r0, #JUMP
    cmp   r12, #JUMP*2
    movcs r0, #0
    add   r0, r0, #0x1000
    asr   r0, r0, #13
    lsl   r0, r0, #12
.endm

@ SCENE: the call at 0x020CCB8C of 0x020CD294 (the level's camera: it follows the hero in steps of its own, and then
@ places the 2D layers). Once per step, with the real places; then the camera goes half way.
SCENE:
    push  {r4-r8, lr}
    ldr   r4, =DATA
    ldr   r5, =0x021D8B0C          @ the camera: +0 the middle, +0xC its corner (3 words each)
    mov   r8, r0
    ldr   r2, [r4, #MODE]
    cmp   r2, #2
    beq   real
    ldr   r12, =0x020CD295
    bl    CALL
    ldr   r2, [r4, #MODE]
    cmp   r2, #1
    popne {r4-r8, pc}
    add   r6, r4, #CAM             @ last step's
    ldr   r0, [r6, #12]
    ldr   r1, [r5, #12]
    sub   r7, r0, r1
    HALFBACK
    mov   r3, r0
    ldr   r0, [r6, #16]
    ldr   r1, [r5, #16]
    sub   r2, r0, r1
    HALFBACK
    ldr   r1, [r4, #CAMSTEP]
    ldr   r12, [r4, #STEP]
    str   r12, [r4, #CAMSTEP]
    sub   r12, r12, #1
    cmp   r1, r12                  @ not drawn in the last step, or a cut: nothing goes half way
    addeq r1, r7, #JUMP
    bne   3f
    cmp   r1, #JUMP*2
    addcc r1, r2, #JUMP
    cmpcc r1, #JUMP*2
    bcc   4f
3:  mov   r1, #1
    str   r1, [r4, #CAMCUT]
    mov   r0, #0
    mov   r3, #0
4:  str   r7, [r4, #CAMD]
    str   r2, [r4, #CAMD+4]
    str   r3, [r4, #CAMBACK]
    str   r0, [r4, #CAMBACK+4]
    mov   r12, r0
    ldmia r5, {r0, r1}
    str   r0, [r6]
    str   r1, [r6, #4]
    add   r0, r0, r3
    add   r1, r1, r12
    stmia r5, {r0, r1}
    ldr   r0, [r5, #12]
    ldr   r1, [r5, #16]
    str   r0, [r6, #12]
    str   r1, [r6, #16]
    add   r0, r0, r3
    add   r1, r1, r12
    str   r0, [r5, #12]
    str   r1, [r5, #16]
    mov   r0, #1
    str   r0, [r4, #SCENECAM]
2:  mov   r0, r8
    ldr   r12, =0x020CDC71         @ what the camera sees, for the objects
    bl    CALL
    pop   {r4-r8, pc}
real:
    bl    CAMREAL
    mov   r0, #1
    str   r0, [r4, #SCENECAM]
    bl    LAYERSREAL
    b     2b

@ The camera as the logic left it.
CAMREAL:
    ldr   r0, [r4, #SCENECAM]
    cmp   r0, #0
    bxeq  lr
    mov   r0, #0
    str   r0, [r4, #SCENECAM]
    add   r1, r4, #CAM
    ldr   r2, =0x021D8B0C
    ldr   r0, [r1]
    str   r0, [r2]
    ldr   r0, [r1, #4]
    str   r0, [r2, #4]
    ldr   r0, [r1, #12]
    str   r0, [r2, #12]
    ldr   r0, [r1, #16]
    str   r0, [r2, #16]
    bx    lr

@ LAYERS: entry of 0x020180B0 (r0 = the layers' object: brings the maps to their places). While drawing half way it waits
@ for HALFAC, when all places are known.
LAYERS:
    ldr   r12, =DATA
    ldr   r12, [r12, #MODE]
    cmp   r12, #1
    bxeq  lr
LAYERSRUN:
    push  {r3-r5, lr}              @ the instructions replaced
    mov   r5, r0
    add   r0, r0, #8
    ldr   r12, =0x02034AF5
    bl    CALL
    ldr   r12, =0x020180BB
    bx    r12
LAYERSREAL:
    ldr   r0, =0x021D1E88
    b     LAYERSRUN

@ Every layer (0x44 bytes each: +0x20 x, +0x24 y, +0x3D in use) half way.
LAYERSHALF:
    push  {r4-r10, lr}
    ldr   r4, =DATA
    ldr   r5, =0x021D1EB8
    add   r6, r4, #LAY             @ last x, last y, now x, now y, step
    mov   r7, #4
    ldr   r8, [r4, #STEP]
1:  ldrb  r0, [r5, #0x3D]
    cmp   r0, #0
    beq   2f
    ldr   r9, [r5, #0x20]
    ldr   r10, [r5, #0x24]
    ldr   r2, [r6, #16]
    sub   r3, r8, #1
    cmp   r2, r3
    ldreq r2, [r6]
    ldreq r3, [r6, #4]
    movne r2, r9
    movne r3, r10
    str   r9, [r6]
    str   r10, [r6, #4]
    str   r9, [r6, #8]
    str   r10, [r6, #12]
    str   r8, [r6, #16]
    mov   r0, r2
    mov   r1, r9
    HALFBACK
    add   r0, r0, r9
    str   r0, [r5, #0x20]
    mov   r0, r3
    mov   r1, r10
    HALFBACK
    add   r0, r0, r10
    str   r0, [r5, #0x24]
2:  add   r5, r5, #0x44
    add   r6, r6, #20
    subs  r7, r7, #1
    bne   1b
    ldr   r0, =0x021D1E88
    bl    LAYERSRUN
    ldr   r5, =0x021D1EB8
    add   r6, r4, #LAY
    mov   r7, #4
3:  ldr   r0, [r6, #16]
    cmp   r0, r8
    ldreq r0, [r6, #8]
    streq r0, [r5, #0x20]
    ldreq r0, [r6, #12]
    streq r0, [r5, #0x24]
    add   r5, r5, #0x44
    add   r6, r6, #20
    subs  r7, r7, #1
    bne   3b
    pop   {r4-r10, pc}

@ OBJ: the two calls of the draw list (0x02023938) to an object's draw function (r0 = object, r1 = function). While
@ drawing half way the object really is half of the way back to where it was in the last step: some draw functions ask for
@ its place (vtable + 0x40), others read it themselves, and its children and the models it places follow it.
@ Of an object: +0x44 its place, +0x5C the same with its parent's added, +0x68 bit 15 = that one is old (0x01FFE158).
@ An entry of NODES: object, step, last place (3), place (3).
OBJ:
    ldr   r12, =DATA
    ldr   r2, [r12, #MODE]
    cmp   r2, #1
    bxne  r1
    push  {r1, r4-r11, lr}
    mov   r11, r12
    mov   r4, r0
    str   r4, [r11, #MODELKEY]
    mov   r2, #0
    str   r2, [r11, #JOINTN]
    ldr   r12, [r0]
    ldr   r12, [r12, #0x40]
    bl    CALL
    mov   r5, r0                   @ its place in the world
    ldr   r6, [r11, #STEP]
    ldr   r7, =NODES
    eor   r8, r4, r4, lsr #9
    lsr   r8, r8, #2
    mov   r9, #16                  @ places to look at
    mov   r10, #0                  @ one that can be taken
3:  lsl   r8, r8, #23              @ 512 entries
    add   r1, r7, r8, lsr #18
    lsr   r8, r8, #23
    ldmia r1, {r2, r3}
    cmp   r2, r4
    beq   4f
    add   r3, r3, #1
    cmp   r10, #0
    cmpeq r3, r6                   @ last drawn before the last step (or never)
    movcc r10, r1
    add   r8, r8, #1
    subs  r9, r9, #1
    bne   3b
    movs  r1, r10
    beq   8f
    str   r4, [r1]
    mov   r3, #0
4:  cmp   r3, r6                   @ drawn again in this step
    beq   5f
    str   r6, [r1, #4]
    add   r3, r3, #1
    cmp   r3, r6
    ldmia r5, {r2, r3, r12}
    addeq r8, r1, #20
    ldmeqia r8, {r7, r8, r9}       @ what was its place is its last one
    movne r7, r2
    movne r8, r3
    movne r9, r12
    add   r10, r1, #8
    stmia r10, {r7, r8, r9}
    add   r10, r1, #20
    stmia r10, {r2, r3, r12}
5:  add   r1, r1, #8
    ldmia r1, {r2, r3, r7, r8, r9, r10}
    subs  r2, r2, r8
    sub   r3, r3, r9
    sub   r7, r7, r10
    orreqs r12, r3, r7
    beq   8f                       @ it did not move
    add   r12, r2, #JUMP
    cmp   r12, #JUMP*2
    addcc r12, r3, #JUMP
    cmpcc r12, #JUMP*2
    ldrcc r12, [r11, #CAMCUT]
    cmpcc r12, #1
    bcs   8f                       @ it was put somewhere else
    asr   r7, r7, #1
    ldr   r12, [r11, #CAMD]        @ its place on the screen is exactly half way; but what does not move in the world
    cmp   r2, #0                   @ stays where the 2D layers have it, and those only move in whole pixels
    subne r2, r2, r12
    ldrne r12, [r11, #CAMBACK]
    addne r2, r12, r2, asr #1
    ldr   r12, [r11, #CAMD+4]
    cmp   r3, #0
    subne r3, r3, r12
    ldrne r12, [r11, #CAMBACK+4]
    addne r3, r12, r3, asr #1
    add   r1, r4, #0x44
    ldmia r1, {r8, r9, r10}
    push  {r8, r9, r10}
    add   r8, r8, r2
    add   r9, r9, r3
    add   r10, r10, r7
    stmia r1, {r8, r9, r10}
    push  {r8, r9, r10}
    mov   r0, r4
    ldr   r12, =0x01FFE159
    bl    CALL
    mov   r0, r4
    ldr   r12, [sp, #24]
    bl    CALL
    pop   {r8, r9, r10}
    pop   {r1, r2, r3}
    ldr   r5, [r4, #0x44]
    ldr   r6, [r4, #0x48]
    ldr   r7, [r4, #0x4C]
    cmp   r5, r8                   @ (unless its draw function moved it)
    streq r1, [r4, #0x44]
    cmp   r6, r9
    streq r2, [r4, #0x48]
    cmp   r7, r10
    streq r3, [r4, #0x4C]
    mov   r0, r4
    ldr   r12, =0x01FFE159
    bl    CALL
    pop   {r1, r4-r11, pc}
8:  mov   r0, r4
    ldr   r12, [sp]
    bl    CALL
    pop   {r1, r4-r11, pc}
    .ltorg
