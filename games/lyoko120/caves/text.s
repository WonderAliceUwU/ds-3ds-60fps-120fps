@ Text (and some icons) is not in the scene: the logic writes it straight into the list of hardware sprites, and the
@ function that draws sends the list and empties it. The second picture of a step needs it again.
@ OAMMGR: two of 0x1C bytes (one per screen): +0 screen, +8 sprites used, +0xE turns used. OAMBUF: 0x540 bytes each.
@ A copy: +0 the two managers, +0x40 and +0x440 their sprites. Two copies: this step's and the last one's.

@ KEEP: writes down what the logic drew. Uses r0-r3, r12.
KEEP:
    push  {r4-r9, lr}
    bl    KSETUP
    mov   r0, r4
    mov   r1, r8
    mov   r2, #0x38
    bl    KCOPY
1:  bl    KSIZE
    mov   r0, r5
    mov   r1, r6
    bl    KCOPY
    bl    KNEXT
    bne   1b
    pop   {r4-r9, pc}

@ KBACK: puts it back.
KBACK:
    push  {r4-r9, lr}
    bl    KSETUP
    mov   r0, r8
    mov   r1, r4
    mov   r2, #0x38
    bl    KCOPY
1:  bl    KSIZE
    mov   r0, r6
    mov   r1, r5
    bl    KCOPY
    bl    KNEXT
    bne   1b
    pop   {r4-r9, pc}

@ r4 manager, r5 its sprites, r6 the copy of them, r7 how many are left, r8 this step's copy, r9 the last step's
KSETUP:
    ldr   r4, =OAMMGR
    ldr   r5, =OAMBUF
    ldr   r8, =OAMCOPY
    ldr   r0, =DATA
    ldr   r0, [r0, #WHICH]
    add   r9, r8, #0x840
    cmp   r0, #0
    movne r0, r8
    movne r8, r9
    movne r9, r0
    add   r6, r8, #0x40
    mov   r7, #2
    bx    lr
KNEXT:
    add   r4, r4, #0x1C
    add   r5, r5, #0x540
    add   r6, r6, #0x400
    subs  r7, r7, #1
    bx    lr
@ r2 = bytes in use (the turns are inside the sprites' memory)
KSIZE:
    ldrh  r2, [r4, #8]
    ldrh  r3, [r4, #0xE]
    cmp   r2, r3, lsl #2
    movcc r2, r3, lsl #2
    cmp   r2, #128
    movhi r2, #128
    mov   r2, r2, lsl #3
    bx    lr
@ r2 bytes from r0 to r1
KCOPY:
    subs  r2, r2, #8
    bxlt  lr
    ldr   r3, [r0], #4
    ldr   r12, [r0], #4
    str   r3, [r1], #4
    str   r12, [r1], #4
    b     KCOPY

@ KHALF: every one that was there in the last step (same place in the list, same shape and image) goes half way.
KHALF:
    push  {r4-r11, lr}
    bl    KSETUP
    mov   r8, r9                   @ r8 the last step's managers, r9 its sprites
    add   r9, r9, #0x40
1:  ldrh  r10, [r4, #8]
    ldrh  r0, [r8, #8]
    cmp   r10, r0
    movhi r10, r0
    mov   r11, r9
    mov   r12, r5
2:  subs  r10, r10, #1
    blt   5f
    ldrh  r0, [r12, #4]
    ldrh  r1, [r11, #4]
    cmp   r0, r1
    bne   4f
    ldr   r0, [r12]                @ y 0-7, x 16-24
    ldr   r1, [r11]
    cmp   r0, r1
    beq   4f
    eor   r2, r0, r1
    bics  r2, r2, #0xFF
    bics  r2, r2, #0xFF0000
    bics  r2, r2, #0x01000000
    bne   4f
    sub   r2, r0, r1
    mov   r2, r2, lsl #24
    mov   r2, r2, asr #24          @ how far down
    mov   r3, r0, lsl #7
    sub   r3, r3, r1, lsl #7
    mov   r3, r3, asr #23          @ how far right
    add   r1, r2, #64
    cmp   r1, #128
    addcc r1, r3, #64
    cmpcc r1, #128
    bcs   4f
    ldrh  r0, [r12]
    sub   r1, r0, r2, asr #1
    and   r1, r1, #0xFF
    bic   r0, r0, #0xFF
    orr   r0, r0, r1
    strh  r0, [r12]
    ldrh  r0, [r12, #2]
    sub   r1, r0, r3, asr #1
    mov   r1, r1, lsl #23
    mov   r0, r0, lsr #9
    mov   r0, r0, lsl #9
    orr   r0, r0, r1, lsr #23
    strh  r0, [r12, #2]
4:  add   r11, r11, #8
    add   r12, r12, #8
    b     2b
5:  add   r9, r9, #0x400
    add   r8, r8, #0x1C
    bl    KNEXT
    bne   1b
    pop   {r4-r11, pc}
    .ltorg
