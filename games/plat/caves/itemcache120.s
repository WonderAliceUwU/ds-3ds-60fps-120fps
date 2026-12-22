@ Pokemon Platinum (US), 120 fps (F = 4 only): at the end of every tile the game reads the data of the same two
@ items from the card again (5 KB with the archive's tables). The card is as slow with a faster ARM9, so that step
@ did not fit in 1/120 s where the rest is heavy (large cities): one image lost per tile, 5 % slower running.
@ This keeps the last items read in RAM. Built at 0x023DFEA0 by notes/build_codes.py.
@ Entry hook at 0x020069A8 for a function whose r0-r3 are all arguments: Thumb bx pc + nop, ARM ldr pc,[pc,#-4] + literal.
@ void *load(r0 archive path, r1 member, r2 heap, r3 offset, [sp] size (0 = all), [sp,#4] from the heap's end)
@ CACHE 0x023DEE00 (not written by the codes): 8 entries of {0x5A000000 | member, 36 bytes} (an item has 34).
load:
    stmfd sp!, {r3, r4, r5, r6, r7, lr}
    ldr   r12, litPath
    cmp   r0, r12
    ldreq r12, [sp, #24]        @ only whole items
    orreq r12, r12, r3
    cmpeq r12, #0
    bne   2f
    ldr   r5, litCache
    mov   r12, r1, lsr #2
    and   r12, r12, #7
    add   r12, r12, r12, lsl #2
    add   r5, r5, r12, lsl #3
    orr   r6, r1, #0x5A000000
    ldr   r12, [r5]
    cmp   r12, r6
    bne   1f
    ldr   r3, [sp, #28]         @ known: give a copy in a block of the heap asked for
    mov   r0, r2
    mov   r1, #34
    cmp   r3, #0
    ldreq r12, litAlloc
    ldrne r12, litAllocEnd
    mov   lr, pc
    bx    r12
    add   r5, r5, #4
    mov   r7, #36
3:  subs  r7, r7, #4
    ldr   r12, [r5, r7]
    str   r12, [r0, r7]
    bne   3b
    ldmfd sp!, {r3, r4, r5, r6, r7, lr}
    bx    lr
1:  ldr   r12, [sp, #28]
    str   r12, [sp, #-4]!
    str   r3, [sp, #-4]!        @ size 0
    bl    orig
    add   sp, sp, #8
    str   r6, [r5], #4
    mov   r7, #36
4:  subs  r7, r7, #4
    ldr   r12, [r0, r7]
    str   r12, [r5, r7]
    bne   4b
    ldmfd sp!, {r3, r4, r5, r6, r7, lr}
    bx    lr
orig:
    stmfd sp!, {r3, r4, r5, r6, r7, lr}
2:  sub   sp, sp, #0x60         @ the replaced instructions
    mov   r5, r1
    mov   r1, #0
    mov   r4, r0
    str   r1, [sp, #0x14]
    ldr   r12, litOrig
    bx    r12
litPath:     .word 0x020FFD28
litCache:    .word 0x023DEE00
litAlloc:    .word 0x02018145
litAllocEnd: .word 0x02018185
litOrig:     .word 0x020069B5
