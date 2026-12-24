@ What is drawn half way between the last step and this one. Every drawing of a step is noted with the object that
@ asked for it and its number among that object's; the same one of the last step is the other end.

@ SWAPREC: a new step: this step's notes become the last step's.
SWAPREC:
    ldr   r0, =DATA
    add   r1, r0, #SCUR           @ sprites, then models: how many this step, last step; buffers this step, last step
    mov   r12, #2
1:  ldmia r1, {r2, r3}
    mov   r3, #0
    str   r3, [r1]
    str   r2, [r1, #4]
    ldr   r2, [r1, #8]
    ldr   r3, [r1, #12]
    cmp   r2, #0                  @ first time
    bne   2f
    cmp   r12, #2
    ldreq r2, =SBUF
    ldreq r3, =SBUF + SMAX * 16
    ldrne r2, =MBUF
    ldrne r3, =MBUF + MMAX * 72
2:  str   r3, [r1, #8]
    str   r2, [r1, #12]
    mov   r3, #0
    str   r3, [r1, #16]           @ where to look first
    add   r1, r1, #20
    subs  r12, r12, #1
    bne   1b
    str   r12, [r0, #ORDP]
    b     ASWAP

@ SPR0-SPR5: starts of the six functions that put a set of sprites on a screen: r0 its cells, r1 x, r2 y (pixels).
.macro SPRITE name, regs, back
\name:
    push  {\regs}
    push  {r3-r8, lr}
    bl    SPRC
    pop   {r3-r8, lr}
    ldr   pc, =\back
.endm
    SPRITE SPR0, "r4-r11, lr", 0x0200B8CC
    SPRITE SPR1, "r4-r11, lr", 0x0200BED8
    SPRITE SPR2, "r4-r11, lr", 0x0200C330
    SPRITE SPR3, "r4-r11, lr", 0x0200C7D8
    SPRITE SPR4, "r4-r11, lr", 0x0200CE14
    SPRITE SPR5, "r4-r11, lr", 0x0200D2A8
SPRC:
    ldr   r3, =DATA
    ldr   r4, [r3, #MODE]
    cmp   r4, #0
    streq lr, [r3, #EARLY]        @ (any number but 0)
    bxeq  lr
    ldr   r5, =0x0208FB08
    ldr   r5, [r5]
    cmp   r5, #0
    ldrne r5, [r5, #8]
    ldr   r6, [r3, #ORDP]
    ldr   r7, [r3, #ORD]
    cmp   r5, r6
    addeq r7, r7, #1
    movne r7, #0
    str   r5, [r3, #ORDP]
    str   r7, [r3, #ORD]
    ldr   r6, [r3, #SCUR]
    cmp   r6, #SMAX
    bxhs  lr
    ldr   r8, [r3, #SCUR + 8]
    add   r8, r8, r6, lsl #4
    add   r6, r6, #1
    str   r6, [r3, #SCUR]
    str   r5, [r8]
    str   r7, [r8, #4]
    strh  r1, [r8, #8]
    strh  r2, [r8, #10]
    str   r0, [r8, #12]
    cmp   r4, #1
    bxne  lr
    push  {r9-r11, lr}
    ldr   r6, [r3, #SCUR + 4]     @ look for it from where the last one was, once around
    ldr   r9, [r3, #SCUR + 12]
    ldr   r4, [r3, #SCUR + 16]
    mov   r10, r6
1:  subs  r10, r10, #1
    bmi   2f
    cmp   r4, r6
    movhs r4, #0
    add   r8, r9, r4, lsl #4
    add   r4, r4, #1
    ldr   lr, [r8]
    cmp   lr, r5
    ldreq lr, [r8, #4]
    cmpeq lr, r7
    bne   1b
    str   r4, [r3, #SCUR + 16]
    ldr   lr, [r8, #12]           @ the same cells in the same place: still
    cmp   lr, r0
    ldreq lr, [r8, #8]
    ldreq r4, [r3, #SCUR + 8]
    ldreq r7, [r3, #SCUR]
    addeq r4, r4, r7, lsl #4
    ldreq r4, [r4, #-8]
    cmpeq lr, r4
    popeq {r9-r11, pc}
    b     3f
2:  mov   r8, #0
3:  mov   r7, #0                  @ what the object draws may have changed in number: the nearest with the same cells
    mov   r12, #SCUTNEAR + 1
    add   r9, r9, r6, lsl #4
4:  subs  r6, r6, #1
    bmi   6f
    ldr   r4, [r9, #-16]!
    cmp   r4, r5
    ldreq r4, [r9, #12]
    cmpeq r4, r0
    bne   4b
    ldrsh r4, [r9, #8]
    ldrsh lr, [r9, #10]
    subs  r4, r4, r1
    rsbmi r4, r4, #0
    subs  lr, lr, r2
    rsbmi lr, lr, #0
    adds  r4, r4, lr
    popeq {r9-r11, pc}            @ one was right here: it is that one, and still
    cmp   r4, r12
    movlt r12, r4
    movlt r7, r9
    b     4b
6:  mov   r12, #SCUTSAME
    cmp   r8, #0
    ldrne r4, [r8, #12]
    cmpne r4, r0                  @ (the same number and cells is better than nearer: rows of equal things)
    beq   7f
    cmp   r7, #0
    movne r8, r7
    movne r12, #SCUTNEAR
    moveq r12, #SCUT
7:  cmp   r8, #0
    popeq {r9-r11, pc}
    ldrsh r5, [r8, #8]
    ldrsh r6, [r8, #10]
    subs  r7, r1, r5
    rsbmi r7, r7, #0
    cmp   r7, r12
    popgt {r9-r11, pc}
    subs  r7, r2, r6
    rsbmi r7, r7, #0
    cmp   r7, r12
    popgt {r9-r11, pc}
    add   r1, r1, r5
    mov   r1, r1, asr #1
    add   r2, r2, r6
    mov   r2, r2, asr #1
    pop   {r9-r11, pc}

@ MODA: start of 0x02019864, draw a model: r0 model, r1 its matrix (9 words turn, 3 place), r2 its size (3 words) or 0.
@ MODB: start of 0x020198C4, the same with the matrix in the model (+0x60): r0 model, r1 its size.
@ The matrix and size half way go in the stack.
MODB:
    ldr   r3, =DATA
    ldr   r12, [r3, #MODE]
    cmp   r12, #0
    bne   1f
    str   lr, [r3, #EARLY]
    push  {r4, r5, lr}
    ldr   pc, =0x020198C8
1:  mov   r2, r1
    add   r1, r0, #0x60
    b     2f
MODA:
    ldr   r3, =DATA
    ldr   r12, [r3, #MODE]
    cmp   r12, #0
    bne   2f
    str   lr, [r3, #EARLY]
modgo:
    push  {r4-r6, lr}
    ldr   pc, =0x02019868
2:  push  {r4-r11, lr}
    sub   sp, sp, #60
    ldr   r4, =DATA
    mov   r5, r0
    mov   r6, r1
    mov   r7, r2
    ldr   r8, [r4, #MCUR]
    cmp   r8, #MMAX
    bhs   8f
    ldr   r9, [r4, #MCUR + 8]
    ldr   r11, =0x0208FB08
    ldr   r11, [r11]
    cmp   r11, #0
    ldrne r11, [r11, #8]
    mov   r10, #0                 @ how many times this model was drawn in this step
    mov   r12, r8
3:  subs  r12, r12, #1
    ldrpl r0, [r9, #4]
    addpl r9, r9, #72
    bmi   4f
    cmp   r0, r5
    addeq r10, r10, #1
    b     3b
4:  add   r8, r8, #1
    str   r8, [r4, #MCUR]
    stmia r9!, {r11}
    stmia r9!, {r5, r10}
    ldmia r6, {r0-r3, r8, r12}    @ note it
    stmia r9!, {r0-r3, r8, r12}
    add   r0, r6, #24
    ldmia r0, {r0-r3, r8, r12}
    stmia r9!, {r0-r3, r8, r12}
    cmp   r7, #0
    moveq r0, #0x1000
    moveq r1, r0
    moveq r2, r0
    ldmiane r7, {r0-r2}
    stmia r9!, {r0-r2}
    sub   r9, r9, #60
    ldr   r0, [r4, #MODE]
    cmp   r0, #1
    bne   8f
    ldr   r0, [r4, #MCUR + 4]
    ldr   r1, [r4, #MCUR + 12]
5:  subs  r0, r0, #1              @ the same one of the last step
    bmi   8f
    ldmia r1, {r2, r3, r8}
    cmp   r2, r11
    cmpeq r3, r5
    cmpeq r8, r10
    addne r1, r1, #72
    bne   5b
    add   r1, r1, #12
    mov   r12, #MCUT              @ further than this in a step: somewhere else
    mov   r0, #36
6:  ldr   r2, [r9, r0]
    ldr   r3, [r1, r0]
    subs  r2, r2, r3
    rsbmi r2, r2, #0
    cmp   r2, r12
    bhi   8f
    add   r0, r0, #4
    cmp   r0, #48
    bne   6b
    mov   r12, #0                 @ turned by more than 60 degrees: only its place is half way
    mov   r10, #0
    mov   r0, #0
7:  ldr   r2, [r9, r0]
    ldr   r3, [r1, r0]
    mov   r2, r2, asr #4
    mov   r3, r3, asr #4
    mla   r12, r2, r3, r12
    mla   r10, r2, r2, r10
    add   r0, r0, #4
    cmp   r0, #36
    bne   7b
    add   r12, r12, r12, lsl #1
    cmp   r12, r10, lsl #1
    movge r10, #0
    movlt r10, #36
    mov   r0, #0
9:  ldr   r2, [r9, r0]
    ldr   r3, [r1, r0]
    cmp   r0, r10
    addge r2, r2, r3
    movge r2, r2, asr #1
    str   r2, [sp, r0]
    add   r0, r0, #4
    cmp   r0, #60
    bne   9b
    mov   r10, r1
    mov   r8, #36                 @ x and y
10: ldr   r0, [r9, r8]
    ldr   r1, [r10, r8]
    sub   r2, r8, #36
    bl    HALF
    str   r0, [sp, r8]
    add   r8, r8, #4
    cmp   r8, #44
    bne   10b
    mov   r6, sp
    cmp   r7, #0
    addne r7, sp, #48
8:  bl    ANIMS                   @ and its pose (anim.s)
    mov   r0, r5
    mov   r1, r6
    mov   r2, r7
    bl    modgo
9:  subs  r9, r9, #16             @ the real frames again
    ldmiapl r8!, {r0-r3}
    stmiapl r3, {r0, r1}
    bpl   9b
    add   sp, sp, #60
    pop   {r4-r11, pc}

@ HALF: r0 where something is in this step, r1 in the last one, r2 0 for x and 4 for y: returns r0 half way. r4 DATA.
@ In a level the camera in between is on a whole pixel, up to half of one away from the middle. What stands still in the
@ world follows it, as the layers do. What moves with the camera, or less than a pixel on the screen, goes half way on
@ the screen instead: it would shake.
HALF:
    subs  r3, r0, r1
    bxeq  lr
    add   r1, r1, r0
    mov   r0, r1, asr #1
    add   r2, r2, r4
    ldr   r1, [r2, #CDX]
    subs  r1, r3, r1
    rsbmi r1, r1, #0
    cmp   r3, #0
    rsbmi r3, r3, #0
    cmp   r3, #0x1000
    movlt r3, #0x1000
    cmp   r1, r3
    ldrlt r1, [r2, #CORX]
    addlt r0, r0, r1
    bx    lr

@ ACTOR: r8 an object of a level that is about to be drawn half way, its memory already kept. Moving platforms and the
@ like send their faces themselves, from their place: those that drew no sprite and no model in the last step get the
@ place half way (+0x60 now, +0x70 in the last step; both are points of the game's own class).
ACTOR:
    push  {r5-r7, lr}
    ldr   r0, =0x02039208
    ldr   r1, [r8, #0x5C]
    ldr   r2, [r8, #0x6C]
    cmp   r1, r0
    cmpeq r2, r0
    popne {r5-r7, pc}
    ldr   r5, [r8, #0x60]
    ldr   r1, [r8, #0x70]
    ldr   r6, [r8, #0x64]
    ldr   r7, [r8, #0x74]
    cmp   r5, r1
    cmpeq r6, r7
    popeq {r5-r7, pc}
    sub   r0, r5, r1              @ further than MCUT: somewhere else
    sub   r2, r6, r7
    add   r0, r0, #MCUT
    add   r2, r2, #MCUT
    cmp   r0, #MCUT * 2
    cmpls r2, #MCUT * 2
    pophi {r5-r7, pc}
    ldr   r0, [r4, #SCUR + 4]
    ldr   r2, [r4, #SCUR + 12]
1:  subs  r0, r0, #1
    ldrpl r3, [r2], #16
    bmi   2f
    cmp   r3, r8
    bne   1b
    pop   {r5-r7, pc}
2:  ldr   r0, [r4, #MCUR + 4]
    ldr   r2, [r4, #MCUR + 12]
3:  subs  r0, r0, #1
    ldrpl r3, [r2], #72
    bmi   4f
    cmp   r3, r8
    bne   3b
    pop   {r5-r7, pc}
4:  mov   r0, r5
    mov   r2, #0
    bl    HALF
    str   r0, [r8, #0x60]
    mov   r0, r6
    mov   r1, r7
    mov   r2, #4
    bl    HALF
    str   r0, [r8, #0x64]
    pop   {r5-r7, pc}

@ CAMERA: r8 the camera, before it is drawn: notes the point it looks at (+0xD0, 3 words) and where it is (+0xE0), and
@ in MODE 1 puts it half way. In a level it goes on a whole pixel, as the game does, to the same side as the layers and
@ the sprites.
CAMERA:
    push  {r5-r7, r9, lr}
    add   r5, r8, #0xD0
    ldr   r6, =DATA + CAMNOW
    ldr   r7, =DATA + CAMLAST
    ldr   r3, [r4, #CAMID]
    sub   r3, r3, #0x13C          @ 0: a level
    mov   r9, #6
1:  ldr   r0, [r6]                @ note of the last step
    ldr   r1, [r5]
    str   r0, [r7], #4
    str   r1, [r6], #4
    ldr   r2, [r4, #MODE]
    cmp   r2, #1
    bne   3f
    subs  r2, r1, r0
    rsbmi r2, r2, #0
    cmp   r2, #MCUT
    bhi   3f
    add   r0, r0, r1
    mov   r0, r0, asr #1
    cmp   r3, #0
    bne   4f
    cmp   r9, #6
    cmpne r9, #3
    beq   2f
    cmp   r9, #5
    cmpne r9, #2
    bne   3f
    bic   r0, r0, #0xFF           @ y goes up: down to the pixel
    bic   r0, r0, #0xF00
    b     4f
2:  add   r0, r0, #0xF00          @ x: up to the pixel
    add   r0, r0, #0xFF
    bic   r0, r0, #0xFF
    bic   r0, r0, #0xF00
4:  str   r0, [r5]
3:  add   r5, r5, #4
    cmp   r9, #4
    addeq r5, r5, #4
    subs  r9, r9, #1
    bne   1b
    add   r5, r8, #0xD0           @ how much x and y moved, and how far from the exact half they are drawn
    ldr   r6, =DATA + CAMNOW
    add   r7, r4, #CORX
    mov   r9, #2
5:  ldr   r0, [r6], #4
    ldr   r1, [r6, #CAMLAST - CAMNOW - 4]
    ldr   r2, [r5], #4
    add   r3, r0, r1
    sub   r2, r2, r3, asr #1
    sub   r0, r0, r1
    add   r3, r2, #0x1000
    cmp   r3, #0x2000             @ (not put half way: too far)
    movhi r2, #0
    movhi r0, #0
    str   r0, [r7, #CDX - CORX]
    str   r2, [r7], #4
    subs  r9, r9, #1
    bne   5b
    pop   {r5-r7, r9, pc}
CAMBACK:
    push  {r5, r6, lr}
    add   r5, r8, #0xD0
    ldr   r6, =DATA + CAMNOW
    ldmia r6, {r0-r3, r6, r12}
    stmia r5!, {r0-r2}
    add   r5, r5, #4
    stmia r5!, {r3, r6, r12}
    pop   {r5, r6, pc}

@ BGNOTE: the place of the layers. 16 words in 0x02085BE4 (y, x, x and y shake: four layers each); 8 halves in
@ 0x02085BC4 (y and x of the point they are scaled around) and the matrices of layers 2 and 3, which the pointers in
@ 0x02085BD4 give, for when the camera goes far. Keeps the last step's. And which table of lines is new (TABLES).
BGNOTE:
    push  {r4-r8, lr}
    ldr   r0, =DATA + BGNOW
    ldr   r1, =DATA + BGLAST
    mov   r2, #112
    bl    COPY
    ldr   r0, =0x02085BE4
    ldr   r1, =DATA + BGNOW
    mov   r2, #64
    bl    COPY
    ldr   r0, =0x02085BC4
    mov   r2, #16
    bl    COPY                    @ (COPY leaves r0 and r1 after what it did)
    ldr   r4, [r0, #8]
    ldr   r5, [r0, #12]
    movs  r0, r4
    mov   r2, #16
    addeq r1, r1, #16
    blne  COPY
    movs  r0, r5
    mov   r2, #16
    blne  COPY
    ldr   r0, =DATA
    ldr   r1, [r0, #CAMID]
    ldr   r2, =0x13C              @ the map has none
    cmp   r1, r2
    ldr   r1, =0x020CAC94
    ldreqb r1, [r1]
    movne r1, #0
    ldr   r2, [r0, #TLAST]
    str   r1, [r0, #TLAST]
    cmp   r1, r2
    moveq r1, #0
    str   r1, [r0, #TNEW]
    mov   r1, #0                  @ until the camera is drawn
    str   r1, [r0, #CDX]
    str   r1, [r0, #CDY]
    str   r1, [r0, #CORX]
    str   r1, [r0, #CORY]
    pop   {r4-r8, pc}

@ BGHALF: writes the layers' registers with the half way place.
BGHALF:
    push  {r4-r8, lr}
    ldr   r5, =DATA + BGNOW
    ldr   r6, =DATA + BGLAST
    ldr   r7, =0x02085BE4
    mov   r4, #4
1:  ldr   r0, [r5, #0x10]         @ x of the two steps, in pixels as the game takes them
    ldr   r1, [r5, #0x20]
    add   r0, r0, r1
    ldr   r1, [r6, #0x10]
    ldr   r2, [r6, #0x20]
    add   r1, r1, r2
    bl    MEAN
    str   r0, [r7, #0x10]
    ldr   r0, [r5]
    ldr   r1, [r5, #0x30]
    add   r0, r0, r1
    ldr   r1, [r6]
    ldr   r2, [r6, #0x30]
    add   r1, r1, r2
    bl    MEAN
    str   r0, [r7]
    mov   r0, #0
    str   r0, [r7, #0x20]
    str   r0, [r7, #0x30]
    add   r5, r5, #4
    add   r6, r6, #4
    add   r7, r7, #4
    subs  r4, r4, #1
    bne   1b
    add   r5, r5, #48             @ the points
    add   r6, r6, #48
    ldr   r7, =0x02085BC4
    mov   r4, #8
2:  ldrsh r0, [r5], #2
    ldrsh r1, [r6], #2
    mov   r0, r0, lsl #12
    mov   r1, r1, lsl #12
    bl    MEAN
    mov   r0, r0, asr #12
    strh  r0, [r7], #2
    subs  r4, r4, #1
    bne   2b
    ldr   r7, =0x02085BDC         @ the matrices
    ldr   r8, =DATA + BGMTX
    mov   r2, r8
    mov   r4, #8
3:  ldr   r0, [r5], #4
    ldr   r1, [r6], #4
    add   r0, r0, r1
    mov   r0, r0, asr #1
    str   r0, [r2], #4
    subs  r4, r4, #1
    bne   3b
    ldmia r7, {r4, r5}
    cmp   r4, #0
    strne r8, [r7]
    cmp   r5, #0
    addne r8, r8, #16
    strne r8, [r7, #4]
    ldr   r12, =0x0200738C
    blx   r12
    stmia r7, {r4, r5}
    ldr   r0, =DATA + BGNOW
    ldr   r1, =0x02085BE4
    mov   r2, #64
    bl    COPY
    ldr   r1, =0x02085BC4
    mov   r2, #16
    bl    COPY
    pop   {r4-r8, pc}

@ MEAN: r0 this step's place, r1 the last one's: half way, up to the pixel. r0 again if too far.
MEAN:
    mov   r2, r0, asr #12
    mov   r1, r1, asr #12
    subs  r3, r2, r1
    rsbmi r3, r3, #0
    cmp   r3, #SCUT
    bxgt  lr
    add   r0, r1, r2
    add   r0, r0, #1
    mov   r0, r0, asr #1
    mov   r0, r0, lsl #12
    bx    lr

@ TABLES: the two layers that wave have a place for each line, sent by the VBlank's interrupt from one of two tables, new
@ each step. While it runs, the one it takes is the mean of both. TABLEBACK puts it back.
TABLES:
    push  {r4-r10, lr}
    ldr   r4, =DATA
    mov   r0, #0
    str   r0, [r4, #TABP]
    str   r0, [r4, #TABP + 4]
    ldr   r5, [r4, #TNEW]         @ 0: none, or the same as in the last step (paused); 1 or 2: the one of this step
    cmp   r5, #0
    popeq {r4-r10, pc}
    ldr   r6, =0x020CAD18         @ x of layer 1: 192 halves. Table 1, table 2
    ldr   r7, =0x020CAD34
    ldr   r0, [r6]
    ldr   r1, [r7]
    cmp   r0, #0
    cmpne r1, #0
    beq   2f
    cmp   r5, #1
    movne r6, r7
    ldr   r2, [r6]
    str   r6, [r4, #TABP]
    str   r2, [r4, #TABP + 8]
    ldr   r3, =TAB
    str   r3, [r6]
    mov   r8, #192
1:  ldrh  r2, [r0], #2
    ldrh  r7, [r1], #2
    sub   r9, r2, r7              @ they go around at 512
    mov   r9, r9, lsl #23
    add   r2, r7, r9, asr #24
    strh  r2, [r3], #2
    subs  r8, r8, #1
    bne   1b
2:  ldr   r6, =0x020CAD20         @ x of layer 3: 192 words
    ldr   r7, =0x020CAD1C
    ldr   r0, [r6]
    ldr   r1, [r7]
    cmp   r0, #0
    cmpne r1, #0
    beq   4f
    cmp   r5, #1
    movne r6, r7
    ldr   r2, [r6]
    str   r6, [r4, #TABP + 4]
    str   r2, [r4, #TABP + 12]
    ldr   r3, =TAB + 0x180
    str   r3, [r6]
    mov   r8, #192
3:  ldr   r2, [r0], #4
    ldr   r7, [r1], #4
    sub   r9, r2, r7
    add   r10, r9, #0x1000
    cmp   r10, #0x2000
    addls r2, r7, r9, asr #1
    str   r2, [r3], #4
    subs  r8, r8, #1
    bne   3b
4:  ldr   r0, =TAB                @ DMA reads memory, not the cache
    mov   r1, #0x480
5:  mcr   p15, 0, r0, c7, c10, 1
    add   r0, r0, #32
    subs  r1, r1, #32
    bne   5b
    mcr   p15, 0, r1, c7, c10, 4
    pop   {r4-r10, pc}
TABLEBACK:
    ldr   r0, =DATA + TABP
    ldmia r0, {r0-r3}
    cmp   r0, #0
    strne r2, [r0]
    cmp   r1, #0
    strne r3, [r1]
    bx    lr
@ DIVWAIT: end of 0x01FF8000 (was `bx lr`), which gives a thread its division and root back when it goes on: they start
@ again. If it had already seen them ready it read them half done: a wrong number, seen as one picture with the camera
@ far away. Now it goes on when they are ready. r1: the control register of the root.
DIVWAIT:
    ldrh  r0, [r1, #-0x30]
    ldrh  r2, [r1]
    orr   r0, r0, r2
    tst   r0, #0x8000
    bne   DIVWAIT
    bx    lr
    .ltorg
