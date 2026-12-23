@ LOWHALF: r4 DATA. The layers of the lower screen: the game's object has x (4 words), y (4 words) and which are new (4
@ bytes), and 0x0200578C sends the new ones after the wait of a step. LOWLAST: where they were in the last one.
LOWHALF:
    push  {r4-r8, lr}
    ldr   r5, =0x020859B8
    add   r8, r5, #0x20
    ldr   r6, =DATA + LOWLAST
    ldr   r7, =0x04001010
    mov   r4, #4
1:  ldr   r0, [r5]
    ldr   r1, [r6]
    bl    2f
    mov   r12, r0
    ldr   r0, [r5, #0x10]
    ldr   r1, [r6, #0x10]
    bl    2f
    orr   r12, r12, r0, lsl #16
    ldrb  r0, [r8], #1
    cmp   r0, #0
    strne r12, [r7]
    add   r7, r7, #4
    add   r5, r5, #4
    add   r6, r6, #4
    subs  r4, r4, #1
    bne   1b
    pop   {r4-r8, pc}
2:  sub   r2, r0, r1              @ they go around at 512
    mov   r2, r2, lsl #23
    mov   r2, r2, asr #23
    add   r3, r2, #64
    cmp   r3, #128
    subls r0, r0, r2, asr #1
    mov   r0, r0, lsl #23
    mov   r0, r0, lsr #23
    bx    lr
