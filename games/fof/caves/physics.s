@ Physics, every pass. The integrator 0x02014100 builds a displacement per step from gravity, direction
@ and knockback, limits it, and adds it to the position.

@ IP: r0 = position (actor + 0x2C), r1 = displacement per tick: adds this pass's share of each axis (EX).
@ Site 0x02014296 (Thumb blx), was `bl 0x02013CCC`.
@ PU: r0 = position, r1 = what the contacts push the actor out: added whole (a share of it would let the
@ actors sink in the ground). Site 0x02013C94 (Thumb blx, late update), was the same `bl 0x02013CCC`.
@
@ In the original an actor goes a whole step into the ground, a wall or another actor before it is pushed
@ out, and it is there that collisions are looked at: a blow that just reaches needs that depth. With
@ short passes the actors hardly overlap, and those blows missed. So PU adds up what it pushed in the
@ passes between collision events, and in the LAST pass IP takes it back: the collision that the game is
@ told about finds the actor exactly where the original's was. The push of that pass is then the whole
@ one, before anything is drawn.
@ PIT: in one boss level the hero's update (0x02032724, once per tick) holds a fallen hero at y = -7. An
@ actor that is exactly there does not go down, or he sank 0.3 units and came back 20 times a second.
    .equ PIT, 0xFFFF9000
IP: push  {r4-r8, lr}
    mov   r4, r0
    mov   r5, r1
    ldr   r7, =DATA
    ldr   r0, [r7, #LAST]
    cmp   r0, #0
    beq   3f
    bl    PFIND
    bne   3f
    mov   r0, #0
    str   r0, [r12], #8           @ taken
    ldmia r12, {r1-r3}
    ldmia r4, {r0, r6, r8}
    sub   r0, r0, r1
    sub   r6, r6, r2
    sub   r8, r8, r3
    stmia r4, {r0, r6, r8}
3:  mov   r6, #3
1:  ldr   r8, [r5], #4
    mov   r0, r8
    bl    EX
    ldr   r2, [r4]
    cmp   r6, #2                  @ y
    bne   2f
    sub   r1, r8, r0
    str   r1, [r7, #REST]
    ldr   r12, =PIT
    cmp   r2, r12
    bne   2f
    cmp   r0, #0
    movlt r0, #0
2:  add   r2, r2, r0
    str   r2, [r4], #4
    subs  r6, r6, #1
    bne   1b
    pop   {r4-r8, pc}
PU: push  {r4-r8, lr}
    mov   r4, r0
    ldmia r1, {r5, r6, r8}
    ldmia r4, {r1-r3}
    add   r1, r1, r5
    add   r2, r2, r6
    add   r3, r3, r8
    stmia r4, {r1-r3}
    ldr   r7, =DATA
    ldr   r0, [r7, #LAST]
    cmp   r0, #0
    popne {r4-r8, pc}
    orrs  r0, r5, r6
    orrseq r0, r0, r8
    popeq {r4-r8, pc}
    bl    PFIND
    beq   1f
    movs  r12, r1                 @ a free entry
    popeq {r4-r8, pc}
    ldr   r0, [r7, #STAMP]
    str   r4, [r12], #4
    stmia r12, {r0, r5, r6, r8}
    pop   {r4-r8, pc}
1:  add   r12, r12, #8
    ldmia r12, {r1-r3}
    add   r1, r1, r5
    add   r2, r2, r6
    add   r3, r3, r8
    stmia r12, {r1-r3}
    pop   {r4-r8, pc}
@ PFIND: r4 = position, r7 = DATA. eq: r12 = its entry of this tick. ne: r1 = a free entry or 0.
PFIND: push {r5, r6}
    ldr   r5, [r7, #STAMP]
    ldr   r12, =PUSH
    mov   r1, #0
    mov   r6, #MAXPUSH
1:  ldmia r12, {r0, r2}
    cmp   r0, #0
    cmpne r2, r5
    movne r0, #0                  @ from another tick
    cmp   r0, #0
    moveq r1, r12
    cmp   r0, r4
    beq   2f
    add   r12, r12, #20
    subs  r6, r6, #1
    bne   1b
    cmp   r4, #0
2:  pop   {r5, r6}
    bx    lr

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

@ DY: how much the actor went down since the last step, compared with fixed limits (on the ground, falling;
@ flags +0x156..+0x158). Site 0x02014302 (Thumb blx), was `subs r4,r1,r0` + `adds r0,r4,#0`; r1 = y after the
@ physics of the pass before (the LAST one, whose depth is the original's), r0 = y now. On the tick pass the
@ rest of the step is added, so the flags are the original's; between ticks they are left alone.
DY: ldr   r12, =DATA
    ldr   r3, [r12, #TICK]
    cmp   r3, #0
    ldreq r12, =0x02014337
    bxeq  r12
    sub   r4, r1, r0
    ldr   r0, [r12, #REST]
    sub   r4, r4, r0
    mov   r0, r4
    bx    lr
    .ltorg
