@ The clock: which passes are ticks, how long this pass is, and at what rate the display refreshes.

@ TKM: once per main loop pass, before any task. Site 0x02000C70 (ARM bl), was `bl 0x020935A4`
@ (scheduler), which it jumps to at the end. Fills DT, R, RP, N, TICK, STAMP, ACC, ACCB, LAST, CARRY.
@ - LAST: in the original a step is logic, movement, collisions, so what a collision sets (a hit, a wall)
@   is read by the logic before anything moves again. LAST marks the pass that should be followed by a
@   tick, and only that one gives the collision events (EV5). A tick comes always and only after LAST: if
@   a pass is longer or shorter than the one before, the difference goes to the next one (CARRY).
@ - The main loop does not wait for a VBlank when a pass took longer than its period - 3000 us, so two
@   passes could fall in the same VBlank. In gameplay TKM waits for the next one (0x020B3F70).
@ - A pass longer than a tick counts as one tick: the game slows down, like the original.
@ - Front-end menus (FRONT recent) keep the original 50000 us tasks: every pass is a whole tick.
@ - F = 4: steps are 1/120 s. While the display refreshes at 60 Hz (menus, videos, other emulators) a
@   VBlank counts as two, so the same codes give 60 fps there. REFRESH gets 2 while actors run and 1
@   elsewhere, only where it does not read 0, and the main loop's period follows (8333 or 16667 us).
@   Wireless stays at 60 Hz: the parent console sends one exchange per VBlank, and at 120 the other one
@   ran up to twice as fast as the parent and lost it.
TKM: push  {r4-r8, lr}
    ldr   r4, =DATA
    ldr   r0, [r4, #READY]
    cmp   r0, #1
    beq   7f
    mov   r0, #0                  @ first pass ever: clear the block, then let the other caves in
    mov   r1, #DATASZ
8:  subs  r1, r1, #4
    str   r0, [r4, r1]
    bne   8b
    mov   r0, #1
    str   r0, [r4, #READY]
7:
    ldr   r5, =VBLANKS
    ldr   r6, [r5]                @ v
    ldr   r7, [r4, #GAME]
    sub   r7, r6, r7              @ VBlanks since the actors last ran
    ldr   r0, [r4, #FRONT]
    sub   r0, r6, r0
    cmp   r0, #8
    blo   front
    ldr   r1, [r4, #PREVV]
    cmp   r1, r6
    bne   1f
    cmp   r7, #16
    bhs   1f
    ldr   r12, =0x020B3F70
    blx   r12
    ldr   r6, [r5]
1:  ldr   r1, [r4, #PREVV]
    str   r6, [r4, #PREVV]
    sub   r2, r6, r1
    .if F == 4
    ldr   r0, [r4, #HZ]
    cmp   r0, #2
    movne r2, r2, lsl #1
    .endif
    cmp   r2, #P
    movhi r2, #P                  @ length of the pass (a counter that went back also gives P)
    mov   r8, r2
    ldr   r3, [r4, #CARRY]
    add   r2, r2, r3              @ with what the pass before left, 0..P
    mov   r3, #0
    cmp   r2, #0
    movlt r3, r2
    movlt r2, #0
    subs  r12, r2, #P
    movgt r3, r12
    movgt r2, #P
    cmp   r3, #P
    movgt r3, #P
    ldr   r0, [r4, #R]
    str   r0, [r4, #RP]
    add   r1, r0, r2
    sub   r7, r1, #P
    ldr   r12, [r4, #LAST]
    cmp   r12, #0
    beq   5f
    cmp   r7, #0                  @ after LAST: a tick, now. If the pass was short, borrow
    addlt r3, r3, r7
    movlt r7, #0
    mov   r1, r7
    mov   r12, #1
    b     6f
5:  cmp   r7, #0                  @ no LAST yet: stay at P at most and leave the rest
    addgt r3, r3, r7
    movgt r1, #P
    mov   r12, #0
6:  str   r3, [r4, #CARRY]
    str   r1, [r4, #R]
    str   r12, [r4, #N]
    str   r12, [r4, #TICK]
    sub   r2, r1, r0
    cmp   r12, #0
    addne r2, r2, #P
    str   r2, [r4, #DT]
    add   r1, r1, r8
    cmp   r1, #P
    mov   r1, #0
    movge r1, #1
    str   r1, [r4, #LAST]
    ldr   r0, [r4, #ACC]
    cmp   r12, #0
    movne r0, #0
    str   r0, [r4, #ACCB]
    add   r0, r0, r2
    cmp   r0, #P
    movhi r0, #P
    str   r0, [r4, #ACC]
    mov   r3, r12
    ldr   r7, [r4, #GAME]
    sub   r7, r6, r7
    b     2f
front:
    str   r6, [r4, #PREVV]
    mov   r0, #P
    str   r0, [r4, #DT]
    str   r0, [r4, #ACC]
    mov   r0, #0
    str   r0, [r4, #R]
    str   r0, [r4, #RP]
    str   r0, [r4, #ACCB]
    str   r0, [r4, #CARRY]
    mov   r3, #1
    str   r3, [r4, #LAST]
    str   r3, [r4, #N]
    str   r3, [r4, #TICK]
    mvn   r7, #0                  @ not gameplay
2:  mov   r0, #0
    str   r0, [r4, #CUR]
    cmp   r3, #0
    ldrne r1, [r4, #STAMP]
    addne r1, r1, #1
    strne r1, [r4, #STAMP]
    strne r0, [r4, #NACT]
    .if F == 4
    ldr   r1, =REFRESH
    ldr   r2, [r1]
    mov   r0, #1
    cmp   r2, #2
    bne   3f
    ldr   r12, =0x0210FEB4        @ PXI callback 10: set while wireless is on
    ldr   r12, [r12]
    cmp   r12, #0
    bne   3f
    cmp   r7, #16
    movlo r0, #2
3:  cmp   r2, #0
    strne r0, [r1]
    str   r0, [r4, #HZ]
    cmp   r0, #2
    ldreq r0, =8333
    ldrne r0, =16667
    ldr   r1, =FRAMEUS
    str   r0, [r1]
    .endif
    bl    CAMW
    pop   {r4-r8, lr}
    ldr   pc, =0x020935A4

@ PA, PB: the scheduler reads a task's period, for the timer slot and for the early-run test.
@ Sites 0x020936F4 (bl), was `ldr r1,[r2,#0x18]`, and 0x020937D4 (bl), was `ldr r0,[r5,#0x18]`.
@ MAP: r1 = period, r12 free. 50000 becomes the main loop's period (every pass), except in the front-end.
PA: ldr   r1, [r2, #0x18]
    push  {r0, lr}
    bl    MAP
    pop   {r0, pc}
PB: ldr   r0, [r5, #0x18]
    push  {r1, lr}
    mov   r1, r0
    bl    MAP
    mov   r0, r1
    pop   {r1, pc}
MAP: ldr  r12, =50000
    cmp   r1, r12
    bxne  lr
    ldr   r12, =DATA
    ldr   r12, [r12, #FRONT]
    ldr   r0, =VBLANKS
    ldr   r0, [r0]
    sub   r0, r0, r12
    cmp   r0, #8
    ldrhs r1, =FRAMEUS
    ldrhs r1, [r1]
    bx    lr

@ RUNG: the scheduler's run-task 0x0209354C calls the task's update (r0 = task, r1 = update). Site
@ 0x02093570 (ARM bl), was `blx r1`. Between ticks, of the 50000 us tasks only these run: actors,
@ animation, collisions, late update + camera, and the two 3D render tasks. All others keep the original
@ 20 Hz: input, HUD, 2D sprites, character swap, and every countdown that is "one per run".
@ Tasks with another period are not touched. The front-end menu manager (0x0210495C) stamps FRONT.
RUNG: ldr r2, [r0]
    ldr   r3, =0x0210495C
    cmp   r2, r3
    bne   1f
    ldr   r3, =VBLANKS
    ldr   r3, [r3]
    ldr   r12, =DATA
    str   r3, [r12, #FRONT]
    bx    r1
1:  ldr   r12, =DATA
    ldr   r12, [r12, #TICK]
    cmp   r12, #0
    bxne  r1
    ldr   r3, [r0, #0x18]
    ldr   r12, =50000
    cmp   r3, r12
    bxne  r1
    adr   r12, SMOOTH
2:  ldr   r3, [r12], #4
    cmp   r3, r2
    bxeq  r1
    cmp   r3, #0
    bne   2b
    bx    lr
SMOOTH: .word 0x0210B16C, 0x02108D44, 0x02108FBC, 0x021080CC, 0x02109400, 0x02109434, 0

@ EX: r0 = an amount per tick. Returns this pass's exact share: s*N + g(R) - g(RP), g(r) = s*r/P rounded
@ down. The passes of a tick add up to exactly s, with no remainder lost (a truncated s/P lost 1/4096 per
@ tick: an enemy attack animation of one frame per tick was at 4095 instead of 4096 and restarted).
@ Keeps every register but r0 and r12.
EX: push  {r1-r5}
    ldr   r12, =DATA + R
    ldmia r12, {r1, r2, r3}       @ R, RP, N
    mul   r4, r0, r3
    ldr   r12, =SHARE
    mul   r1, r12, r1
    smull r5, r3, r0, r1
    mov   r5, r5, lsr #16
    orr   r5, r5, r3, lsl #16
    add   r4, r4, r5
    mul   r2, r12, r2
    smull r5, r3, r0, r2
    mov   r5, r5, lsr #16
    orr   r5, r5, r3, lsl #16
    sub   r0, r4, r5
    pop   {r1-r5}
    bx    lr

@ PERDT: r0 = a displacement of this pass. Returns it per tick: r0 * P / DT. Keeps all but r0, r12.
PERDT: push {r1-r3}
    ldr   r12, =DATA
    ldr   r12, [r12, #DT]
    adr   r1, RCP
    ldr   r1, [r1, r12, lsl #2]
    smull r2, r3, r0, r1
    mov   r0, r2, lsr #12
    orr   r0, r0, r3, lsl #20
    pop   {r1-r3}
    bx    lr
RCP: .word P * 0x1000, P * 0x1000, P * 0x1000 / 2, P * 0x1000 / 3, P * 0x1000 / 4, P * 0x1000 / 5, P * 0x1000 / 6
    .ltorg
