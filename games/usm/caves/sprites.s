@ 2D sprites: the interface, and labels that follow things of the 3D scene. After the VBlank of the first half they go
@ halfway from the last step, after the second they are the step's own. The same entry with the same picture, no
@ further than 24 pixels away, counts as the same sprite.

@ r0 = 1: halfway, 0: whole (and kept as the last step's)
sprites:
    push  {r4-r11, lr}
    mov   r11, r0
    ldr   r4, =OAM_MAIN
    ldr   r5, =OAM_OLD
    ldr   r6, =0x07000000
    mov   r10, #2
1:  mov   r7, #128
2:  ldrd  r0, r1, [r4], #8
    ldrd  r2, r3, [r5]
    cmp   r11, #0
    strdeq r0, r1, [r5]
    beq   3f
    eor   r12, r1, r3
    movs  r12, r12, lsl #16     @ tile, priority, palette
    bne   3f
    eor   r12, r0, r2
    ldr   r8, =0xFE00FF00       @ shape, mode, affine, size and flips
    tst   r12, r8
    bne   3f
    sub   r8, r0, r2            @ y, 8 bits
    mov   r8, r8, lsl #24
    mov   r8, r8, asr #24
    add   r9, r8, #24
    cmp   r9, #48
    bhi   3f
    mov   r9, r0, lsr #16       @ x, 9 bits
    sub   r9, r9, r2, lsr #16
    mov   r9, r9, lsl #23
    mov   r9, r9, asr #23
    add   r12, r9, #24
    cmp   r12, #48
    bhi   3f
    mov   r8, r8, asr #1
    add   r8, r8, r2
    and   r8, r8, #0xFF
    mov   r9, r9, asr #1
    add   r9, r9, r2, lsr #16
    mov   r9, r9, lsl #23
    mov   r9, r9, lsr #7
    ldr   r12, =0x01FF00FF
    bic   r0, r0, r12
    orr   r0, r0, r8
    orr   r0, r0, r9
3:  strd  r0, r1, [r6], #8
    add   r5, r5, #8
    subs  r7, r7, #1
    bne   2b
    ldr   r4, =OAM_SUB
    subs  r10, r10, #1
    bne   1b
    pop   {r4-r11, lr}
    bx    lr

@ Only notes the sprites of this step
sprites_keep:
    ldr   r0, =OAM_MAIN
    ldr   r1, =OAM_OLD
    mov   r12, #2
1:  mov   r2, #256
2:  ldr   r3, [r0], #4
    str   r3, [r1], #4
    subs  r2, r2, #1
    bne   2b
    ldr   r0, =OAM_SUB
    subs  r12, r12, #1
    bne   1b
    bx    lr
    .ltorg
