@ rand(low, high) of the game (0x0202450C): the n-th number of a list per place in the code and seed, so a decision gets the
@ same number whatever the steps a second. Only for notes/fair.py; never in the codes.
    .arm
    push  {r0, r1, r4, lr}
    ldr   r2, =0x02001D00       @ counters, one per place; +0x100 = seed
    mov   r3, lr, lsr #1
    eor   r3, r3, r3, lsr #6
    and   r3, r3, #63
    ldr   r12, [r2, r3, lsl #2]
    add   r12, r12, #1
    str   r12, [r2, r3, lsl #2]
    ldr   r0, [r2, #0x100]
    eor   r0, r0, lr
    ldr   r3, =0x9E3779B1
    mul   r1, r0, r3
    mla   r0, r12, r3, r1
    eor   r0, r0, r0, lsr #15
    ldr   r3, =0x85EBCA77
    mul   r1, r0, r3
    eor   r1, r1, r1, lsr #13
    ldr   r3, =0xC2B2AE3D
    mul   r0, r1, r3
    mov   r2, r0, lsr #17
    pop   {r0, r1, r4, lr}
    sub   r1, r1, r0
    add   r1, r1, #1
    mul   r3, r1, r2
    add   r0, r0, r3, asr #15
    bx    lr
    .ltorg
