@ MGOAM: r10 the sprites of a screen (they become the ones half way), r9 those of the last step. A sprite is the same one
@ if it has the same picture and shape: the nearest of those of the last step, and the one in the same place of the list
@ if there are two; or, with another picture, the one in the same place of the list if it is very near (pictures of one
@ thing are not always placed alike). If another sprite of this step is nearer to that one, it is new, or was put away.
MGOAM:
    push  {r9-r11, lr}
    mov   r11, #0
1:  add   r0, r10, r11, lsl #3
    ldmia r0, {r1, r2}            @ y, shape, x, size; picture
    mov   r2, r2, lsl #16
    and   r3, r1, #0x300
    cmp   r3, #0x200              @ not shown
    beq   8f
    mov   r3, r1, lsl #22
    cmp   r3, #0xC0 << 22         @ below the screen: how the game puts away those it does not use
    beq   8f
    add   r7, r9, r11, lsl #3
    ldmia r7, {r3, r4}
    cmp   r3, r1
    cmpeq r2, r4, lsl #16
    bne   0f
    tst   r1, #0x100
    beq   8f                      @ still
0:  add   r7, r7, #12             @ r12: 12 after the one looked at; r7: that of the same place, seen first; r0: the last
    add   r0, r9, #0x400
    add   r0, r0, #4
    mov   r12, r7
    mov   r8, #40                 @ further than this is another one
    mov   lr, #0
2:  ldr   r3, [r12, #-12]
    eor   r5, r3, r1
    bic   r5, r5, #0xFF           @ (y)
    bic   r5, r5, #0x01000000     @ (x: 9 bits)
    bic   r5, r5, #0x00FF0000
    tst   r1, #0x100
    bicne r5, r5, #0x3E000000     @ which turn it uses
    cmp   r5, #0
    bne   3f
    sub   r5, r1, r3
    mov   r5, r5, lsl #24
    mov   r5, r5, asr #24         @ how far in y
    mov   r6, r1, lsl #7
    sub   r6, r6, r3, lsl #7
    mov   r6, r6, asr #23         @ and in x
    eor   r3, r5, r5, asr #31
    eor   r4, r6, r6, asr #31
    add   r3, r3, r4
    mov   r3, r3, lsl #1
    cmp   r12, r7
    addne r3, r3, #1
    ldrheq r4, [r12, #-8]
    cmpeq r4, r2, lsr #16
    beq   5f
    cmp   r12, r7                 @ another picture: only in its place of the list, and worse than any other
    bne   5f
    cmp   r3, #8
    bgt   3f
    add   r3, r3, #14
5:  cmp   r3, r8, lsl #1
    bge   3f
    mov   r8, r3, asr #1
    mov   lr, r6, lsl #16
    and   r5, r5, #0xFF
    orr   lr, lr, r5
    sub   r4, r12, #12
    sub   r4, r4, r9
    orr   lr, lr, r4, lsl #5      @ and which one
3:  cmp   r12, r7
    addeq r12, r9, #4
    beq   4f
    cmp   r12, r0
    beq   9f
4:  ldrh  r3, [r12], #8           @ the next with this picture
    cmp   r3, r2, lsr #16
    cmpne r12, r0
    bne   4b
    cmp   r3, r2, lsr #16
    bne   9f
    cmp   r12, r7
    bne   2b
    cmp   r12, r0
    bne   4b
9:  add   r0, r10, r11, lsl #3
    and   r3, lr, #0x7F00
    cmp   r3, r11, lsl #8
    beq   7f
    cmp   r8, #40
    beq   7f
    ldr   r3, [r9, r3, lsr #5]    @ the one of the last step
    mov   r12, #128
    add   r4, r9, #(REALOAM - PREVOAM) & 0xF00
    add   r4, r4, #(REALOAM - PREVOAM) & 0xFF
6:  subs  r12, r12, #1
    bmi   7f
    ldmia r4!, {r5, r6}
    cmp   r2, r6, lsl #16
    bne   6b
    and   r6, r5, #0x300
    cmp   r6, #0x200
    beq   6b
    sub   r6, r5, r3
    mov   r6, r6, lsl #24
    movs  r6, r6, asr #24
    rsbmi r6, r6, #0
    mov   r5, r5, lsl #7
    sub   r5, r5, r3, lsl #7
    movs  r5, r5, asr #23
    rsbmi r5, r5, #0
    add   r5, r5, r6
    cmp   r5, r8
    bge   6b
    b     8f
7:
    mov   r5, lr, lsl #24         @ back by half: what stands still in a layer moves as it does
    mov   r5, r5, asr #24
    rsb   r5, r5, #0
    mov   r6, lr, asr #16
    rsb   r6, r6, #0
    add   r5, r1, r5, asr #1
    and   r5, r5, #0xFF
    bic   r7, r1, #0xFF
    orr   r7, r7, r5
    mov   r5, r1, lsl #7
    mov   r6, r6, asr #1
    add   r5, r5, r6, lsl #23
    mov   r5, r5, lsr #23
    bic   r7, r7, #0x01000000
    bic   r7, r7, #0x00FF0000
    orr   r7, r7, r5, lsl #16
    str   r7, [r0]
    tst   r1, #0x100              @ turned or scaled: the mean of both turns
    cmpne r8, #40
    beq   8f
    and   r3, lr, #0x7F00
    ldr   r3, [r9, r3, lsr #5]
    and   r3, r3, #0x3E000000
    add   r3, r9, r3, lsr #20
    and   r4, r1, #0x3E000000
    add   r5, r10, r4, lsr #20
    add   r4, r9, r4, lsr #20
    add   r4, r4, #(REALOAM - PREVOAM) & 0xF00
    add   r4, r4, #(REALOAM - PREVOAM) & 0xFF
    mov   r12, #4
5:  ldrsh r6, [r4, #6]
    ldrsh r7, [r3, #6]
    add   r3, r3, #8
    add   r4, r4, #8
    sub   r2, r6, r7
    add   r2, r2, #0x60
    cmp   r2, #0xC0               @ too far: another thing
    addls r6, r6, r7
    movls r6, r6, asr #1
    strh  r6, [r5, #6]
    add   r5, r5, #8
    subs  r12, r12, #1
    bne   5b
8:  add   r11, r11, #1
    cmp   r11, #128
    bne   1b
    pop   {r9-r11, pc}
    .ltorg
