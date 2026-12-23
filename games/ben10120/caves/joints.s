@ JOINT: entry of 0x01FF8000 (the 3D library sends the matrix of one part of a model; r0 = flags, +4 scale (3 words),
@ +0x28 turn (3x3), +0x4C place (3)). While drawing half way it gets a copy half of the way back to the last step's.
@ A part is known by the last object that asked for its place (its model is drawn next) and its number in that model.
@ An entry of JOINTS (80 bytes): object, number, step, flags, turn (9), place (3), scale (3).
JOINT:
    push  {r4, lr}                 @ the instructions replaced
    mov   r4, r0
    ldr   r12, =DATA
    ldr   r2, [r12, #MODE]
    cmp   r2, #1
    ldrne r12, =0x01FF8008
    bxne  r12
    push  {r5-r11}
    mov   r11, r12
    ldr   r5, [r11, #MODELKEY]
    ldr   r6, [r11, #JOINTN]
    add   r0, r6, #1
    str   r0, [r11, #JOINTN]
    ldr   r7, [r11, #STEP]
    ldr   r8, =JOINTS
    eor   r0, r5, r5, lsr #9
    add   r0, r6, r0, lsr #2
    mov   r9, #12
    mov   r10, #0
1:  lsl   r0, r0, #23              @ 512 entries
    lsr   r0, r0, #23
    add   r1, r0, r0, lsl #2
    add   r1, r8, r1, lsl #4
    ldmia r1, {r2, r3, r12}
    cmp   r2, r5
    cmpeq r3, r6
    beq   2f
    add   r12, r12, #1
    cmp   r10, #0
    cmpeq r12, r7
    movcc r10, r1
    add   r0, r0, #1
    subs  r9, r9, #1
    bne   1b
    movs  r1, r10
    beq   whole
    stmia r1, {r5, r6}
    mov   r12, #0
2:  add   r12, r12, #1
    cmp   r12, r7                  @ drawn in the last step?
    str   r7, [r1, #8]
    ldr   r0, [r4]
    ldr   r2, [r1, #12]
    str   r0, [r1, #12]
    cmpeq r0, r2
    add   r5, r1, #16              @ (r5 = the last one's numbers, replaced as they are read)
    bne   store
    str   r0, [r11, #TMP]
    tst   r0, #2                   @ no turn
    add   r6, r4, #0x28
    add   r7, r11, #TMP+0x28
    mov   r8, #3
    beq   3f
    add   r5, r5, #36
    b     5f
3:  bl    ROW
    subs  r8, r8, #1
    bne   3b
5:  add   r6, r4, #0x4C
    add   r7, r11, #TMP+0x4C
    ldr   r0, [r4]
    tst   r0, #4                   @ no place
    addne r5, r5, #12
    bleq  THREE
    add   r6, r4, #4
    add   r7, r11, #TMP+4
    ldr   r0, [r4]
    tst   r0, #1                   @ no scale
    bleq  THREE
    add   r4, r11, #TMP
whole:
    pop   {r5-r11}
    ldr   r12, =0x01FF8008
    bx    r12
store:
    add   r6, r4, #0x28
    mov   r8, #12
4:  ldr   r0, [r6], #4
    str   r0, [r5], #4
    subs  r8, r8, #1
    bne   4b
    add   r6, r4, #4
    mov   r8, #3
4:  ldr   r0, [r6], #4
    str   r0, [r5], #4
    subs  r8, r8, #1
    bne   4b
    b     whole

@ Three numbers: [r7] = half way from [r5] to [r6]; [r5] = [r6]. A step of over 2.0 is not a movement.
THREE:
    ldmia r5, {r0, r1, r2}
    ldmia r6, {r3, r9, r10}
    stmia r5!, {r3, r9, r10}
    sub   r0, r0, r3
    sub   r1, r1, r9
    sub   r2, r2, r10
    add   r3, r3, r0, asr #1
    add   r9, r9, r1, asr #1
    add   r10, r10, r2, asr #1
    stmia r7, {r3, r9, r10}
    bx    lr

@ A row of a turn, the same way, and made as long as it was: the middle of two directions is shorter. e = 1 - (the
@ product of both); longer by 1 + e/4 + 3ee/32. Over 60 degrees apart: the current one.
ROW:
    push  {r4, r8, r11, lr}
    ldmia r5, {r0, r1, r2}
    ldmia r6!, {r3, r9, r10}
    stmia r5!, {r3, r9, r10}
    mul   r12, r0, r3
    mla   r12, r1, r9, r12
    mla   r12, r2, r10, r12
    rsb   r12, r12, #0x1000000
    asr   r12, r12, #12            @ e, 1.0 is 4096
    cmp   r12, #0x800
    bgt   1f
    cmp   r12, #0
    movlt r12, #0
    add   r0, r0, r3
    add   r1, r1, r9
    add   r2, r2, r10
    mul   r4, r12, r12
    add   r4, r4, r4, lsl #1
    lsr   r4, r4, #17
    add   r4, r4, r12, lsr #2
    add   r4, r4, #0x1000
    mul   r3, r0, r4
    mul   r9, r1, r4
    mul   r10, r2, r4
    asr   r3, r3, #13
    asr   r9, r9, #13
    asr   r10, r10, #13
1:  stmia r7!, {r3, r9, r10}
    pop   {r4, r8, r11, pc}
    .ltorg
