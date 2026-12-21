@ Physics, every pass. The integrator 0x02014100 builds a displacement per step from gravity, direction
@ and knockback, limits it, and adds it to the position.

@ IP: r0 = position, r1 = displacement per tick: adds this pass's share of each axis (EX).
@ Site 0x02014296 (Thumb blx), was `bl 0x02013CCC`. (The same call at 0x02013C94 adds what a contact pushes
@ the actor out: it is not per step and stays whole, or the actors sink in the ground.)
IP: push  {r4-r6, lr}
    mov   r4, r0
    mov   r5, r1
    mov   r6, #3
1:  ldr   r0, [r5], #4
    bl    EX
    ldr   r2, [r4]
    add   r2, r2, r0
    str   r2, [r4], #4
    subs  r6, r6, #1
    bne   1b
    pop   {r4-r6, pc}

@ EV5, EV6, EVD: a pair of bodies that touch, 0x0208179C. The game is told through [body+0x48] (hits,
@ pickups, triggers, walls), then [body+0x4C]. For an actor with physics the listener is 0x02013D00: it
@ adds the contact to what the late update will push the actor out of the wall or ground, then tells the
@ actor (0x02014BC8). The push is needed in every pass, the actor is told once per tick, in the LAST pass.
@ (Told in the middle of a tick, a player who was hit turned to where the blow moved them before the
@ logic changed their state, and then punched with their back to the enemy.)
@ Sites 0x0208181C and 0x02081878 (ARM bl), were `ldr r0,[r5,#0x48]` and `ldr r0,[r6,#0x48]`: not LAST,
@ only the listeners that end in 0x02013D00 (one thunk per class of actor) are called.
@ Site 0x02013D16 (Thumb blx), was `adds r0,r6,#0` + `adds r1,r5,#0`: not LAST, it ends after the push.
EV5: ldr r0, [r5, #0x48]
    b     1f
EV6: ldr r0, [r6, #0x48]
1:  ldr   r12, =DATA
    ldr   r12, [r12, #LAST]
    cmp   r12, #0
    bxne  lr
    cmp   r0, #0
    bxeq  lr
    push  {r1, r2}
    ldr   r1, [r0]
    ldr   r1, [r1]
    adr   r12, PUSHERS
2:  ldr   r2, [r12], #4
    cmp   r2, #0
    cmpne r2, r1
    bne   2b
    cmp   r2, #0
    moveq r0, #0
    pop   {r1, r2}
    bx    lr
PUSHERS: .word 0x02013E49, 0x0201C209, 0x020174C5, 0x0201B8ED, 0x020236E1, 0x020251CD, 0
EVD: mov  r0, r6
    mov   r1, r5
    ldr   r12, =DATA
    ldr   r12, [r12, #LAST]
    cmp   r12, #0
    ldreq r12, =0x02013D21
    bxeq  r12
    bx    lr

@ Knockback: a speed k (+0x12C) along a direction, that loses dk (+0x130) each step until it is <= 0.
@ IK: site 0x0201422E (Thumb blx), was `ldr r0,[pc,#0x9c]` + `ldr r0,[r7,r0]`: r0 = this pass's share of dk.
@ KT: site 0x020141BC (Thumb blx), was `ldr r1,[r0]` + `cmp r1,#0`: r1 = k as it was at the tick, so that
@   the passes of a tick move what the original's step did (with the k of each pass the push was 13-17 %
@   shorter). A k that ended goes to -dk, so that it stays ended between ticks.
@   The next instruction that reads k, 0x020141C2, takes it from r1.
IK: push  {lr}
    ldr   r0, [r7, #0x130]
    bl    EX
    pop   {pc}
KT: ldr   r1, [r0]
    ldr   r2, [r7, #0x130]
    ldr   r12, =DATA
    ldr   r3, [r12, #ACCB]
    cmp   r3, #0
    beq   1f
    ldr   r12, =SHARE
    mul   r3, r12, r3
    smull r12, r2, r3, r2
    add   r1, r1, r12, lsr #16
    add   r1, r1, r2, lsl #16
    cmp   r1, #0
    bx    lr
1:  cmp   r1, #0
    bxgt  lr
    cmp   r2, #0
    rsbgt r1, r2, #0
    strgt r1, [r0]
    cmp   r1, #0
    bx    lr

@ DY: how much the actor went down in this step, compared with fixed limits (on the ground, falling).
@ Site 0x02014302 (Thumb blx), was `subs r4,r1,r0` + `adds r0,r4,#0`: now per tick.
DY: push  {lr}
    sub   r0, r1, r0
    bl    PERDT
    mov   r4, r0
    pop   {pc}
    .ltorg
