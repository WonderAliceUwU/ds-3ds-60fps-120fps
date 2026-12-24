@ Animations half way: the joints of characters, objects and balloons, and textures that slide. The library works a pose
@ out from a frame number while it draws. In the picture in between it is given the number half way between the last
@ step's and this one's; the game's own number is not touched, so it counts once a step as always.
@ HALF: 1 while the picture in between is drawn (0 if the camera has just cut).
@
@ ANIM: r1 = animation (frame number +0, resource +8). Out: r4, r5 = the frame number in the last step and in this
@ one, eq = there is nothing to put half way. Each animation drawn has a line in ANMT: address, step, frame, last frame.
@ Changes r6, r7, r12. One that is drawn with several numbers in the same step (shared) is left as it is.
ANIM:
    push  {r2, r3, r8, lr}
    ldr   r12, =DATA
    ldr   r5, [r1]
    ldr   r7, [r12, #STEP]
    mov   r4, r1, lsr #2
    eor   r4, r4, r4, lsr #6
    and   r4, r4, #63
    ldr   r6, =ANMT
    add   r4, r6, r4, lsl #4
    mov   r8, #8                  @ up to 8 lines from its own
    mov   r3, #0                  @ the first one not in use
1:  ldr   r6, [r4]
    cmp   r6, r1
    beq   3f
    cmp   r3, #0
    bne   2f
    ldr   r6, [r4, #4]
    sub   r6, r7, r6
    cmp   r6, #1
    movhi r3, r4
2:  add   r4, r4, #16
    subs  r8, r8, #1
    bne   1b
    movs  r4, r3
    beq   9f                      @ no room (never seen): eq
    str   r1, [r4]
    str   r8, [r4, #4]            @ r8 = 0: a step long ago
3:  ldr   r6, [r4, #4]
    ldr   r3, [r4, #8]
    cmp   r6, r7
    beq   4f
    str   r7, [r4, #4]
    str   r5, [r4, #8]
    add   r6, r6, #1
    cmp   r6, r7
    movne r3, r5                  @ not drawn in the last step
    ldreq r2, [r4, #12]
    cmpeq r2, #0x80000000
    strne r3, [r4, #12]
    b     5f
4:  cmp   r3, r5
    movne r2, #0x80000000         @ several numbers in one step
    strne r2, [r4, #12]
5:  ldr   r4, [r4, #12]
    cmp   r4, #0x80000000
    beq   9f
    ldr   r12, [r12, #HALF]
    cmp   r12, #0
9:  pop   {r2, r3, r8, pc}

@ JOINT: site 0x02015284 (ARM b), was `ldr r12, [r1]`: r0 = resource, r1 = animation, r2 = joint, r3 = result; the site
@ has pushed lr and a word. Half way between two frames the library mixes the two poses itself (turns too, and it makes
@ them turns again), if bit 0 of the resource's flags asks for it.
JOINT:
    push  {r4-r7}
    bl    ANIM
    beq   whole
    ldr   r6, [r0, #8]
    tst   r6, #1                  @ without its flag the real picture shows whole frames
    moveq r4, r4, asr #12
    moveq r4, r4, lsl #12
    moveq r5, r5, asr #12
    moveq r5, r5, lsl #12
    subs  r7, r5, r4
    beq   whole
    ldrh  r12, [r0, #4]
    cmp   r5, r12, lsl #12
    bge   whole
    cmp   r4, #0
    cmpge r5, #0
    blt   whole
    add   r7, r7, #0x2000
    cmp   r7, #0x4000
    bhi   whole                   @ started again (a loop, or the next big sign)
    add   r12, r4, r5
    mov   r12, r12, asr #1
    push  {r0, r6}
    orr   r6, r6, #1
    str   r6, [r0, #8]
    mov   r1, r2
    mov   r2, r12
    ldr   r12, =0x02014C5C
    blx   r12
    pop   {r0, r6}
    str   r6, [r0, #8]
    pop   {r4-r7}
    add   sp, sp, #4
    pop   {pc}
whole:
    pop   {r4-r7}
    ldr   r12, [r1]
    ldr   pc, =0x02015288

@ SLIDE: site 0x0201578C (ARM b), was `ldr r12, [r1]`: r0 = result, r1 = animation, r2 = material; the site has pushed
@ r4 and lr. The library has no half frames here: both frames are worked out and averaged. A texture repeats, so a
@ place counts without its whole turns, and the end of a loop slides on. What moves too much in a step is not a
@ slide but another drawing of a sheet, or a tremble: then everything stays as in this step.
@ Result: flags +0 (1 no scale, 2 no turn, 4 no place), scale +0x18, sine and cosine +0x20, place +0x24.
SLIDE:
    push  {r4-r11}
    bl    ANIM
    beq   7f
    mov   r4, r4, asr #12
    mov   r5, r5, asr #12
    cmp   r4, r5
    beq   7f
    push  {r0, r1, r2}
    sub   sp, sp, #20
    mov   r8, r0
    ldr   r9, [r1, #8]
    mov   r10, r2, lsl #16
    mov   r10, r10, lsr #16
    mov   r2, r4
    bl    EVAL
    add   r12, r8, #0x18
    ldmia r12, {r0-r3, r12}
    stmia sp, {r0-r3, r12}
    ldr   r11, [r8]
    mov   r2, r5
    bl    EVAL
    @ all five within limits?
    mov   r7, #0
1:  bl    DIFF
    cmp   r1, #0
    rsblt r1, r1, #0
    cmp   r7, #12
    blo   2f
    cmp   r1, #0xF0
    cmphi r1, #0x100
    bls   3f
    sub   r1, r1, #0x190          @ some slide by 0.1 a step
    cmp   r1, #0x14
    bhi   6f
    b     3f
2:  cmp   r1, #0x200
    bhi   6f
3:  add   r7, r7, #4
    cmp   r7, #20
    bne   1b
    mov   r7, #0
4:  bl    DIFF
    add   r3, r8, #0x18
    ldr   r0, [r3, r7]
    sub   r0, r0, r1, asr #1
    cmp   r7, #8
    bne   5f
    ldrsh r0, [r3, #10]           @ the cosine; DIFF's is the sine
    ldrsh r1, [sp, #10]
    add   r0, r0, r1
    mov   r0, r0, asr #1
    strh  r0, [r3, #10]
    ldrsh r0, [r3, #8]
    ldrsh r1, [sp, #8]
    add   r0, r0, r1
    mov   r0, r0, asr #1
    strh  r0, [r3, #8]
    b     8f
5:  str   r0, [r3, r7]
8:  add   r7, r7, #4
    cmp   r7, #20
    bne   4b
    ldr   r0, [r8]                @ something is there if it is in one of the two
    and   r1, r0, r11
    and   r1, r1, #7
    bic   r0, r0, #7
    orr   r0, r0, r1
    str   r0, [r8]
6:  add   sp, sp, #20
    pop   {r0, r1, r2}
    pop   {r4-r11}
    mov   r4, r0
    ldr   pc, =0x020157AC
7:  pop   {r4-r11}
    ldr   r12, [r1]
    ldr   pc, =0x02015790
@ value r7 of this step's result less the last step's (on the stack)
DIFF:
    add   r3, r8, #0x18
    cmp   r7, #8
    beq   1f
    ldr   r0, [r3, r7]
    ldr   r1, [sp, r7]
    sub   r1, r0, r1
    bxlo  lr
    mov   r1, r1, lsl #20
    mov   r1, r1, asr #20
    bx    lr
1:  ldrsh r0, [r3, #8]            @ the turn: the bigger of the two
    ldrsh r1, [sp, #8]
    subs  r1, r0, r1
    rsbmi r1, r1, #0
    ldrsh r0, [r3, #10]
    ldrsh r2, [sp, #10]
    subs  r0, r0, r2
    rsbmi r0, r0, #0
    cmp   r0, r1
    movhi r1, r0
    bx    lr
EVAL:                              @ r2 = frame; what the resource leaves out keeps the neutral value
    add   r12, r8, #0x18
    mov   r0, #0x1000
    mov   r1, #0x1000
    str   r0, [r12], #4
    str   r1, [r12], #4
    mov   r0, #0x10000000
    str   r0, [r12], #4
    mov   r0, #0
    str   r0, [r12], #4
    str   r0, [r12]
    mov   r0, r9
    mov   r1, r10
    mov   r3, r8
    ldr   pc, =0x02015894
    .ltorg
