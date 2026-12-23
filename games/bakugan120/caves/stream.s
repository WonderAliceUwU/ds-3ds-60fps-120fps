@ The 3D of a step is written down instead of sent: the words of the geometry FIFO, in order. A display list is
@ three words: DLMARK, address, length in words. Matrix commands are also sent at once, because the game reads
@ matrices back during its logic. Marks (key, position) say which model each part belongs to.
@
@ A stream: +0 words, +4 marks, +8 display lists, +12 projections (their places at +STRPROJ), +0x10 marks (key, first word), +MAXSEG*8 positions of the
@ display lists, then the words.
STREAM_NEW:
    push  {r4, lr}
    ldr   r0, [r4, #CUR]
    ldr   r1, [r4, #PREV]
    cmp   r0, #0
    ldreq r1, =STREAMA
    ldreq r0, =STREAMB
    str   r1, [r4, #CUR]
    str   r0, [r4, #PREV]
    mov   r2, #0
    str   r2, [r1, #4]
    str   r2, [r1, #8]
    str   r2, [r1, #12]
    str   r2, [r4, #SENT]
    add   r0, r1, #STRWORDS
    str   r0, [r4, #WP]
    ldr   r2, =MAXWORDS*4 - 0x1000
    add   r2, r0, r2
    str   r2, [r4, #WEND]
    mov   r0, #1
    str   r0, [r4, #REC3]
    mov   r0, #0
    bl    MARK
    pop   {r4, pc}

STREAM_END:
    ldr   r0, [r4, #CUR]
    ldr   r1, [r4, #WP]
    sub   r1, r1, r0
    sub   r1, r1, #STRWORDS
    lsr   r1, r1, #2
    str   r1, [r0]
    mov   r1, #0
    str   r1, [r4, #REC3]
    bx    lr

@ r0 = key. Changes r0-r3, r12.
MARK:
    ldr   r12, =DATA
    ldr   r1, [r12, #CUR]
    ldr   r2, [r1, #4]
    cmp   r2, #MAXSEG
    bxhs  lr
    add   r3, r2, #1
    str   r3, [r1, #4]
    ldr   r3, [r12, #WP]
    sub   r3, r3, r1
    sub   r3, r3, #STRWORDS
    lsr   r3, r3, #2
    add   r1, r1, r2, lsl #3
    str   r0, [r1, #0x10]
    str   r3, [r1, #0x14]
    bx    lr

@ Too much for the buffer (never seen): send what there is and go on as the original for this step.
OVERFLOW:
    push  {r0-r11, lr}
    ldr   r4, =DATA
    bl    STREAM_END
    bl    STREAM_REAL
    mov   r0, #1
    str   r0, [r4, #SENT]
    pop   {r0-r11, pc}

@ MODEL: entry of 0x02029174 (draw a model; r0 = the object: a card drawn 7 times is 7 marks with the same key).
MODEL:
    ldr   r12, =DATA
    ldr   r12, [r12, #REC3]
    cmp   r12, #0
    beq   1f
    push  {r0-r3, lr}
    bl    MARK
    pop   {r0-r3, lr}
1:  push  {r4-r6, lr}              @ the instruction replaced
    ldr   r12, =0x02029178
    bx    r12

@ OPN: entry of 0x01FF93D8 (r0 = command word, r1 = its parameters, r2 = how many words).
OPN:
    ldr   r12, =DATA
    ldr   r3, [r12, #REC3]
    cmp   r3, #0
    bne   1f
opn_game:
    push  {r4-r6, lr}
    ldr   r12, =0x01FF93DC
    bx    r12
1:  push  {r4, r5}
    ldr   r3, [r12, #WP]
    ldr   r4, [r12, #WEND]
    add   r5, r3, r2, lsl #2
    cmp   r5, r4
    bcs   opn_over
    push  {r1, r2}
    str   r0, [r3], #4
    ldr   r4, =0x17101610          @ the scene's matrices: mode, projection, ...
    cmp   r0, r4
    bne   2f
    ldr   r4, [r12, #CUR]
    ldr   r5, [r4, #12]
    cmp   r5, #16
    bcs   2f
    add   r5, r5, #1
    str   r5, [r4, #12]
    add   r4, r4, r5, lsl #2
    add   r5, r3, #4
    str   r5, [r4, #STRPROJ-4]
2:  subs  r2, r2, #1
    ldrpl r5, [r1], #4
    strpl r5, [r3], #4
    bpl   2b
    str   r3, [r12, #WP]
    pop   {r1, r2}
    ldr   r4, =0xE0E0E0E0          @ only matrices go out at once: a vertex would make a polygon even here
    tst   r0, r4
    pop   {r4, r5}
    beq   opn_game
    bx    lr
opn_over:
    pop   {r4, r5}
    push  {r0-r2, lr}
    bl    OVERFLOW
    pop   {r0-r2, lr}
    b     opn_game

@ SENDDL: entry of 0x01FF9328 (r0 = display list, r1 = bytes).
SENDDL:
    ldr   r12, =DATA
    ldr   r3, [r12, #REC3]
    cmp   r3, #0
    beq   1f
    ldr   r3, [r12, #WP]
    ldr   r2, [r12, #WEND]
    cmp   r3, r2
    bcs   2f
    push  {r4, r5}
    cmp   r1, #0x100               @ a short one is copied: the game builds those in places that it uses again
    bcs   4f
3:  subs  r1, r1, #4
    ldrpl r4, [r0], #4
    strpl r4, [r3], #4
    bpl   3b
    str   r3, [r12, #WP]
    pop   {r4, r5}
    bx    lr
4:  ldr   r4, [r12, #CUR]
    ldr   r5, [r4, #8]
    cmp   r5, #MAXDL
    popcs {r4, r5}
    bcs   2f
    mov   r2, #DLMARK
    str   r2, [r3]
    str   r0, [r3, #4]
    lsr   r2, r1, #2
    str   r2, [r3, #8]
    add   r2, r4, #STRDL
    str   r3, [r2, r5, lsl #2]
    add   r5, r5, #1
    str   r5, [r4, #8]
    add   r3, r3, #12
    str   r3, [r12, #WP]
    pop   {r4, r5}
    bx    lr
2:  push  {r0, r1, r2, lr}
    bl    OVERFLOW
    pop   {r0, r1, r2, lr}
1:  push  {r3, r4, r5, lr}
    ldr   r12, =0x01FF932C
    bx    r12

@ BLOCK: the calls to 0x01FF9528 (r0 = words, r1 = FIFO, r2 = bytes) of the billboards: sent and written down.
BLOCK:
    ldr   r12, =DATA
    ldr   r3, [r12, #REC3]
    cmp   r3, #0
    beq   2f
    ldr   r3, [r12, #WP]
    push  {r4}
1:  subs  r2, r2, #4
    ldrpl r4, [r0], #4
    strpl r4, [r1]
    strpl r4, [r3], #4
    bpl   1b
    str   r3, [r12, #WP]
    pop   {r4}
    bx    lr
2:  ldr   r12, =0x01FF9528
    bx    r12

@ W_rn: `str rn, [r1]` of the billboards (r1 = FIFO): sent and written down. Every register is kept.
.macro WORDOUT name, reg
\name:
    str   \reg, [r1]
    push  {r0-r3, r12, lr}
    mov   r0, \reg
    bl    ADDWORD
    pop   {r0-r3, r12, pc}
.endm
    WORDOUT W_R0, r0
    WORDOUT W_R2, r2
    WORDOUT W_R3, r3
ADDWORD:
    ldr   r12, =DATA
    ldr   r3, [r12, #REC3]
    cmp   r3, #0
    ldrne r3, [r12, #WP]
    strne r0, [r3], #4
    strne r3, [r12, #WP]
    bx    lr

@ SKIN: site 0x01FFC7EC (`ldr r1, =0x04000440` near the end of the library's mix of joints): the game loads the mixed
@ matrices straight into the display. Write down what is left of all its reading back: both matrices and where they go.
SKIN:
    push  {r0, r2-r7, lr}
    ldr   r12, =DATA
    ldr   r3, [r12, #REC3]
    cmp   r3, #0
    beq   3f
    add   r4, sp, #32              @ the caller's frame: matrix for directions +0xE0, for places +0xB0, command at [[+0]]
    ldr   r3, [r12, #WP]
    ldr   r5, [r12, #WEND]
    cmp   r3, r5
    bcs   3f
    ldr   r7, =0x1710              @ mode, load 4x3
    mov   r5, #2
    add   r6, r4, #0xE0
    bl    skinm
    mov   r5, #1
    add   r6, r4, #0xB0
    bl    skinm
    ldr   r7, =0x1310              @ mode, store
    mov   r5, #2
    ldr   r0, [r4]
    ldr   r0, [r0]
    ldrb  r0, [r0, #1]
    stmia r3!, {r5}
    str   r7, [r3, #-4]
    stmia r3!, {r5}
    stmia r3!, {r0}
    str   r3, [r12, #WP]
3:  ldr   r1, =0x04000440
    pop   {r0, r2-r7, pc}
skinm:
    str   r7, [r3], #4
    str   r5, [r3], #4
    mov   r2, #12
1:  ldr   r0, [r6], #4
    str   r0, [r3], #4
    subs  r2, r2, #1
    bne   1b
    bx    lr
    .ltorg

@ r0 = words, r2 = how many, r1 = FIFO. Changes r0, r2, r3, r12. In blocks of 24 words, each when the FIFO is
@ less than half full: a fast ARM9 that keeps writing to a full one loses commands in the emulator.
SENDW:
    push  {r4-r9}
1:  ldr   r3, [r1, #0x200]         @ GXSTAT
    tst   r3, #0x02000000
    beq   1b
    subs  r2, r2, #24
    bmi   2f
    ldmia r0!, {r3-r9, r12}
    stmia r1, {r3-r9, r12}
    ldmia r0!, {r3-r9, r12}
    stmia r1, {r3-r9, r12}
    ldmia r0!, {r3-r9, r12}
    stmia r1, {r3-r9, r12}
    b     1b
2:  add   r2, r2, #24
3:  subs  r2, r2, #1
    ldrpl r3, [r0], #4
    strpl r3, [r1]
    bpl   3b
    pop   {r4-r9}
    bx    lr

@ Send the stream as it was written.
STREAM_REAL:
    push  {r4-r9, lr}
    ldr   r5, [r4, #CUR]
    ldr   r6, [r5, #8]             @ display lists left
    add   r7, r5, #STRDL
    add   r8, r5, #STRWORDS        @ next word
    ldr   r1, =0x04000400
1:  subs  r6, r6, #1
    bmi   2f
    ldr   r9, [r7], #4
    mov   r0, r8
    sub   r2, r9, r8
    lsr   r2, r2, #2
    bl    SENDW
    ldr   r0, [r9, #4]
    ldr   r2, [r9, #8]
    bl    SENDW
    add   r8, r9, #12
    b     1b
2:  ldr   r2, [r5]
    add   r0, r5, #STRWORDS
    add   r2, r0, r2, lsl #2
    sub   r2, r2, r8
    lsr   r2, r2, #2
    mov   r0, r8
    bl    SENDW
    pop   {r4-r9, pc}

@ Send the stream half way from the previous one. Each model is matched by its key; while the commands are the
@ same, matrices and vertices are the average of both. From the first difference on, the current ones.
@ r4 = DATA, r5 = next word, r6 = end of the model, r7 = the same place in the previous stream (0 = none),
@ r8 = end there, r9 = mark, r10 = last mark matched, r11 = FIFO.
STREAM_HALF:
    push  {r4-r11, lr}
    ldr   r0, [r4, #SENT]
    cmp   r0, #0
    popne {r4-r11, pc}
    ldr   r0, [r4, #SWAPREQ]       @ nothing to show: a second copy would pile up
    cmp   r0, #0
    popeq {r4-r11, pc}
    mov   r0, #0
    str   r0, [r4, #TURNN]
    ldr   r11, =0x04000400
    mov   r9, #0
    mov   r10, #0
seg:
    ldr   r3, [r4, #CUR]
    ldr   r0, [r3, #4]
    cmp   r9, r0
    popcs {r4-r11, pc}
    add   r1, r3, r9, lsl #3
    ldr   r2, [r1, #0x10]          @ key
    ldr   r5, [r1, #0x14]
    add   r9, r9, #1
    cmp   r9, r0
    ldrcc r6, [r1, #0x1C]
    ldrcs r6, [r3]
    add   r3, r3, #STRWORDS
    add   r5, r3, r5, lsl #2
    add   r6, r3, r6, lsl #2
    mov   r7, #0
    ldr   r0, [r4, #MIX]
    cmp   r0, #0
    beq   words
    ldr   r3, [r4, #CUR]           @ a model drawn several times (cards) is matched in order: only if
    bl    COUNT                    @ there are as many as before
    mov   r1, r12
    ldr   r3, [r4, #PREV]
    bl    COUNT
    cmp   r1, r12
    bne   words
    ldr   r0, [r3, #4]
    mov   r1, r0                   @ look from the last one matched, all around
1:  subs  r1, r1, #1
    bmi   words
    cmp   r10, r0
    movcs r10, #0
    add   r12, r3, r10, lsl #3
    ldr   r7, [r12, #0x10]
    add   r10, r10, #1
    cmp   r7, r2
    mov   r7, #0
    bne   1b
    ldr   r7, [r12, #0x14]
    cmp   r10, r0
    ldrcc r8, [r12, #0x1C]
    ldrcs r8, [r3]
    add   r3, r3, #STRWORDS
    add   r7, r3, r7, lsl #2
    add   r8, r3, r8, lsl #2
words:
    cmp   r5, r6
    bcs   seg
    cmp   r7, #0
    beq   1f
    cmp   r7, r8
    movcs r7, #0
1:  ldr   r2, [r5], #4
    cmp   r2, #DLMARK
    beq   list
    cmp   r7, #0
    beq   2f
    ldr   r0, [r7], #4
    cmp   r0, r2
    movne r7, #0
2:  str   r2, [r11]
command:                           @ r2 = commands left in the word
    ands  r3, r2, #0xFF
    beq   next
    cmp   r3, #0x24
    bne   1f
    cmp   r7, #0
    bne   small
1:  cmp   r3, #0x10                @ which matrix the next ones change
    ldreq r0, [r5]
    streq r0, [r4, #MODE]
    ldr   r0, =ARGS
    cmp   r3, #0x73
    ldrccb r3, [r0, r3]
    movcs r3, #0
    and   r12, r3, #0x3F           @ parameters
    cmp   r7, #0
    beq   copy
    ands  r3, r3, #0xC0
    beq   copyp
    cmp   r3, #0x80
    push  {r2}
    beq   points
    bhi   mat
    bl    AVGWORDS
    b     3f
mat:
    bl    MATRIX
    b     3f
points:
    bl    POINT
3:  pop   {r2}
    b     next
small:                             @ a vertex of three signed 10 bit parts
    ldr   r0, [r5], #4
    ldr   r1, [r7], #4
    push  {r2, r4, r6}
    mov   r6, #0
    mov   r4, #3
1:  lsl   r2, r0, #22
    lsl   r3, r1, #22
    asr   r2, r2, #22
    sub   r3, r2, r3, asr #22
    sub   r2, r2, r3, asr #1
    lsl   r2, r2, #22
    orr   r6, r2, r6, lsr #10
    lsr   r0, r0, #10
    lsr   r1, r1, #10
    subs  r4, r4, #1
    bne   1b
    lsr   r6, r6, #2
    str   r6, [r11]
    pop   {r2, r4, r6}
    b     next
copyp:
    add   r7, r7, r12, lsl #2
copy:
    subs  r12, r12, #1
    ldrpl r0, [r5], #4
    strpl r0, [r11]
    bpl   copy
next:
    lsrs  r2, r2, #8
    bne   command
    b     words
list:
    cmp   r7, #0
    beq   1f
    ldr   r0, [r7], #12
    cmp   r0, r2
    movne r7, #0
1:  ldmia r5!, {r0, r2}
    mov   r1, r11
    bl    SENDW
    b     words

@ r12 = how many models of the stream r3 have the key r2. Changes r0.
COUNT:
    push  {r1, r3}
    ldr   r0, [r3, #4]
    add   r3, r3, #0x10
    mov   r12, #0
1:  subs  r0, r0, #1
    ldrpl r1, [r3], #8
    popmi {r1, r3}
    bxmi  lr
    cmp   r1, r2
    addeq r12, r12, #1
    b     1b

@ r12 words, average of both. Changes r0, r1, r12. A place (3 words, the last ones of a 4x3 matrix) that is more than
@ 64 away did not move there: then all is the current one.
AVGWORDS:
    cmp   r12, #0
    bxeq  lr
    cmp   r12, #3
    cmpne r12, #12
    bne   1f
    push  {r2, r3}
    add   r3, r12, #-3
    lsl   r3, r3, #2
2:  ldr   r0, [r5, r3]
    ldr   r1, [r7, r3]
    subs  r0, r0, r1
    rsbmi r0, r0, #0
    cmp   r0, #0x40000
    bcs   far
    add   r3, r3, #4
    cmp   r3, r12, lsl #2
    bne   2b
    pop   {r2, r3}
1:
AVGALL:
    ldr   r0, [r5], #4
    ldr   r1, [r7], #4
    sub   r1, r0, r1
    sub   r0, r0, r1, asr #1
    str   r0, [r11]
    subs  r12, r12, #1
    bne   AVGALL
    bx    lr

far:
    pop   {r2, r3}
    add   r7, r7, r12, lsl #2
1:  ldr   r0, [r5], #4
    str   r0, [r11]
    subs  r12, r12, #1
    bne   1b
    bx    lr

@ A matrix of r12 words (16: 4x4, 12: 4x3, 9: 3x3) of the command in the low byte of r2. The average of two
@ directions far apart is squashed, so:
@ - the turn of a part (0x19, 0x1A, without scale) of 10 to 100 degrees goes half way exactly (HALFTURN): the ball
@   turns up to 70 degrees in a step, and an average would make it 18% smaller in every second picture;
@ - any other that turned more than 60 degrees or changed its length a lot keeps its current axes.
MATRIX:
    push  {r2-r4, r6, r8-r10, lr}
    mov   r10, r12
    ldr   r0, [r4, #MODE]
    cmp   r0, #3
    beq   texture
    mov   r1, #0
    str   r1, [r4, #TURNSUM]
    and   r0, r2, #0xFF            @ TURNKIND: 1 = far, 2 = not a plain turn
    cmp   r0, #0x19
    cmpne r0, #0x1A
    movne r1, #2
    str   r1, [r4, #TURNKIND]
    cmp   r12, #16
    moveq r9, #4                   @ words per row
    movne r9, #3
    mov   r8, #0                   @ row
1:  mul   r0, r8, r9
    add   r1, r5, r0, lsl #2
    add   r2, r7, r0, lsl #2
    push  {r5, r7, r8-r10}
    ldmia r1, {r3, r4, r5}
    ldmia r2, {r6, r7, r8}
    smull r0, r9, r3, r6           @ a.b
    smlal r0, r9, r4, r7
    smlal r0, r9, r5, r8
    lsl   r9, r9, #18              @ all three in units of 2^14 (1.0 is 1024)
    orr   r9, r9, r0, lsr #14
    smull r0, r10, r3, r3          @ a.a
    smlal r0, r10, r4, r4
    smlal r0, r10, r5, r5
    lsl   r10, r10, #18
    orr   r10, r10, r0, lsr #14
    smull r0, r12, r6, r6          @ b.b
    smlal r0, r12, r7, r7
    smlal r0, r12, r8, r8
    lsl   r12, r12, #18
    orr   r12, r12, r0, lsr #14
    ldr   r4, =DATA
    ldr   r0, [r4, #TURNSUM]
    add   r0, r0, r9
    str   r0, [r4, #TURNSUM]
    ldr   r3, [r4, #TURNKIND]
    sub   r0, r10, #1000
    cmp   r0, #48
    subls r0, r12, #1000
    cmpls r0, #48
    orrhi r3, r3, #2
    cmp   r10, r12
    movcc r10, r12
    cmp   r10, r9, lsl #1          @ max(a.a, b.b) > 2 a.b
    orrgt r3, r3, #1
    str   r3, [r4, #TURNKIND]
    pop   {r5, r7, r8-r10}
    add   r8, r8, #1
    cmp   r8, #3
    bne   1b
    ldr   r4, =DATA
    mov   r12, r10
    ldr   r3, [r4, #TURNKIND]
    ldr   r0, [r4, #TURNSUM]       @ 1 + 2 cos(turn)
    tst   r3, #2
    bne   2f
    ldr   r1, =3041                @ 10 degrees
    cmp   r0, r1
    bge   8f
    mov   r1, #3072
    sub   r1, r1, r0               @ (grows with the square of the turn)
    mov   r9, r1
    bl    LASTTURN
    cmp   r9, r1, lsl #2           @ over twice the turn of the step before: not turning, a movement that starts again
    bhi   turned                   @ (rays of light that turn 44 degrees back once a second, seen as a flash)
    ldr   r0, [r4, #TURNSUM]
    ldr   r1, =668                 @ 100 degrees
    cmp   r0, r1
    blt   turned
    bl    HALFTURN
    pop   {r2-r4, r6, r8-r10, pc}
8:  mov   r1, #3072
    subs  r1, r1, r0
    movmi r1, #0
    bl    LASTTURN
2:  tst   r3, #1
    bne   turned
    bl    AVGWORDS
    pop   {r2-r4, r6, r8-r10, pc}
texture:                           @ a drawing that slides goes back to its start: half way of that would be a flash
    mov   r8, #0
1:  ldr   r0, [r5, r8]
    ldr   r1, [r7, r8]
    subs  r0, r0, r1
    rsbmi r0, r0, #0
    cmp   r0, #0x80000
    bcs   turned
    add   r8, r8, #4
    cmp   r8, r12, lsl #2
    bne   1b
    bl    AVGALL
    pop   {r2-r4, r6, r8-r10, pc}
turned:
    cmp   r10, #12                 @ 4x3: the place is still the average
    moveq r12, #9
    movne r12, r10
    add   r7, r7, r12, lsl #2
2:  ldr   r0, [r5], #4
    str   r0, [r11]
    subs  r12, r12, #1
    bne   2b
    cmp   r10, #12
    moveq r12, #3
    bleq  AVGWORDS
    pop   {r2-r4, r6, r8-r10, pc}

@ Turns of the last step, by the order of the matrices: r1 = this one's; returns the last one's in r1. Changes r0, r2.
LASTTURN:
    ldr   r0, [r4, #TURNN]
    ldr   r2, =TURNS
    add   r2, r2, r0, lsl #1
    cmp   r0, #255
    addcc r0, r0, #1
    str   r0, [r4, #TURNN]
    ldrh  r0, [r2]
    strh  r1, [r2]
    mov   r1, r0
    bx    lr

@ The turn half way between two. Their average M is the turn R squashed by c = cos(half of the turn) across the axis,
@ and then R = (c M + cof M) / (c (1 + c)), cof M = the cross products of its rows. r0 = 1 + 2 cos(turn) (1.0 is 1024),
@ r10 = words (the last 3 of 12 are the place).
HALFTURN:
    push  {r4, r10, lr}
    sub   sp, sp, #72              @ M, cof M
    add   r8, r0, #1024            @ c * c = (1 + this) / 4, 1.0 is 4096
    lsl   r8, r8, #12
    mov   r9, #0                   @ r9 = c
    mov   r3, #0x1000
1:  add   r0, r9, r3
    mul   r1, r0, r0
    cmp   r1, r8
    movls r9, r0
    lsrs  r3, r3, #1
    bne   1b
    mov   r3, #0
2:  ldr   r0, [r5], #4
    ldr   r1, [r7], #4
    sub   r1, r0, r1
    sub   r0, r0, r1, asr #1
    str   r0, [sp, r3]
    add   r3, r3, #4
    cmp   r3, #36
    bne   2b
    push  {r5, r7}
    add   r12, sp, #8
    add   r0, r12, #12
    add   r1, r12, #24
    add   r2, r12, #36
    bl    cross
    add   r0, r12, #24
    mov   r1, r12
    add   r2, r12, #48
    bl    cross
    mov   r0, r12
    add   r1, r12, #12
    add   r2, r12, #60
    bl    cross
    ldmia r12, {r0, r1, r2}        @ a mirrored part: the products point the other way
    ldr   r3, [r12, #36]
    ldr   r4, [r12, #40]
    ldr   r6, [r12, #44]
    asr   r3, r3, #12
    asr   r4, r4, #12
    asr   r6, r6, #12
    mul   r8, r0, r3
    mla   r8, r1, r4, r8
    mla   r8, r2, r6, r8
    add   r0, r9, #0x1000          @ r2 = 2^26 / (c (1 + c))
    mul   r1, r0, r9
    lsr   r1, r1, #12
    mov   r2, #0
    mov   r3, #0x4000
    mov   r0, #0x4000000
3:  add   r4, r2, r3
    mul   r5, r4, r1
    cmp   r5, r0
    movls r2, r4
    lsrs  r3, r3, #1
    bne   3b
    mov   r3, #9
4:  ldr   r0, [r12], #4
    ldr   r1, [r12, #32]
    mul   r4, r0, r9
    cmp   r8, #0
    addge r4, r4, r1
    sublt r4, r4, r1
    asr   r4, r4, #10
    mul   r0, r4, r2
    add   r0, r0, #0x8000
    asr   r0, r0, #16
    str   r0, [r11]
    subs  r3, r3, #1
    bne   4b
    pop   {r5, r7}
    add   sp, sp, #72
    pop   {r4, r10, lr}
    cmp   r10, #12
    bxne  lr
    mov   r12, #3
    b     AVGWORDS
cross:                             @ [r2] = [r0] x [r1], 1.0 is 2^24. Changes r0-r7
    push  {r8, r9}
    ldmia r0, {r3, r4, r5}
    ldmia r1, {r6, r7, r8}
    mul   r0, r4, r8
    mul   r1, r5, r7
    sub   r0, r0, r1
    str   r0, [r2]
    mul   r0, r5, r6
    mul   r1, r3, r8
    sub   r0, r0, r1
    str   r0, [r2, #4]
    mul   r0, r3, r7
    mul   r1, r4, r6
    sub   r0, r0, r1
    str   r0, [r2, #8]
    pop   {r8, r9}
    bx    lr
    .ltorg

@ Vertices: r12 words of two signed halves each.
POINT:
    push  {r2, r3, lr}
1:  ldr   r0, [r5], #4
    ldr   r1, [r7], #4
    asr   r2, r0, #16
    sub   r3, r2, r1, asr #16
    sub   r2, r2, r3, asr #1
    lsl   r0, r0, #16
    lsl   r1, r1, #16
    asr   r0, r0, #16
    sub   r3, r0, r1, asr #16
    sub   r0, r0, r3, asr #1
    lsl   r0, r0, #16
    lsr   r0, r0, #16
    orr   r0, r0, r2, lsl #16
    str   r0, [r11]
    subs  r12, r12, #1
    bne   1b
    pop   {r2, r3, pc}
    .ltorg

@ Per command: parameters, and how to go half way: +0x40 average, +0x80 two halves (vertices), +0xC0 matrix.
ARGS:
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 1,0,1,1,1,0,0xD0,0xCC,0xD0,0xCC,0xC9,0x43,0x43,0,0,0
    .byte 1,1,1,0x82,1,0x81,0x81,0x81,1,1,1,1,0,0,0,0
    .byte 1,1,1,1,32,0,0,0,0,0,0,0,0,0,0,0
    .byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 3,2,1,0
    .align 2
