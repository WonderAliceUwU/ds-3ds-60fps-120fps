@ The 2D of both screens half way between two steps: sprites (OAM) and the offsets of the backgrounds. It is one place
@ for every menu, window and the whole upper screen, because the game has one: its two sprite managers build the list of
@ sprites at the end of each step, and all changes of registers wait in a queue for the VBlank.
@
@   end of the logic   OAMB: the game's list, and a second one with every sprite half way
@   VBlank SV+1        the game's queue shows its list; TAIL puts the second one over it, and the offsets half way
@   VBlank SV+2        TAIL puts the game's own back
@
@ A block per screen, at FLAT and FLAT + FLATSIZE: records in use, number of the last build, where to search from, affine
@ matrices to mix, records (object; x, y; its last move x, y, first entry, entries; build, class), the half way list,
@ the list of the step before.

@ OAMB: hook at 0x020292A0, builds the list of a manager (+4 = entries, +8 = list, +0x408 = objects, next at +0x44).
@ r0 = manager.
OAMB:
    ldr   r12, =DATA
    ldr   r12, [r12, #HZ]
    cmp   r12, #0
    beq   OAMB0
    push  {r4-r11, lr}
    mov   r4, r0
    ldr   r5, =DATA
    ldr   r10, =FLAT
    ldr   r0, [r5, #GAMEP]
    add   r0, r0, #0x6E00
    add   r0, r0, #0xA4
    cmp   r0, r4
    addeq r10, r10, #FLATSIZE
    ldr   r9, [r10, #4]           @ the last build
    mov   r0, #0
    str   r0, [r10, #8]
    str   r0, [r10, #12]
    ldr   r8, [r4, #4]            @ entries it had
    str   r0, [r4, #4]
    ldr   r6, [r4, #0x408]
    b     4f
2:  ldr   r7, [r4, #4]
    mov   r0, r6
    ldr   r1, [r0]
    ldr   r1, [r1, #0x10]
    blx   r1
    ldr   r1, [r4, #4]
    subs  r1, r1, r7
    blgt  PARTS
    ldr   r6, [r6, #0x44]
4:  cmp   r6, #0
    bne   2b
    add   r9, r9, #1
    mov   r9, r9, lsl #16
    mov   r9, r9, lsr #16
    str   r9, [r10, #4]
    mov   r5, r8
    bl    OAMEND                  @ the game hides the entries left over and asks for the copy
@ The rest of the second list, and what the next step mixes with. A matrix is mixed if a sprite used it in both.
    ldr   r5, [r4, #4]
    add   r4, r4, #8
    ldr   r6, [r10, #12]
    add   r7, r10, #HALFO
    add   r8, r10, #OLDO
    mov   r9, #0
1:  ldmia r4!, {r0, r1}
    ldrh  r2, [r8, #6]
    cmp   r9, r5
    strhs r0, [r7]
    strhhs r1, [r7, #4]
    stmia r8!, {r0, r1}
    mov   r1, r1, asr #16
    mov   r3, r9, lsr #2
    mov   r12, #1
    tst   r6, r12, lsl r3
    beq   3f
    mov   r2, r2, lsl #16
    mov   r2, r2, asr #16
    sub   r3, r1, r2              @ close enough: 0x60, or less than half of their sum
    movs  r12, r3
    rsbmi r12, r12, #0
    cmp   r12, #0x60
    bls   2f
    add   r0, r1, r2
    cmp   r0, #0
    rsbmi r0, r0, #0
    cmp   r0, r12, lsl #1
    blo   3f
2:  sub   r1, r1, r3, asr #1
3:  strh  r1, [r7, #6]
    add   r7, r7, #8
    add   r9, r9, #1
    cmp   r9, #128
    blo   1b
@ Shown at the next two VBlanks, if the step is still in its first one. The lower screen's list is built first.
    ldr   r5, =DATA
    ldr   r0, =FLAT
    cmp   r0, r10
    beq   9f
    ldr   r0, [r5, #VB]
    ldr   r1, [r5, #SV]
    cmp   r0, r1
    moveq r0, #1
    movne r0, #0
    str   r0, [r5, #FLATP]
9:  pop   {r4-r11, pc}
OAMB0:
    push  {r4-r6, lr}
    ldr   pc, =0x020292A4
OAMEND:
    push  {r4-r6, lr}
    ldr   pc, =0x020292D8

@ The entries of one object: r6 = object, r7 = the first, r1 = how many, r4 = manager, r9 = last build, r10 = block.
PARTS:
    push  {r4-r9, lr}
    add   r4, r4, #8
    add   r4, r4, r7, lsl #3
    add   r12, r6, #0x3E
    ldr   r2, [r6, #4]
    ldrsh r3, [r12]
    ldrsh r12, [r12, #2]
    add   r2, r2, r3, asr #8      @ x
    ldr   r3, [r6, #8]
    add   r3, r3, r12, asr #8     @ y
    mov   r5, r1
    ldr   r8, [r10]
    ldr   r12, [r10, #8]
    mov   lr, r8
1:  subs  lr, lr, #1
    bmi   3f
    cmp   r12, r8
    movhs r12, #0
    add   r0, r10, #16
    add   r0, r0, r12, lsl #4
    add   r12, r12, #1
    ldr   r1, [r0]
    cmp   r1, r6
    bne   1b
    str   r12, [r10, #8]
    b     5f
3:  cmp   r8, #OBJMAX             @ new: a free record, or one that the last build did not use
    addlo r1, r8, #1
    strlo r1, [r10]
    addlo r0, r10, #16
    addlo r0, r0, r8, lsl #4
    blo   4f
    add   r0, r10, #16
    add   r12, r9, #1
    mov   r12, r12, lsl #16
3:  subs  r8, r8, #1
    movmi r0, #0
    bmi   4f
    ldr   r1, [r0, #12]
    mov   r1, r1, lsl #16
    cmp   r1, r12
    cmpne r1, r9, lsl #16
    addeq r0, r0, #16
    beq   3b
4:  cmp   r0, #0
    ldreq r0, =FLATNONE           @ no room: drawn where it is
    mov   r1, #0
    str   r1, [r0, #12]
    str   r1, [r0, #8]
    str   r6, [r0]
@ r0 = record. Has the same object, of the same class, been drawn in the last build?
5:  ldr   r1, [r0, #12]
    ldrh  r12, [r6]
    sub   lr, r12, #0x8F00
    subs  r11, lr, #0xEC          @ r11 = 0: of the class of the cursors that jump from row to row
    mov   r12, r12, lsl #16
    orr   lr, r12, r9
    subs  r6, r1, lr              @ r6 = 0: yes
    add   r1, r9, #1
    mov   r1, r1, lsl #16
    orr   r1, r12, r1, lsr #16
    str   r1, [r0, #12]
    ldrsh r1, [r0, #4]
    ldrsh r12, [r0, #6]
    strh  r2, [r0, #4]
    strh  r3, [r0, #6]
    sub   r1, r2, r1              @ its move in this step: x
    sub   r12, r3, r12            @ y
    cmp   r6, #0
    movne r1, #0
    movne r12, #0
    ldrsb r2, [r0, #8]
    ldrsb r3, [r0, #9]
    push  {r1, r12}
    add   lr, r1, #127
    cmp   lr, #254
    movhi r1, #0
    movhi r6, #1
    add   lr, r12, #127
    cmp   lr, #254
    movhi r12, #0
    movhi r6, #1
    strb  r1, [r0, #8]
    strb  r12, [r0, #9]
    ldrb  r8, [r0, #10]
    ldrb  r9, [r0, #11]
    strb  r7, [r0, #10]
    strb  r5, [r0, #11]
    bl    GOES
    mov   r1, r12
    mov   r2, r3
    bl    GOES
    pop   {r1, r12}
    add   r7, r10, r7, lsl #3
    add   r7, r7, #HALFO
    add   r8, r10, r8, lsl #3
    add   r8, r8, #OLDO
    cmp   r9, r5                  @ as many entries as before: they are compared one by one
    movne r9, #0
@ r1, r12 = the object's move, r4 = entries, r5 = how many, r6 = 0 to mix, r7 = half way, r8 = before, r9 = same number
6:  ldr   r0, [r4]
    ldrh  r3, [r4, #4]
    strh  r3, [r7, #4]
    cmp   r6, #0
    bne   8f
    push  {r1, r5, r6, r12}
    cmp   r9, #0
    beq   7f
    ldrh  r2, [r8, #4]
    eor   r2, r2, r3
    movs  r2, r2, lsl #22         @ another picture: it moves like its object
    bne   7f
    ldr   r2, [r8]
    eor   r3, r2, r0
    ldr   r5, =0xC000C300         @ shape, size, affine
    tst   r3, r5
    bne   7f
    mov   r3, r2, lsr #16
    rsb   r3, r3, r0, lsr #16
    mov   r3, r3, lsl #23
    mov   r3, r3, asr #23
    sub   r5, r3, r1
    add   r5, r5, #16
    cmp   r5, #32
    movls r1, r3                  @ how far this entry went
    sub   r3, r0, r2
    mov   r3, r3, lsl #24
    mov   r3, r3, asr #24
    sub   r5, r3, r12
    add   r5, r5, #16
    cmp   r5, #32
    movls r12, r3
    tst   r0, #0x100
    beq   7f
    eor   r3, r2, r0
    tst   r3, #0x3E000000
    bne   7f
    mov   r3, r0, lsr #25
    and   r3, r3, #31
    mov   r5, #1
    ldr   r6, [r10, #12]
    orr   r6, r6, r5, lsl r3
    str   r6, [r10, #12]
7:  sub   r1, r1, r1, asr #1      @ half way, rounded down
    sub   r12, r12, r12, asr #1
    sub   r2, r0, r12
    and   r2, r2, #0xFF
    bic   r3, r0, #0xFF
    orr   r2, r2, r3
    sub   r3, r0, r1, lsl #16
    ldr   r5, =0x01FF0000
    and   r3, r3, r5
    bic   r2, r2, r5
    orr   r0, r2, r3
    pop   {r1, r5, r6, r12}
8:  str   r0, [r7], #8
    add   r4, r4, #8
    add   r8, r8, #8
    subs  r5, r5, #1
    bne   6b
    pop   {r4-r9, pc}

@ Is r1 pixels, after a step of r2, a movement? Up to 26, or up to 48 if it goes on from the last one. A cursor that
@ jumps does not, and is shown where it goes: those move by whole rows, 8 or 16, and are of one class (r11 = 0).
@ No: r6 = 1.
GOES:
    movs  r0, r1
    rsbmi r0, r0, #0
    cmp   r0, #8
    bxls  lr
    cmp   r0, #26
    bhi   1f
    cmp   r11, #0
    bxne  lr
    tst   r0, #7
    bxne  lr
1:  cmp   r0, #48
    movhi r6, #1
    bxhi  lr
GOESON:
    subs  r0, r1, r2
    rsbmi r0, r0, #0
    cmp   r2, #0
    rsbmi r2, r2, #0
    mov   r2, r2, lsr #1
    add   r2, r2, #8
    cmp   r0, r2
    movhi r6, #1
    bx    lr

@ The same for a background: up to 64, or up to 100 (a page that slides) if it goes on.
GOESBG:
    movs  r0, r1
    rsbmi r0, r0, #0
    cmp   r0, #64
    bxls  lr
    cmp   r0, #100
    bls   GOESON
    mov   r6, #1
    bx    lr

@ WAVE: hook at 0x01FFEC6C, for each line drawn: the offset of a background split in two halves that slide apart (the
@ pages of the upper screen). r0 = line, r1 = background. The game reads the distance from memory while the picture is
@ drawn, and with the patch the logic can be running then; so it is read from a copy that TAIL makes in the VBlank.
WAVE:
    str   lr, [sp, #-4]!
    sub   sp, sp, #4
    mov   r2, #0x24
    mul   r3, r1, r2
    ldr   r2, =0x020F4590 + 0xC
    add   r12, r2, r3
    ldr   r2, [r12, #4]
    cmp   r2, #0
    addlt sp, sp, #4
    ldrlt pc, [sp], #4
    ldr   r2, =DATA
    ldr   lr, [r2, #HZ]
    cmp   lr, #0
    addne r12, r2, #WAVEV
    addne r12, r12, r1, lsl #2
    ldr   pc, =0x01FFEC94

@ EXEC: hook at 0x020B6780, runs a command of the queue (in the VBlank). r1 = command. Notes the offsets of the
@ backgrounds down: 0x5F-0x62 = lower screen, 0x7F-0x82 = upper one; x, y.
EXEC:
    ldr   r2, [r1]
    sub   r3, r2, #0x5F
    cmp   r3, #4
    blo   1f
    sub   r3, r2, #0x7F
    cmp   r3, #4
    addlo r3, r3, #4
    bhs   EXEC0
1:  push  {r4, r5}
    ldr   r4, =DATA
    ldr   r5, =0x01FF01FF
    ldr   r2, [r1, #4]
    ldr   r12, [r1, #8]
    mov   r2, r2, lsl #16
    mov   r2, r2, lsr #16
    orr   r2, r2, r12, lsl #16
    and   r2, r2, r5
    add   r12, r4, r3, lsl #2
    str   r2, [r12, #BGNEW]
    ldr   r2, [r4, #BGSET]
    mov   r12, #1
    orr   r2, r2, r12, lsl r3
    str   r2, [r4, #BGSET]
    pop   {r4, r5}
EXEC0:
    push  {lr}
    ldr   pc, =0x020B6784

@ TAIL: hook at 0x020B1174, called at the end of the game's VBlank interrupt, after the queue.
TAIL:
    push  {r4-r11, lr}
    ldr   r11, =DATA
    ldr   r10, [r11, #FLATP]
    cmp   r10, #0
    beq   3f
    cmp   r10, #1
    ldreq r8, =FLAT + HALFO
    ldreq r9, =FLAT + FLATSIZE + HALFO
    ldrne r8, [r11, #GAMEP]
    addne r8, r8, #0x1400
    addne r8, r8, #0x2C + 8
    addne r9, r8, #0x5A00
    addne r9, r9, #0x78
    mov   r12, #0x07000000
    mov   r3, #32
1:  ldmia r8!, {r0, r1, r2, r4, r5, r6, r7, lr}
    stmia r12!, {r0, r1, r2, r4, r5, r6, r7, lr}
    subs  r3, r3, #1
    bne   1b
    mov   r8, r9
    mov   r3, #32
2:  ldmia r8!, {r0, r1, r2, r4, r5, r6, r7, lr}
    stmia r12!, {r0, r1, r2, r4, r5, r6, r7, lr}
    subs  r3, r3, #1
    bne   2b
3:  ldr   r9, [r11, #BGSET]
    mov   r8, #0
4:  movs  r9, r9, lsr #1
    bcc   7f
    add   r7, r11, r8, lsl #2
    ldr   r0, [r7, #BGNEW]
    cmp   r10, #0
    beq   6f
    ldr   r12, =0x04000010
    cmp   r8, #4
    addhs r12, r12, #0x1000
    and   r3, r8, #3
    add   r12, r12, r3, lsl #2
    cmp   r10, #1
    bne   5f
    ldr   r3, [r11, #BGVAL]
    mov   r1, #1
    tst   r3, r1, lsl r8
    beq   7f
    ldr   r1, [r7, #BGOLD]
    sub   r2, r0, r1
    mov   r2, r2, lsl #23
    mov   r2, r2, asr #23         @ x
    mov   r3, r0, lsr #16
    sub   r3, r3, r1, lsr #16
    mov   r3, r3, lsl #23
    mov   r3, r3, asr #23         @ y
    mov   r4, r0
    mov   r5, r2
    mov   r6, #0
    add   r1, r7, #BGMOVE
    ldr   r2, [r1]                @ its last move
    strh  r5, [r1]
    strh  r3, [r1, #2]
    push  {r2}
    mov   r2, r2, lsl #16
    mov   r2, r2, asr #16
    mov   r1, r5
    bl    GOESBG
    pop   {r2}
    mov   r2, r2, asr #16
    mov   r1, r3
    bl    GOESBG
    mov   r0, r4
    mov   r2, r5
    cmp   r6, #0
    bne   7f
    sub   r2, r0, r2, asr #1      @ against the sprites' rounding, because the offset goes the other way
    mov   r1, r0, lsr #16
    sub   r3, r1, r3, asr #1
    mov   r2, r2, lsl #16
    mov   r2, r2, lsr #16
    orr   r2, r2, r3, lsl #16
    str   r2, [r12]
    b     7f
5:  str   r0, [r12]
6:  str   r0, [r7, #BGOLD]
    ldr   r3, [r11, #BGVAL]
    mov   r1, #1
    orr   r3, r3, r1, lsl r8
    str   r3, [r11, #BGVAL]
7:  add   r8, r8, #1
    cmp   r9, #0
    bne   4b
    ldr   r9, =0x020F4590 + 0xC   @ the split backgrounds: half way, then the game's own
    add   r8, r11, #WAVEV
    mov   r7, #8
8:  ldr   r0, [r9], #0x24
    ldr   r1, [r8, #32]
    cmp   r10, #1
    strne r0, [r8, #32]
    bne   9f
    sub   r1, r0, r1
    add   r2, r1, #48
    cmp   r2, #96
    subls r0, r0, r1, asr #1
9:  str   r0, [r8], #4
    subs  r7, r7, #1
    bne   8b
    cmp   r10, #1
    movne r0, #0
    strne r0, [r11, #BGSET]
    moveq r0, #2
    str   r0, [r11, #FLATP]
    pop   {r4-r11, pc}

@ PART: hook at 0x02026978, the pieces of a broken line and the sparks. r0 = piece (+1 = steps still to wait, x at +8,
@ y at +10, its move at +12 and +14), r8 = its number. Gives lr = x, r12 = y, r7 = size, r3 = colour; r1, r2 stay. One
@ that has just moved by its move is drawn half of it back.
PART:
    ldr   r3, =DATA
    ldrsh lr, [r0, #8]
    ldrsh r12, [r0, #10]
    ldr   r7, [r3, #PASS]
    ldr   r3, =PARTOLD
    add   r3, r3, r8, lsl #2
    cmp   r7, #1
    bhi   1f
    blo   2f
    push  {r4, r5}
    ldrsh r4, [r0, #12]
    ldrsh r5, [r0, #14]
    ldrsh r7, [r3]
    sub   r7, lr, r7
    cmp   r7, r4
    ldrsheq r7, [r3, #2]
    subeq r7, r12, r7
    cmpeq r7, r5
    subeq lr, lr, r4, asr #1
    subeq r12, r12, r5, asr #1
    pop   {r4, r5}
    b     2f
1:  strh  lr, [r3]
    strh  r12, [r3, #2]
2:  ldrsh r7, [r0, #2]
    ldrh  r3, [r0, #4]
    ldr   pc, =0x02026988

@ The title: its scene in 3D is worked out from a count of steps in each picture. Functions of its overlay draw what
@ moves: SQUARE at 0x02100B68 (r1, r2, r3 = x, y, depth, [sp] = scale), FLIER at 0x020FFBF4 (r2, r3 = x, y), GLINT at
@ 0x020FFEE4, a light that pulses (r2 = x, [sp] = how much), and SHINE at 0x02100418, the light that crosses the logo.
@ What is shown before the title has a copy of all of it in its own overlay, TDELTA bytes lower.
@ Each thing drawn has a place in LIST, which only the field uses otherwise: number, x, y, depth, scale.
SQUARE:
    push  {r4-r8, lr}
    ldr   r8, =DATA
    ldr   r12, [sp, #24]          @ scale
    ldr   r6, [r8, #TDELTA]
    add   r6, r6, lr
    ldr   r4, =0x02100592 + 1
    cmp   r6, r4
    ldreq r5, [sp, #24 + 12]      @ a star: its number is the r6 that the game's function saved
    andeq r4, r5, #15
    addeq r5, r5, #0x100
    beq   1f
    ldr   r4, =0x020FFEA6 + 1
    cmp   r6, r4
    movne r5, #2
    movne r4, #28                 @ the first star
    bne   1f
    ldr   r4, [r8, #QORD]         @ a cloud: always the same ones, in the same order
    add   r5, r4, #1
    str   r5, [r8, #QORD]
    cmp   r4, #11
    movhi r4, #11
    add   r5, r4, #0x200
    add   r4, r4, #16
1:  bl    TWO
    str   r12, [sp, #24]
    pop   {r4-r8, lr}
    push  {r4-r7, lr}
    sub   sp, sp, #0x14
    mov   r5, r0
    mov   r4, r2
    ldr   r12, =0x02100B70 + 1
TITLEGO:                          @ on with the game's function, in the overlay that is there
    ldr   r6, =DATA
    ldr   r6, [r6, #TDELTA]
    sub   r12, r12, r6
    bx    r12
FLIER:
    push  {r1, r4-r8, r12, lr}
    mov   r1, r2
    mov   r2, r3
    mov   r3, #0
    mov   r12, #0
    mov   r4, #29
    mov   r5, #3
    bl    TWO
    mov   r3, r2
    mov   r2, r1
    pop   {r1, r4-r8, r12, lr}
    push  {r4-r7, lr}
    sub   sp, sp, #0x1C
    mov   r5, r0
    mov   r4, r1
    ldr   r12, =0x020FFBFC + 1
    b     TITLEGO
GLINT:
    push  {r1-r8, lr}
    ldrsh r12, [sp, #36]
    mov   r5, r2                  @ five of them, told apart by x: 15, 40, 87, 216, 240
    mov   r4, r2, lsr #5
    add   r4, r4, #30
    mov   r1, #0
    mov   r2, #0
    mov   r3, #0
    bl    TWO
    str   r12, [sp, #36]
    pop   {r1-r8, lr}
    push  {r4-r7, lr}
    sub   sp, sp, #4
    mov   r5, r1
    mov   r7, r2
    ldr   r12, =0x020FFEEC + 1
    b     TITLEGO
SHINE:                            @ 225 of its units (7 pixels) a step, always
    sub   r5, r0, r1
    ldr   r2, =DATA
    ldr   r3, [r2, #PASS]
    cmp   r3, #1
    subeq r5, r5, #112
    mov   r4, #0
    ldr   r3, =0x04000488
    str   r4, [r3]
    ldr   r12, =0x02100420 + 1
    ldr   r2, [r2, #TDELTA]
    sub   r12, r12, r2
    bx    r12

@ r4 = place, r5 = number, r1, r2, r3, r12 = values. First picture: half way from the last step's, if they are of the
@ same thing and it went less than 24 pixels. Second one: kept.
TWO:
    ldr   r7, =DATA
    ldr   r6, [r7, #PASS]
    cmp   r6, #0
    bxeq  lr
    ldr   r7, =LIST
    add   r4, r4, r4, lsl #2
    add   r7, r7, r4, lsl #2
    cmp   r6, #1
    stmhi r7, {r1, r2, r3, r12}
    strhi r5, [r7, #16]
    bxhi  lr
    ldr   r6, [r7, #16]
    cmp   r6, r5
    bxne  lr
    ldr   r4, [r7]
    ldr   r5, [r7, #4]
    sub   r4, r1, r4
    sub   r5, r2, r5
    add   r6, r4, #0x18000
    cmp   r6, #0x30000
    addls r6, r5, #0x18000
    cmpls r6, #0x30000
    bxhi  lr
    sub   r1, r1, r4, asr #1
    sub   r2, r2, r5, asr #1
    ldr   r4, [r7, #8]
    ldr   r5, [r7, #12]
    sub   r4, r3, r4
    sub   r3, r3, r4, asr #1
    sub   r5, r12, r5
    sub   r12, r12, r5, asr #1
    bx    lr

@ Puts the jumps to the four in the overlay with the title (or in the one with its copy), each time it has been loaded.
@ r4 = the game, r5 = DATA.
TITLEIN:
    push  {r4, r6, r7}
    ldr   r0, [r4, #0x130]
    ldr   r0, [r0]
    ldr   r0, [r0, #0x1DC]
    ldr   r1, =0x020FC335
    cmp   r0, r1
    moveq r4, #0
    ldrne r4, =0x24B0
    str   r4, [r5, #TDELTA]
    adr   r0, TITLEHOOKS
    mov   r3, #4
1:  ldmia r0!, {r1, r2, r6, r7}
    sub   r1, r1, r4
    ldr   r12, [r1]
    cmp   r12, r2
    ldreq r12, [r1, #4]
    cmpeq r12, r6
    bne   2f
    ldr   r12, =0x46C04778        @ bx pc; nop
    str   r12, [r1]
    sub   r7, r7, r1
    sub   r7, r7, #12
    mov   r7, r7, lsl #6
    mov   r7, r7, lsr #8
    orr   r7, r7, #0xEA000000     @ b
    str   r7, [r1, #4]
    mcr   p15, 0, r1, c7, c10, 1  @ out of the data cache, away from the code cache
    mcr   p15, 0, r1, c7, c5, 1
    mov   r12, #0
    mcr   p15, 0, r12, c7, c10, 4
2:  subs  r3, r3, #1
    bne   1b
    pop   {r4, r6, r7}
    bx    lr
TITLEHOOKS:
    .word 0x02100B68, 0xB085B5F0, 0x1C141C05, SQUARE
    .word 0x020FFBF4, 0xB087B5F0, 0x1C0C1C05, FLIER
    .word 0x020FFEE4, 0xB081B5F0, 0x1C171C0D, GLINT
    .word 0x02100418, 0x24001A45, 0x601C4B2E, SHINE
    .ltorg
