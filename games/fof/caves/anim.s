@ Animations: they advance every pass, the logic sees the frames of the original.

@ AS: the animation player 0x020714F8 adds a speed to the frame each step. Sites 0x02071520 and 0x02071544
@ (ARM bl), were `ldr r0,[r8,#0x18]`: the exact share.
AS: ldr   r0, [r8, #0x18]
    b     EX
@ AB: cross-fade, a rate added to a ratio each step. Site 0x02071630 (ARM bl), was `ldr r2,[r8,#0x1c]`.
AB: push  {r0, lr}
    ldr   r0, [r8, #0x1c]
    bl    EX
    mov   r2, r0
    pop   {r0, pc}

@ FG: the frame as the logic sees it. The getter 0x020150A8(out, actor) has 58 callers and many test exact
@ frames (hits, sounds). Returns it rounded to the nearest multiple of the speed s, which are the frames
@ the original goes through. Backwards or stopped (s <= 0 or f < 0): as it is.
@ The getter does not save lr, so its site is a jump: 0x020150A8 (Thumb) `ldr r2,[pc,#0]` + `bx r2` + .word FG.
FG: ldr   r2, [r1, #0xd8]
    cmp   r2, #0
    ldrne r1, [r1, #0xdc]
    cmpne r1, #0
    ldreq r2, =0xFFFFF000
    streq r2, [r0]
    bxeq  lr
    ldr   r2, [r1, #0x10]
    ldr   r2, [r2]
    ldr   r3, [r1, #0x18]
    ldrb  r12, [r1, #0x20]
    tst   r12, #1
    bne   9f
    cmp   r3, #0
    ble   9f
    cmp   r2, #0
    blt   9f
    push  {r4}
    mov   r12, r3
    mov   r4, r2
1:  cmp   r12, r4, lsr #1
    movls r12, r12, lsl #1
    bls   1b
2:  cmp   r4, r12
    subhs r4, r4, r12
    cmp   r12, r3
    movhi r12, r12, lsr #1
    bhi   2b
    sub   r1, r2, r4
    cmp   r4, r3, lsr #1
    addhs r1, r1, r3
    pop   {r4}
    str   r1, [r0]
    bx    lr
9:  str   r2, [r0]
    bx    lr
    .ltorg
