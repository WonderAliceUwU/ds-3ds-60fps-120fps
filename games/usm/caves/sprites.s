@ 2D: menus, comic pages, interface and labels are all sprites. A sprite of the picture is followed by the object that
@ draws it, not by its place in OAM: the three draw functions note who draws, where and from which OAM entry on.
@ When an object moves, scales or turns in step k it goes there in even parts, one a refresh:
@   moves every step (panels, labels over the 3D):          2 parts, k-1/2 and k
@   moves every other step (all menu animations are 30 a second): 4 parts, the last with step k+1
@ Everything an object draws shifts by the same whole pixels, and always rounds to the same side: what moves together
@ stays together. Something that jumps (an object used again, a page change) is drawn where it is.
@ The big titles that cross the screen are films of 30 pictures a second, drawn by an object that does not move. Every
@ picture is the one before 5 or 6 pixels further on (measured in the files, the only films of the game that move as a
@ whole): FILM shifts each by -2/4, -1/4, 0 and 1/4 of that.

@ --- noting ---
@ Site 0x02024404: sprite (object, position, x scale, y scale, [sp] angle)
note_sprite:
    push  {r0-r5, lr}
    ldrb  r2, [r0, #0x34]       @ mirrored in x, y
    ldrb  r3, [r0, #0x35]
    orr   r3, r2, r3, lsl #1
    ldr   r2, [r0, #0x14]       @ its animation
    ldrb  r4, [r2, #21]         @ pictures
    cmp   r4, #90
    orreq r3, r3, #0x600        @ "select a slot", "erase a slot": 6 pixels right
    cmp   r4, #35
    ldrsh r2, [r2, #14]         @ top of its box
    cmnhs r2, #96
    bne   1f
    cmp   r4, #60               @ the vertical ones: 5 up, one 6
    orreq r3, r3, #0xFA0000
    orrne r3, r3, #0xFB0000
1:  bl    note
    ldr   r2, [sp]
    ldr   r2, [r2, #0x18]       @ picture
    str   r2, [r12, #4]
    pop   {r0-r5, lr}
    push  {r4-r7, lr}
    ldr   pc, =DRAW_SPRITE + 4

@ Site 0x0201366C: text (font, first, end, position, [sp] priority)
note_text:
    push  {r0-r5, lr}
    mov   r5, r1
1:  cmp   r5, r2
    ldrneb r4, [r5], #1
    addne r0, r4, r0, ror #27
    bne   1b
    mov   r1, r3
    mov   r3, #0
    bl    note
    pop   {r0-r5, lr}
    push  {r4-r7, lr}
    ldr   pc, =DRAW_TEXT + 4

@ Site 0x02013754: text (font, string, position, priority)
note_string:
    push  {r0-r5, lr}
1:  ldrb  r4, [r1], #1
    add   r0, r4, r0, ror #27
    cmp   r4, #0
    bne   1b
    mov   r1, r2
    mov   r3, #0
    bl    note
    pop   {r0-r5, lr}
    push  {r4-r7, lr}
    ldr   pc, =DRAW_STRING + 4

@ Site 0x02013838: one letter (font, letter, position)
note_letter:
    push  {r0-r5, lr}
    add   r0, r1, r0, ror #27
    mov   r1, r2
    mov   r3, #0
    bl    note
    pop   {r0-r5, lr}
    push  {r4-r6, lr}
    ldr   pc, =DRAW_LETTER + 4

@ r0 = who, r1 = its position, r3 = mirrored | x and y of FILM << 8, 16. Returns r12 = the record, or NOWHERE
note:
    ldr   r4, =DATA
    ldr   r5, [r4, #MODE - DATA]
    cmp   r5, #2
    ldr   r5, [r4, #REC_N - DATA]
    ldr   r12, =NOWHERE
    bxne  lr
    cmp   r5, #REC_MAX
    bxhs  lr
    ldr   r2, [r4, #STEPS - DATA]
    cmp   r5, #REC_MAX - 1
    orreq r0, r2, #0x80000000   @ no room: the rest of the entries stay as they are
    ldr   r12, [r4, #REC_C - DATA]
    add   r12, r12, r5, lsl #6
    add   r5, r5, #1
    str   r5, [r4, #REC_N - DATA]
    str   r0, [r12]
    str   r3, [r12, #60]
    ldmia r1, {r2, r3}
    str   r2, [r12, #8]
    str   r3, [r12, #12]
note_counts:                    @ r12 = record
    ldr   r1, =OAM_MAIN - 8
    ldmia r1, {r2, r3}          @ entries, matrices so far
    strh  r2, [r12, #16]
    strh  r3, [r12, #20]
    ldr   r1, =OAM_SUB - 8
    ldmia r1, {r2, r3}
    strh  r2, [r12, #18]
    strh  r3, [r12, #22]
    bx    lr

@ --- before the first VBlank of the step: how far every object still is from its place ---
spr_match:
    push  {r4-r11, lr}
    ldr   r4, =DATA
    ldr   r5, [r4, #REC_C - DATA]
    ldr   r6, [r4, #REC_N - DATA]
    add   r12, r5, r6, lsl #6
    bl    note_counts           @ the end of the last one
    mov   r11, #0               @ next to look at in the last step's
1:  subs  r6, r6, #1
    poplt {r4-r11, lr}
    bxlt  lr
    @ its matrix
    mov   r7, #0x100
    mov   r8, #0
    mov   r9, #0
    mov   r10, #0x100
    ldrb  r0, [r5, #60]
    tst   r0, #1
    rsbne r7, r7, #0
    tst   r0, #2
    rsbne r10, r10, #0
    ldrh  r0, [r5, #20]
    ldrh  r1, [r5, #84]
    ldr   r2, =OAM_MAIN
    cmp   r0, r1
    ldrheq r0, [r5, #22]
    ldrheq r1, [r5, #86]
    ldreq r2, =OAM_SUB
    cmpeq r0, r1
    addne r2, r2, r0, lsl #5
    ldrshne r7, [r2, #6]
    ldrshne r8, [r2, #14]
    ldrshne r9, [r2, #22]
    ldrshne r10, [r2, #30]
    strh  r7, [r5, #40]
    strh  r8, [r5, #42]
    strh  r9, [r5, #44]
    strh  r10, [r5, #46]
    mov   r0, #0
    str   r0, [r5, #24]
    str   r0, [r5, #28]
    str   r0, [r5, #32]
    str   r0, [r5, #36]
    strh  r0, [r5, #48]         @ parts left, log2 of the parts
    str   r0, [r5, #56]
    ldr   r9, [r4, #STEPS - DATA]
    str   r9, [r5, #52]
    ldr   r10, [r5, #60]
    movs  r10, r10, lsr #8      @ FILM
    ldrne r0, =0x0204
    strhne r0, [r5, #48]
    @ the same in the last step
    ldr   r0, [r5]
    ldr   r1, [r4, #REC_O - DATA]
    ldr   r2, [r4, #REC_ON - DATA]
    mov   r3, r2
2:  subs  r3, r3, #1
    blt   9f                    @ new
    cmp   r11, r2
    movhs r11, #0
    add   r7, r1, r11, lsl #6
    add   r11, r11, #1
    ldr   r12, [r7]
    cmp   r12, r0
    bne   2b
    @ r7 = it
    cmp   r10, #0
    beq   7f
    ldr   r0, [r5, #4]          @ FILM: the same picture goes on
    ldr   r1, [r7, #4]
    cmp   r0, r1
    ldrheq r0, [r7, #48]
    strheq r0, [r5, #48]
    b     9f
7:
    ldr   r0, [r5, #8]
    ldr   r1, [r7, #8]
    sub   r0, r0, r1            @ its move
    ldr   r1, [r5, #12]
    ldr   r2, [r7, #12]
    sub   r1, r1, r2
    ldr   r2, [r5, #40]
    ldr   r3, [r7, #40]
    eor   r8, r2, r3
    ldr   r2, [r5, #44]
    ldr   r3, [r7, #44]
    eor   r2, r2, r3
    orr   r8, r8, r2            @ matrix changed
    orr   r2, r0, r1
    orrs  r2, r2, r8
    bne   3f
    ldr   r0, [r7, #24]         @ still: goes on
    ldr   r1, [r7, #28]
    ldr   r2, [r7, #32]
    ldr   r3, [r7, #36]
    str   r0, [r5, #24]
    str   r1, [r5, #28]
    str   r2, [r5, #32]
    str   r3, [r5, #36]
    ldrh  r0, [r7, #48]
    strh  r0, [r5, #48]
    ldr   r0, [r7, #52]
    str   r0, [r5, #52]
    ldr   r0, [r7, #56]
    str   r0, [r5, #56]
    b     9f

3:  strh  r0, [r5, #56]
    strh  r1, [r5, #58]
    movs  r2, r0
    rsbmi r2, r2, #0
    movs  r3, r1
    rsbmi r3, r3, #0
    cmp   r2, r3
    movlt r2, r3                @ the longer side of the move
    @ a jump?
    ldrsh r3, [r7, #56]
    ldrsh r12, [r7, #58]
    mul   r10, r3, r0
    mla   r10, r12, r1, r10
    cmp   r10, #0
    movgt r3, #MOVE_ON          @ the same way as the last one
    movle r3, #MOVE_NEW
    cmp   r2, r3
    bgt   9f
    @ in how many parts
    ldr   r3, [r7, #52]
    sub   r3, r9, r3
    ldr   r12, [r4, #RHYTHM - DATA]
    cmp   r3, #2
    movhi r3, r12
    cmp   r2, #1
    cmpls r8, #0
    moveq r3, #1                @ a pixel cannot be parted
    strne r3, [r4, #RHYTHM - DATA]
    strb  r3, [r5, #49]
    mov   r2, #1
    mov   r2, r2, lsl r3
    strb  r2, [r5, #48]
    @ from where it is on the screen: r12 = parts it had left, r3 = log2 of how many
    ldrb  r12, [r7, #48]
    ldrb  r3, [r7, #49]
    ldr   r2, [r7, #24]
    mul   r10, r2, r12
    rsb   r0, r0, r10, asr r3
    str   r0, [r5, #24]
    ldr   r2, [r7, #28]
    mul   r10, r2, r12
    rsb   r1, r1, r10, asr r3
    str   r1, [r5, #28]
    @ and the matrix
    cmp   r8, #0
    ldreq r0, [r7, #32]
    ldreq r1, [r7, #36]
    orreq r0, r0, r1
    cmpeq r0, #0
    beq   9f
    mov   r8, #3
4:  mov   r9, r8, lsl #1
    add   r0, r7, r9
    ldrsh r1, [r0, #32]
    ldrsh r0, [r0, #40]
    mul   r10, r1, r12
    add   r0, r0, r10, asr r3   @ on the screen
    add   r10, r5, r9
    ldrsh r1, [r10, #40]
    sub   r2, r0, r1
    strh  r2, [r10, #32]
    eor   r1, r1, r0
    cmp   r2, #0
    rsblt r2, r2, #0
    cmp   r2, #0x400
    bgt   5f
    cmp   r2, #0x80
    ble   6f
    tst   r1, #0x80000000       @ mirrored now
    bne   5f
6:  subs  r8, r8, #1
    bpl   4b
    b     9f
5:  mov   r0, #0                @ too much of a turn
    str   r0, [r5, #32]
    str   r0, [r5, #36]
9:  add   r5, r5, #64
    b     1b

@ --- one refresh further: the next picture of the sprites, in OAM_NEXT ---
spr_build:
    push  {r4-r11, lr}
    ldr   r4, =DATA
    ldr   r7, =OAM_NEXT
    ldr   r0, =OAM_MAIN
    mov   r1, r7
    bl    copy_oam
    ldr   r0, =OAM_SUB
    bl    copy_oam
    ldr   r5, [r4, #REC_C - DATA]
    ldr   r6, [r4, #REC_N - DATA]
1:  subs  r6, r6, #1
    poplt {r4-r11, lr}
    bxlt  lr
    ldrb  r0, [r5, #48]
    ldr   r1, [r5, #60]
    movs  r2, r1, lsr #8
    beq   2f
    subs  r0, r0, #1            @ FILM
    movlt r0, #0
    strb  r0, [r5, #48]
    rsb   r0, r0, #1
    mov   r8, r1, lsl #16
    mov   r8, r8, asr #24
    mul   r8, r0, r8
    mov   r8, r8, asr #2
    mov   r9, r1, lsl #8
    mov   r9, r9, asr #24
    mul   r9, r0, r9
    mov   r9, r9, asr #2
    mov   r10, #0x100
    mov   r11, #0x100
    b     4f
2:  subs  r0, r0, #1
    blt   8f
    strb  r0, [r5, #48]
    beq   8f                    @ there
    ldrb  r3, [r5, #49]
    ldr   r1, [r5, #24]
    mul   r8, r1, r0
    mov   r8, r8, asr r3        @ shift in x
    ldr   r1, [r5, #28]
    mul   r9, r1, r0
    mov   r9, r9, asr r3        @ in y
    mov   r10, #0x100           @ scale of the places of its parts
    mov   r11, #0x100
    ldr   r1, [r5, #32]
    ldr   r2, [r5, #36]
    orrs  r1, r1, r2
    beq   4f
    @ the matrix
    ldrh  r1, [r5, #20]
    ldrh  r2, [r5, #84]
    cmp   r1, r2
    addne r12, r7, r1, lsl #5
    blne  build_matrix
    ldrh  r1, [r5, #22]
    ldrh  r2, [r5, #86]
    cmp   r1, r2
    addne r12, r7, #0x400
    addne r12, r12, r1, lsl #5
    blne  build_matrix
4:  ldrh  r1, [r5, #16]
    ldrh  r2, [r5, #80]
    add   r12, r7, r1, lsl #3
    subs  r2, r2, r1
    blgt  build_parts
    ldrh  r1, [r5, #18]
    ldrh  r2, [r5, #82]
    add   r12, r7, r1, lsl #3
    add   r12, r12, #0x400
    subs  r2, r2, r1
    blgt  build_parts
8:  add   r5, r5, #64
    b     1b

copy_oam:                       @ r0 -> r1, 0x400 bytes
    mov   r12, #32
1:  ldmia r0!, {r2, r3, r8-r11}
    stmia r1!, {r2, r3, r8-r11}
    ldmia r0!, {r2, r3}
    stmia r1!, {r2, r3}
    subs  r12, r12, #1
    bne   1b
    bx    lr

@ r12 = the matrix in OAM_NEXT, r0 = parts left, r3 = log2 of the parts -> r10, r11
build_matrix:
    push  {r0, r3, lr}
    mov   r2, #0
1:  add   r10, r5, r2, lsl #1
    ldrsh r1, [r10, #32]
    ldrsh r10, [r10, #40]
    mul   r11, r1, r0
    add   r10, r10, r11, asr r3
    add   r11, r12, r2, lsl #3
    strh  r10, [r11, #6]
    add   r2, r2, #1
    cmp   r2, #4
    bne   1b
    mov   r10, #0x100
    mov   r11, #0x100
    ldrh  r0, [r12, #14]
    ldrh  r1, [r12, #22]
    ldr   r2, [r5, #40]
    orr   r0, r0, r2, lsr #16
    orr   r0, r0, r1
    ldrh  r1, [r5, #44]
    orrs  r0, r0, r1
    bne   2f                    @ turned: only its own centre
    ldrsh r0, [r5, #40]
    ldrsh r1, [r12, #6]
    bl    ratio
    mov   r10, r0
    ldrsh r0, [r5, #46]
    ldrsh r1, [r12, #30]
    bl    ratio
    mov   r11, r0
2:  pop   {r0, r3, lr}
    bx    lr

ratio:                          @ r0 = 256 r0 / r1, both of the same sign, not over 4
    cmp   r1, #0
    rsblt r1, r1, #0
    rsblt r0, r0, #0
    moveq r0, #0x100
    bxeq  lr
    cmp   r0, r1, lsl #2
    movge r0, r1, lsl #2
    mov   r2, #0
    mov   r3, #11
1:  mov   r2, r2, lsl #1
    cmp   r0, r1, lsl #2
    subge r0, r0, r1, lsl #2
    addge r2, r2, #1
    mov   r0, r0, lsl #1
    subs  r3, r3, #1
    bne   1b
    mov   r0, r2
    bx    lr

@ r12 = first entry, r2 = how many, r8, r9 = shift, r10, r11 = scale. Leaves r0, r3.
build_parts:
    push  {r0, r3, r4, r6, r7, lr}
    str   r2, [sp, #-8]!
1:  ldr   r0, [r12]
    and   r1, r0, #0x300
    cmp   r1, #0x200
    beq   7f
    ldr   r3, =SIZES            @ width and height, by shape and size
    and   r1, r0, #0xC000
    mov   r1, r1, lsr #12
    orr   r1, r1, r0, lsr #30
    ldrb  r3, [r3, r1]
    and   r4, r3, #0xF0
    and   r3, r3, #0x0F
    mov   r3, r3, lsl #3
    mov   r4, r4, lsr #1
    tst   r0, #0x200
    movne r3, r3, lsl #1        @ double size
    movne r4, r4, lsl #1
    mov   r1, r0, lsl #7
    mov   r1, r1, asr #23       @ x
    and   r2, r0, #0xFF
    cmp   r2, #192
    subhs r2, r2, #256          @ y
    cmp   r10, #0x100
    cmpeq r11, #0x100
    beq   2f
    ldr   r6, [r5, #8]
    sub   r7, r6, r4, lsr #1
    sub   r1, r1, r7            @ of its centre, from the object's
    mul   r1, r10, r1
    add   r1, r7, r1, asr #8
    ldr   r6, [r5, #12]
    sub   r7, r6, r3, lsr #1
    sub   r2, r2, r7
    mul   r2, r11, r2
    add   r2, r7, r2, asr #8
2:  add   r1, r1, r8
    add   r2, r2, r9
    ldr   r6, =0x01FF00FF
    bic   r0, r0, r6
    cmp   r1, #256
    cmplt r2, #192
    bge   3f
    cmn   r1, r4
    ble   3f
    cmn   r2, r3
    ble   3f
    and   r2, r2, #0xFF
    mov   r1, r1, lsl #23
    orr   r0, r0, r2
    orr   r0, r0, r1, lsr #7
    b     4f
3:  bic   r0, r0, #0x300        @ outside
    orr   r0, r0, #0x200
4:  str   r0, [r12]
7:  add   r12, r12, #8
    ldr   r2, [sp]
    subs  r2, r2, #1
    str   r2, [sp]
    bgt   1b
    add   sp, sp, #8
    pop   {r0, r3, r4, r6, r7, lr}
    bx    lr

SIZES:                          @ width and height in units of 8, 4 bits each
    .byte 0x11, 0x22, 0x44, 0x88, 0x21, 0x41, 0x42, 0x84, 0x12, 0x14, 0x24, 0x48, 0x11, 0x11, 0x11, 0x11

@ --- in the VBlank ---
spr_show:
    push  {r8-r11, lr}
    ldr   r0, =OAM_NEXT
    ldr   r1, =0x07000000
    bl    copy_oam
    bl    copy_oam
    pop   {r8-r11, lr}
    bx    lr

@ --- a new step ---
spr_turn:
    ldr   r12, =DATA
    ldr   r0, [r12, #REC_C - DATA]
    ldr   r1, [r12, #REC_O - DATA]
    ldr   r2, [r12, #REC_N - DATA]
    str   r1, [r12, #REC_C - DATA]
    str   r0, [r12, #REC_O - DATA]
    str   r2, [r12, #REC_ON - DATA]
    mov   r0, #0
    str   r0, [r12, #REC_N - DATA]
    ldr   r0, [r12, #STEPS - DATA]
    add   r0, r0, #1
    str   r0, [r12, #STEPS - DATA]
    bx    lr
    .ltorg
