@ Menus, HUD, loading screens: what the logic moves once per tick, shown half-way between two ticks. The tasks
@ themselves stay at 20 Hz: only what is drawn moves in between. Like the 3D (caves/actors.s, ACT), a step
@ starts on the tick pass and reaches the original's place on the last pass before the next tick.

@ BACK: r0 = a step of this tick. Returns what is still to come of it: r0 * (P - ACC) / P, rounded down.
@ Keeps all but r0, r12.
BACK: push  {r1-r3}
    ldr   r12, =DATA
    ldr   r12, [r12, #ACC]
    rsb   r12, r12, #P
    mul   r1, r0, r12
    mov   r0, r1, asr #31         @ -1 if negative: work with -x - 1, SHARE is rounded up
    eor   r1, r1, r0
    ldr   r12, =SHARE
    umull r2, r3, r1, r12
    mov   r2, r2, lsr #16
    orr   r2, r2, r3, lsl #16
    eor   r0, r0, r2
    pop   {r1-r3}
    bx    lr

@ LIVE: something on screen is moving: 120 Hz is worth it, also in loading screens and lists where neither
@ actors nor the front-end menu run. Uses r0, r12.
LIVE: ldr   r12, =VBLANKS
    ldr   r0, [r12]
    ldr   r12, =DATA
    str   r0, [r12, #GAME]
    bx    lr

@ CAMP: the camera that flies along a path between menu screens (update 0x02055B2D, entry of its vtable at
@ 0x02101928). It moves a fixed length per call and brakes near the end by a factor per call, so it runs
@ only on ticks, from where the last tick left it. In between, eye (+0x50) and target (+0x5C) are set
@ half-way and 0x0208B328 makes the matrix. A camera that something else moved is left alone.
CAMP: push  {r4-r6, lr}
    mov   r4, r0
    ldr   r5, =CAMS
    ldr   r6, =DATA
    ldr   r6, [r6, #TICK]
    ldr   r0, [r5]
    cmp   r0, r4
    addeq r0, r4, #0x50
    addeq r1, r5, #CSHOWN
    bleq  SAME                    @ (flags: eq = still where it was left)
    bne   2f
    cmp   r6, #0
    beq   3f
    add   r0, r5, #CNEW
    add   r1, r4, #0x50
    bl    COPY6
    b     1f
2:  cmp   r6, #0
    beq   4f
1:  add   r0, r4, #0x50
    add   r1, r5, #COLD
    bl    COPY6
    mov   r0, r4
    ldr   r12, =0x02055B2D
    mov   lr, pc
    bx    r12
    str   r4, [r5]
    add   r0, r4, #0x50
    add   r1, r5, #CNEW
    bl    COPY6
3:  mov   r6, #20
5:  add   r3, r5, r6
    ldr   r1, [r3, #COLD]
    ldr   r2, [r3, #CNEW]
    sub   r0, r2, r1
    bl    BACK
    sub   r0, r2, r0
    str   r0, [r3, #CSHOWN]
    add   r3, r4, r6
    str   r0, [r3, #0x50]
    subs  r6, r6, #4
    bpl   5b
4:  ldrb  r0, [r4, #0x7E]
    orr   r0, r0, #1
    strb  r0, [r4, #0x7E]
    add   r0, r4, #4
    ldr   r12, =0x0208B328
    pop   {r4-r6, lr}
    bx    r12
COPY6: mov  r12, #6
1:  ldr   r2, [r0], #4
    str   r2, [r1], #4
    subs  r12, r12, #1
    bne   1b
    bx    lr
SAME: mov   r12, #6
1:  ldr   r2, [r0], #4
    ldr   r3, [r1], #4
    cmp   r2, r3
    bxne  lr
    subs  r12, r12, #1
    bne   1b
    bx    lr

@ FADE: the 2D task (r0 = it, r1 = its update 0x0206AFA1), from RUNG. On ticks it runs as always. It takes
@ a step of the fade of each screen (level at +0x12C4, 0x1000 = black) and leaves the brightness, 0..16, in
@ the screen's byte +0x1C, which goes to the display on every VBlank: in between, the byte is half-way too.
FADE: push  {r4-r8, lr}
    ldr   r4, =FADES
    mov   r5, r0
    ldr   r12, =DATA
    ldr   r12, [r12, #TICK]
    cmp   r12, #0
    beq   1f
    bl    LEVELS
    stmia r4, {r2, r3}            @ before the step
    mov   r0, r5
    mov   lr, pc
    bx    r1
    bl    LEVELS
    add   r0, r4, #8
    stmia r0, {r2, r3}            @ after it
1:  ldmia r4, {r0, r1, r6, r7}
    cmp   r0, r6
    cmpeq r1, r7
    blne  LIVE
    bl    LEVELS
    ldmia r4, {r0, r1, r6, r7}
    mov   r5, r12
    cmp   r2, r6                  @ something set another level meanwhile: leave it
    subeq r0, r6, r0
    bleq  BACK
    subeq r0, r2, r0
    moveq r0, r0, asr #8
    rsbeq r0, r0, #0x10
    streqb r0, [r8, #0x1C]
    cmp   r3, r7
    subeq r0, r7, r1
    bleq  BACK
    subeq r0, r3, r0
    moveq r0, r0, asr #8
    rsbeq r0, r0, #0x10
    streqb r0, [r5, #0x1C]
    pop   {r4-r8, pc}
@ r2, r3 = levels of the two screens; r8, r12 = the screens. Uses r5 = task; keeps r1.
LEVELS: ldr r12, =0x25D4
    ldr   r8, [r5, r12]
    add   r12, r12, #4
    ldr   r12, [r5, r12]
    ldr   r3, =0x12C4
    ldr   r2, [r8, r3]
    ldr   r3, [r12, r3]
    bx    lr

@ OBJ: the sprite list of a screen (r0 = its sprite manager) becomes OAM entries. Site 0x02090C20 (ARM bl),
@ was `bl 0x0208F190`. The list holds nodes in drawing order: {next, prev, x | y << 16, palette | affine
@ << 16, -, shape, tile}, freed by the builder. Each node is looked for in the list of the tick before: same
@ shape, and up to 16 pixels away; the one in the same place of the list, else the nearest. What was found goes to MOVERS and OBJS moves its entries in between.
@ - A node that has a twin exactly in place did not move.
@ - If another node took the old place, digits or icons were exchanged: nothing slid.
@ - Text (shape 0, single letters) never slides in this game.
@ - Animations made of many pictures have another shape on each step: shown as they come.
OBJ: push  {r4-r11, lr}
    mov   r4, r0
    bl    OBJB                    @ r5 = this screen's block
    mov   r11, #0
    str   r11, [r5, #ONMOV]
    ldr   r0, [r5, #OSIDE]        @ r6 = new list, r7 = old list
    eor   r0, r0, #1
    str   r0, [r5, #OSIDE]
    add   r6, r5, #OLIST
    add   r7, r6, #0x400
    cmp   r0, #0
    movne r1, r6
    movne r6, r7
    movne r7, r1
    ldr   r9, [r5, #ONUM]         @ r9 = nodes in the old list
    add   r12, r4, #0x1200
    ldrh  r0, [r12, #0x60]
    cmp   r0, #0x80
    ldrlsb r0, [r12, #0x59]
    cmpls r0, #0x20
    bhi   9f                      @ more than fit: the builder drops some, no way to count
    ldrb  r0, [r12, #0x5A]
    tst   r0, #1
    add   r8, r4, #0x48
    addeq r8, r8, #0x400
    moveq r10, #4                 @ r10 = where the link to the next node is
    movne r10, #0
    mov   r12, #0x100
1:  ldr   r2, [r8], #4            @ first: the new list, {shape, x | y << 16}
2:  cmp   r2, #0
    beq   3f
    ldr   r0, [r2, #0x14]
    ldr   r1, [r2, #8]
    add   r3, r6, r11, lsl #3
    stmia r3, {r0, r1}
    add   r11, r11, #1
    ldr   r2, [r2, r10]
    b     2b
3:  subs  r12, r12, #1
    bne   1b
    str   r11, [r5, #ONUM]
    mov   r8, #0                  @ then: r8 = node, r10 = its first OAM entry
    mov   r10, #0
4:  cmp   r8, r11
    bhs   10f
    add   r3, r6, r8, lsl #3
    ldmia r3, {r0, r1}
    cmp   r0, #0
    addeq r10, r10, #1
    beq   8f
    cmp   r8, r9                  @ first the same place of the list (a bar made of equal pieces)
    bhs   12f
    add   r12, r7, r8, lsl #3
    ldmia r12!, {r2, r3}
    cmp   r2, r0
    bne   12f
    cmp   r3, r1
    beq   7f                      @ did not move
    bl    NEAR
    cmp   r3, #32
    movls r2, r12
    bls   6f
12: push  {r4, r8}                @ then the nearest one: r12 = old node, r2 = best, r8 = its distance
    mov   r12, r7
    mov   r2, #0
    mov   r8, #33
    add   r4, r7, r9, lsl #3
5:  cmp   r12, r4
    bhs   13f
    ldr   r3, [r12], #8
    cmp   r3, r0
    bne   5b
    ldr   r3, [r12, #-4]
    cmp   r3, r1
    moveq r2, #0
    beq   13f
    bl    NEAR
    cmp   r3, r8
    movlo r8, r3
    movlo r2, r12
    b     5b
13: pop   {r4, r8}
6:  cmp   r2, #0
    beq   7f
    ldr   r3, [r2, #-4]           @ is the old place taken?
    mov   r12, r6
    add   lr, r6, r11, lsl #3
11: ldr   r2, [r12, #4]
    cmp   r2, r3
    beq   7f
    add   r12, r12, #8
    cmp   r12, lr
    blo   11b
    ldr   r12, [r5, #ONMOV]
    cmp   r12, #MAXMOV
    bhs   7f
    add   lr, r12, #1
    str   lr, [r5, #ONMOV]
    add   r12, r12, r12, lsl #1
    add   r12, r5, r12, lsl #2
    add   r12, r12, #OMOV
    ldrb  lr, [r0, #0x12]
    orr   lr, r10, lr, lsl #8
    str   lr, [r12], #4           @ first entry | entries << 8
    mov   lr, r1, lsl #16
    sub   lr, lr, r3, lsl #16
    mov   lr, lr, lsr #16
    mov   r1, r1, asr #16
    sub   r1, r1, r3, asr #16
    orr   lr, lr, r1, lsl #16
    str   lr, [r12], #4           @ the step, dx | dy << 16
    mov   lr, #0
    str   lr, [r12]               @ what is taken off now, x | y << 16
7:  ldrb  r1, [r0, #0x12]
    add   r10, r10, r1
8:  add   r8, r8, #1
    b     4b
9:  str   r11, [r5, #ONUM]
10: add   r0, r4, #0x1000
    ldr   r0, [r0, #0x50]
    str   r0, [r5, #OSHAD]
    mov   r0, r4
    ldr   r12, =0x0208F190
    mov   lr, pc
    bx    r12
    mov   r0, r4
    bl    OBJ1
    pop   {r4-r11, pc}
@ NEAR: r3 = distance |dx| + |dy| between the places r1 and r3, or 0x100 if either is over 16.
NEAR: push {r0, r2}
    mov   r0, r1, lsl #16
    sub   r0, r0, r3, lsl #16
    movs  r0, r0, asr #16
    rsbmi r0, r0, #0
    mov   r2, r1, asr #16
    subs  r2, r2, r3, asr #16
    rsbmi r2, r2, #0
    cmp   r0, #16
    cmpls r2, #16
    addls r3, r0, r2
    movhi r3, #0x100
    pop   {r0, r2}
    bx    lr
@ r5 = block of the sprite manager r0. Uses r12.
OBJB: ldr  r12, =0x0210E174
    ldr   r12, [r12]
    ldr   r5, =OBJDATA
    cmp   r0, r12
    addne r5, r5, #OBJSZ
    bx    lr
@ OBJS: the passes between ticks, from RUNG at the task of the lists.
OBJS: push {r4, lr}
    ldr   r4, =0x0210E174
    ldr   r0, [r4]
    cmp   r0, #0
    blne  OBJ1
    ldr   r0, [r4, #4]
    cmp   r0, #0
    blne  OBJ1
    pop   {r4, pc}
@ OBJ1: r0 = sprite manager: moves the entries of its MOVERS and has the list sent on the next VBlank (flag 0x80
@ of +0x125A; where the two screens take turns, +0x50 is already another list and the game sends ours by itself).
OBJ1: push {r4-r10, lr}
    mov   r4, r0
    bl    OBJB
    ldr   r6, [r5, #ONMOV]
    cmp   r6, #0
    popeq {r4-r10, pc}
    bl    LIVE
    ldr   r7, [r5, #OSHAD]
    add   r8, r5, #OMOV
    mrs   r9, cpsr
    orr   r0, r9, #0x80
    msr   cpsr_c, r0              @ not half-done when the VBlank comes
1:  ldmia r8!, {r1, r2, r3}
    mov   r0, r2, lsl #16
    mov   r0, r0, asr #16
    bl    BACK
    mov   r10, r0, lsl #16
    mov   r10, r10, lsr #16
    mov   r0, r2, asr #16
    bl    BACK
    orr   r10, r10, r0, lsl #16
    str   r10, [r8, #-4]
    mov   r0, r10, lsl #16
    sub   r0, r0, r3, lsl #16
    mov   r0, r0, asr #16         @ to take off x
    mov   r10, r10, asr #16
    sub   r10, r10, r3, asr #16   @ to take off y
    orrs  r12, r0, r10
    beq   3f
    and   r2, r1, #0xFF
    add   r2, r7, r2, lsl #3
    movs  r1, r1, lsr #8
    beq   3f
2:  ldrb  r3, [r2]
    sub   r3, r3, r10
    strb  r3, [r2]
    ldrh  r3, [r2, #2]
    sub   r12, r3, r0
    eor   r12, r12, r3
    mov   r12, r12, lsl #23
    eor   r3, r3, r12, lsr #23
    strh  r3, [r2, #2]
    add   r2, r2, #8
    subs  r1, r1, #1
    bne   2b
3:  subs  r6, r6, #1
    bne   1b
    add   r4, r4, #0x1000
    ldr   r0, [r4, #0x50]
    cmp   r0, r7
    ldreqb r0, [r4, #0x25A]
    orreq r0, r0, #0x80
    streqb r0, [r4, #0x25A]
    msr   cpsr_c, r9
    pop   {r4-r10, pc}
    .ltorg
