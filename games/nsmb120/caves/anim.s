@ Poses half way. A model has two lists of animations at work: joints (+0x14) and materials (+0xC). Each one: +0 frame
@ (1/4096), +4 how much it counts when two are mixed, +8 its data (number of frames at +4), +0x10 the next one. The game's
@ own library takes frames that are not whole. Only for the drawing: the real ones are put back after it.
@ Notes of a step: frame, share, data, animation; AMAX of them, in one of two buffers (ABASE).

@ ASWAP: end of SWAPREC: r0 DATA, r12 0. A new step. And DIVWAIT is put in its place, in each step.
ASWAP:
    add   r0, r0, #ACUR           @ ACUR, APREV, ABASE
    ldmia r0, {r1-r3}
    eor   r3, r3, #AMAX * 16
    stmia r0, {r12}
    stmib r0, {r1, r3}
    ldr   r1, =0x01FF8054
    ldr   r2, =DIVJUMP
    str   r2, [r1]
    bx    lr

@ ANIMS: r5 a model about to be drawn, r4 DATA. Notes its animations and, in MODE 1, puts them half way. Returns r8 their
@ notes and r9 how many bytes. Changes r0-r3, r10-r12.
ANIMS:
    push  {r6, r7, lr}
    ldr   r8, =ABUF
    ldr   r9, [r4, #ABASE]
    eor   r11, r9, #AMAX * 16
    add   r11, r11, r8            @ the last step's
    add   r8, r8, r9
    ldr   r10, [r4, #ACUR]
    add   r8, r8, r10, lsl #4
    mov   r7, r8
    ldr   r6, [r5, #0x14]
    bl    1f
    ldr   r6, [r5, #0xC]
    bl    1f
    sub   r9, r7, r8
    pop   {r6, r7, pc}
1:  cmp   r6, #0
    cmpne r10, #AMAX
    bxeq  lr
    ldmia r6, {r0-r2}
    stmia r7!, {r0-r2, r6}
    add   r10, r10, #1
    str   r10, [r4, #ACUR]
    ldr   r3, [r4, #MODE]
    cmp   r3, #1
    ldreq r9, [r4, #APREV]
    movne r9, #0
    mov   r12, r11
2:  subs  r9, r9, #1
    bmi   4f
    add   r12, r12, #16
    ldr   r3, [r12, #-4]
    cmp   r3, r6
    ldreq r3, [r12, #-8]
    cmpeq r3, r2
    bne   2b
    ldr   r3, [r12, #-12]
    add   r1, r1, r3
    mov   r1, r1, asr #1
    str   r1, [r6, #4]
    ldr   r3, [r12, #-16]
    ldrh  r2, [r2, #4]            @ frames of the whole animation: more than half of it in a step is once around
    mov   r2, r2, lsl #12
    sub   r3, r0, r3
    cmp   r3, r2, asr #1
    subgt r3, r3, r2
    cmn   r3, r2, asr #1
    addlt r3, r3, r2
    add   r1, r3, #ACUT           @ further than this: it began again
    cmp   r1, #ACUT * 2
    bhi   4f
    subs  r0, r0, r3, asr #1
    addmi r0, r0, r2
    str   r0, [r6]
4:  ldr   r6, [r6, #0x10]
    b     1b
