@ SHRINK: in place of the app's "start of the step" (vtable + 0xA8) until it has worked once. The heap's free blocks are a
@ list from [0x02244BB8] (+4 next, +8 bytes): the one that ends where the heap ends gives its last RES bytes.
SHRINK:
    push  {r0-r4, lr}
    ldr   r1, =0x02244BB8
    ldr   r1, [r1]
    ldr   r3, =TOP
1:  cmp   r1, #0
    beq   3f
    ldr   r2, [r1, #8]
    add   r0, r1, r2
    cmp   r0, r3
    ldrne r1, [r1, #4]
    bne   1b
    subs  r2, r2, #RES
    bls   3f
    cmp   r2, #0x100
    bcc   3f
    str   r2, [r1, #8]
    ldr   r1, =BASE                @ clean, for what the code below keeps there
    mov   r0, #0
2:  str   r0, [r1], #4
    cmp   r1, r3
    bne   2b
    ldr   r1, =FLAG
    ldr   r0, =OK
    str   r0, [r1]
3:  pop   {r0-r4, lr}
    ldr   r12, =0x0204027D
    bx    r12
    .ltorg
