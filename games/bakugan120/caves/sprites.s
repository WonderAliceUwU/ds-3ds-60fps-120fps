@ Sprites half way between two steps. The game fills two copies of the OAM (0x020C26C4 upper screen, 0x020C2ACC lower)
@ and hands them over in its VBlank work, so when a step ends both are complete.
@
@ What is on the screen (the last step's entries) moves half of the way to this step's entry with the same drawing (tile,
@ size, mode): the one in the same place of the list or, if it has another drawing, the nearest one among its neighbours.
@ What has none, or is over LIMIT pixels away, stays. New sprites come with the real picture: their drawing, colours and
@ transparency only get to the video memory then (a card that fades in was seen whole for one picture).
.equ LIMIT, 24

@ Fills HALFOAM. r4 = DATA.
OAMHALF:
    ldr   r3, =OLDOAM
OAMMIX:                            @ r3 = the last step's
    push  {r5-r11, lr}
    mov   r5, r3
    ldr   r6, =0x020C26C4
    ldr   r7, =HALFOAM
    bl    oamscreen
    add   r5, r5, #0x400
    ldr   r6, =0x020C2ACC
    ldr   r7, =HALFOAM+0x400
    bl    oamscreen
    pop   {r5-r11, pc}

@ r5 = the last step's 128 entries, r6 = this step's, r7 = result.
oamscreen:
    push  {lr}
    mov   r8, #0
entry:
    add   r2, r5, r8, lsl #3
    ldmia r2, {r0, r1}
    and   r2, r0, #0x300           @ not shown
    cmp   r2, #0x200
    beq   put
    mov   r9, #LIMIT+1             @ shortest distance so far; r10 = its dx, r11 = its dy
    mov   r10, #0
    mov   r11, #0
    mov   r12, r8
    bl    try
    cmp   r3, #0                   @ the same drawing in the same place of the list: that is it, near or far
    bne   move
    mov   lr, #1
around:
    push  {lr}
    add   r12, r8, lr
    bl    try
    ldr   lr, [sp]
    sub   r12, r8, lr
    bl    try
    pop   {lr}
    add   lr, lr, #1
    cmp   lr, #9
    bne   around
move:
    sub   r2, r0, r11, asr #1      @ y: its place minus half of the move, always rounded the same way
    and   r2, r2, #0xFF
    bic   r0, r0, #0xFF
    orr   r0, r0, r2
    lsl   r2, r0, #7               @ x: bits 16-24
    asr   r10, r10, #1
    sub   r2, r2, r10, lsl #23
    lsr   r2, r2, #23
    lsr   r3, r0, #25
    lsl   r3, r3, #25
    orr   r3, r3, r2, lsl #16
    lsl   r0, r0, #16
    orr   r0, r3, r0, lsr #16
put:
    add   r2, r7, r8, lsl #3
    stmia r2, {r0, r1}
    add   r8, r8, #1
    cmp   r8, #128
    bne   entry
@ rotation and scale: 32 groups of 4 numbers, in the last half of 4 entries each
    mov   r8, #0
group:
    add   r9, r5, r8, lsl #5
    add   r10, r6, r8, lsl #5
    add   r11, r7, r8, lsl #5
    mov   r12, #6
    mov   r3, #0
1:  ldrsh r0, [r9, r12]
    ldrsh r1, [r10, r12]
    subs  r1, r0, r1
    rsbmi r1, r1, #0
    cmp   r1, #0x60                @ (1.0 is 0x100)
    movgt r3, #1
    add   r12, r12, #8
    cmp   r12, #38
    bne   1b
    mov   r12, #6
2:  ldrsh r0, [r9, r12]
    ldrsh r1, [r10, r12]
    cmp   r3, #0
    subeq r1, r0, r1
    subeq r0, r0, r1, asr #1
    strh  r0, [r11, r12]
    add   r12, r12, #8
    cmp   r12, #38
    bne   2b
    add   r8, r8, #1
    cmp   r8, #32
    bne   group
    pop   {pc}

@ r0, r1 = entry, r12 = place in this step's list. r3 = 1 if it has the same drawing; then, if it is nearer than r9,
@ r9-r11 are its. Changes r2, r12.
try:
    mov   r3, #0
    cmp   r12, #128
    bxcs  lr
    push  {r4, r5}
    add   r12, r6, r12, lsl #3
    ldmia r12, {r4, r5}
    eor   r12, r4, r0
    ldr   r2, =0xC000FF00          @ size, mode, shape: all but the place and the group of rotation or mirror
    tst   r0, #0x100               @ mirrored in the same way (with rotation those bits are its group)
    orreq r2, r2, #0x30000000
    tst   r12, r2
    bne   1f
    eor   r5, r5, r1
    lsls  r5, r5, #16              @ (the other half belongs to the rotations)
    bne   1f
    mov   r3, #1
    lsl   r2, r0, #7
    sub   r2, r2, r4, lsl #7
    asr   r2, r2, #23              @ dx
    lsl   r12, r0, #24
    sub   r12, r12, r4, lsl #24
    asr   r12, r12, #24            @ dy
    eor   r4, r2, r2, asr #31
    eor   r5, r12, r12, asr #31
    cmp   r4, r5
    movcc r4, r5
    cmp   r4, r9
    movcc r9, r4
    movcc r10, r2
    movcc r11, r12
1:  pop   {r4, r5}
    bx    lr

@ This step's entries are the last ones of the next. Before the game's VBlank work clears them.
OAMKEEP:
    ldr   r3, =OLDOAM
OAMSAVE:                           @ r3 = where to
    push  {r5-r11, lr}
    ldr   r5, =0x020C26C4
    mov   r6, r3
    mov   r7, #2
1:  mov   r12, #0x400
2:  ldmia r5!, {r0-r3, r8-r11}
    stmia r6!, {r0-r3, r8-r11}
    subs  r12, r12, #32
    bne   2b
    ldr   r5, =0x020C2ACC
    subs  r7, r7, #1
    bne   1b
    pop   {r5-r11, pc}

@ 3D on both screens: the game makes the list of sprites of one screen in each step, the one that has the live 3D
@ (the other shows a captured picture, sprites included). OLDOAM + 0x800 * screen keeps the last list of each.
@ DUALOAM fills HALFOAM for the screen r0: half way from its last list to this step's, or its last list. r4 = DATA.
DUALOAM:
    push  {r5, lr}
    ldr   r3, =OLDOAM
    add   r3, r3, r0, lsl #11
    ldr   r1, =0x020C1AFC
    ldr   r1, [r1, #8]
    cmp   r0, r1
    bne   1f
    bl    OAMMIX
    pop   {r5, pc}
1:  ldr   r2, =HALFOAM
    mov   r1, #0x800
2:  ldr   r0, [r3], #4
    str   r0, [r2], #4
    subs  r1, r1, #4
    bne   2b
    pop   {r5, pc}

@ The end of the step: keep its list, and leave the one for the screen r0 to the game's VBlank work.
DUALSHOW:
    push  {r5, r6, lr}
    mov   r6, r0
    bl    DUALOAM
    ldr   r3, =0x020C1AFC
    ldr   r0, [r3, #8]
    ldr   r3, =OLDOAM
    add   r3, r3, r0, lsl #11
    bl    OAMSAVE
    ldr   r3, =HALFOAM
    ldr   r2, =0x020C26C4
    mov   r5, #2
1:  mov   r1, #0x400
2:  ldr   r0, [r3], #4
    str   r0, [r2], #4
    subs  r1, r1, #4
    bne   2b
    add   r2, r2, #8
    subs  r5, r5, #1
    bne   1b
    pop   {r5, r6, pc}
DUALKEEP:                          @ the first step: there is nothing before it
    push  {lr}
    ldr   r3, =OLDOAM
    bl    OAMSAVE
    ldr   r3, =OLDOAM+0x800
    bl    OAMSAVE
    pop   {pc}
    .ltorg
