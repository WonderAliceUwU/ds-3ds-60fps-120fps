@ Actors: logic at the original 20 Hz, movement every pass.

@ ACT: the actor manager's layer (0x020C162C) calls the update (vfunc +8) of every actor, r0 = actor,
@ r1 = update. Sites 0x020C1684 and 0x020C184C (ARM bl), were `blx r1`.
@ On ticks the update runs as in the original (about 50 classes: AI, timers, counters, controllers).
@ Between ticks:
@ - Actors with physics that ran their state machine on the last tick (ACTORS, filled by RG): only the
@   runner's tail, that is physics and the sync of the model.
@ - Actors that copy a position every step (0x02042B81 follows an actor, 0x0204D705 the camera): update.
@ - Actors without physics move by their logic (projectiles, pickups, platforms). The step they took on
@   the tick is spread: the tick leaves them 1/P of the way and each pass takes them on, so they are at
@   the exact original position before the next tick's logic. Steps over 4 units (teleports) are not, nor
@   actors that something else moved meanwhile.
@ - The rest do nothing. The caller clears the actor's byte +0x20 (moved: sync the model) after each update;
@   here it is kept for the update of the next tick, or a panel placed while loading stayed out of view.
    .equ LIMIT, 0x4000
ACT: push {r4-r8, lr}
    ldr   r4, =DATA
    mov   r5, r0
    ldr   r2, =VBLANKS
    ldr   r2, [r2]
    str   r2, [r4, #GAME]
    ldr   r7, [r5]                @ vtable
    ldr   r2, [r4, #TICK]
    cmp   r2, #0
    beq   between
    ldr   r2, [r7, #0x90]
    ldrh  r2, [r2, #-1]
    ldr   r3, =EMPTY
    cmp   r2, r3
    beq   1f
    blx   r1
    pop   {r4-r8, pc}
1:  mov   r8, r1
    bl    MFIND
    cmpne r6, #0
    beq   2f
    bl    MOWN
    addeq r2, r6, #20             @ finish the last step
    ldmiaeq r2, {r1-r3}
    bleq  MPUT
    mov   r2, #0
    str   r2, [r6]
2:  add   r2, r5, #0x2C
    ldmia r2, {r1-r3}
    push  {r1-r3}
    mov   r0, r5
    blx   r8
    pop   {r1-r3}
    ldr   r0, [r5]
    cmp   r0, r7                  @ destroyed itself
    popne {r4-r8, pc}
    ldr   r0, [r4, #DT]
    cmp   r0, #P
    popeq {r4-r8, pc}
    ldr   r0, [r5, #0x2C]
    sub   r1, r0, r1
    ldr   r0, [r5, #0x30]
    sub   r2, r0, r2
    ldr   r0, [r5, #0x34]
    sub   r3, r0, r3
    orrs  r0, r1, r2
    orrseq r0, r0, r3
    popeq {r4-r8, pc}
    add   r0, r1, #LIMIT
    cmp   r0, #LIMIT * 2
    addlo r0, r2, #LIMIT
    cmplo r0, #LIMIT * 2
    addlo r0, r3, #LIMIT
    cmplo r0, #LIMIT * 2
    pophs {r4-r8, pc}
    push  {r1-r3}
    mov   r6, #0                  @ a free entry, or one not used for two ticks
    ldr   r12, [r4, #STAMP]
    add   r0, r4, #MOVES
    mov   r1, #MAXMOVE
3:  ldr   r2, [r0]
    cmp   r2, #0
    moveq r2, #2
    ldrne r2, [r0, #4]
    subne r2, r12, r2
    cmp   r2, #1
    movhi r6, r0
    bhi   4f
    add   r0, r0, #MOVESZ
    subs  r1, r1, #1
    bne   3b
4:  pop   {r1-r3}
    cmp   r6, #0
    popeq {r4-r8, pc}
    str   r5, [r6]
    add   r0, r6, #32
    stmia r0, {r1-r3}
    add   r2, r5, #0x2C
    ldmia r2, {r1-r3}
    add   r0, r6, #8
    stmia r0!, {r1-r3}
    stmia r0, {r1-r3}
    bl    MSTEP
    pop   {r4-r8, pc}

between:
    ldr   r2, =0x02042B81
    cmp   r1, r2
    ldrne r2, =0x0204D705
    cmpne r1, r2
    bne   5f
    blx   r1
    pop   {r4-r8, pc}
5:  ldr   r2, [r7, #0x90]
    ldrh  r2, [r2, #-1]
    ldr   r3, =EMPTY
    cmp   r2, r3
    bne   6f
    bl    MFIND
    beq   9f
    bl    MOWN
    movne r2, #0
    strne r2, [r6]
    bleq  MSTEP
    b     7f
6:  ldr   r2, [r4, #CUR]          @ same order as on the tick: normally the first one compared
    ldr   r3, [r4, #NACT]
    add   r12, r4, #ACTORS
8:  cmp   r2, r3
    bhs   9f
    ldr   r1, [r12, r2, lsl #2]
    add   r2, r2, #1
    cmp   r1, r5
    bne   8b
    str   r2, [r4, #CUR]
    mov   r0, r5
    ldr   r12, =0x02014D75
    blx   r12
7:  pop   {r4-r8, pc}
9:  ldrb  r0, [r5, #0x20]         @ moved: return past the store that clears it
    cmp   r0, #0
    popeq {r4-r8, pc}
    pop   {r4-r8, lr}
    ldr   r12, =0x020C1688
    cmp   lr, r12
    add   lr, lr, #0x0C
    addne lr, lr, #0x04
    bx    lr

@ MFIND: r6 = the MOVES entry of actor r5 (ne), or 0 (eq).
MFIND: add r6, r4, #MOVES
    mov   r2, #MAXMOVE
1:  ldr   r3, [r6]
    cmp   r3, r5
    beq   2f
    add   r6, r6, #MOVESZ
    subs  r2, r2, #1
    bne   1b
    movs  r6, #0
    bx    lr
2:  cmp   r6, #0
    bx    lr
@ MOWN: eq if actor r5 is where entry r6 left it.
MOWN: push {r8, lr}
    add   r0, r6, #8
    ldmia r0, {r1-r3}
    ldr   r8, [r5, #0x2C]
    cmp   r8, r1
    ldreq r8, [r5, #0x30]
    cmpeq r8, r2
    ldreq r8, [r5, #0x34]
    cmpeq r8, r3
    pop   {r8, pc}
@ MSTEP: put actor r5 at target - delta * (P - 1 - R) / P. R + 1 and not ACC: where a pass is 2 steps of a
@ tick of 3 (scenes with 3D in both screens at 60 fps) the steps come out even.
MSTEP: push {r7-r9, lr}
    ldr   r0, [r4, #STAMP]
    str   r0, [r6, #4]
    ldr   r0, [r4, #R]
    rsbs  r0, r0, #P - 1
    movmi r0, #0
    ldr   r12, =SHARE
    mul   r12, r0, r12
    add   r0, r6, #32
    ldmia r0, {r7-r9}
    add   r0, r6, #20
    ldmia r0, {r1-r3}
    mul   r0, r7, r12             @ |delta| < 0x4000 and r12 <= 0x10000 fit in 32 bits
    sub   r1, r1, r0, asr #16
    mul   r0, r8, r12
    sub   r2, r2, r0, asr #16
    mul   r0, r9, r12
    sub   r3, r3, r0, asr #16
    add   r0, r6, #8
    stmia r0, {r1-r3}
    pop   {r7-r9, lr}
@ MPUT: position (r1-r3) of actor r5, then what the game does after moving one (mark, notify, sync).
MPUT: push {r4, lr}
    add   r0, r5, #0x2C
    stmia r0, {r1-r3}
    mov   r0, r5
    ldr   r12, =0x02013CA5
    blx   r12
    mov   r0, r5
    ldr   r12, =0x02014C25
    blx   r12
    pop   {r4, pc}

@ RG: the runner of the actors' state machines 0x02014D74. Site 0x02014D76 (Thumb blx), was `sub sp,#4` +
@ `adds r5,r0,#0`. On ticks it runs, and an actor with physics is noted in ACTORS. Between ticks it jumps
@ to 0x02014E6C, past the state functions: vfunc +0x90 (physics) and the model sync 0x02014C24.
RG: sub   sp, sp, #4
    mov   r5, r0
    ldr   r12, =DATA
    ldr   r3, [r12, #TICK]
    cmp   r3, #0
    ldreq r12, =0x02014E6D
    bxeq  r12
    ldr   r2, [r0]
    ldr   r2, [r2, #0x90]
    ldrh  r2, [r2, #-1]
    ldr   r3, =EMPTY
    cmp   r2, r3
    bxeq  lr
    ldr   r3, [r12, #NACT]
    cmp   r3, #MAXACT
    addlo r2, r12, #ACTORS
    strlo r0, [r2, r3, lsl #2]
    addlo r3, r3, #1
    strlo r3, [r12, #NACT]
    bx    lr

@ CR: end of the playable characters' update, 0x02032480 (vfunc +0x90, every pass): clears the input
@ requests [+0x15C] (u32) and the contact flags [+0xF6] (u16), then physics 0x020142D4.
@ Site: `bx pc` + nop, ARM `ldr pc,[pc,#-4]`, .word CR.
@ - The states read the requests on ticks: +0x15C is cleared only then. +0xF6 is cleared every pass, so a
@   tick sees the contacts of the last pass, not of P passes together (that broke the wall climb).
@ - The logic sets the direction +0x134..+0x13C on ticks and the wall contact 0x02035420 overwrites it
@   with the wall's normal in any pass: saved on ticks, restored between them (DIRS, by actor).
CR: ldr   r12, =DATA
    mov   r2, #0
    ldr   r3, [r12, #TICK]
    cmp   r3, #0
    movne r1, #0x15C
    strne r2, [r0, r1]
    add   r1, r0, #0xf6
    strh  r2, [r1]
    push  {r4-r8}
    ldr   r8, [r12, #STAMP]
    add   r12, r12, #DIRS
    add   r1, r0, #0x134
    cmp   r3, #0
    mov   r2, #4
    mov   r7, r12
    beq   4f
1:  ldr   r4, [r7]                @ tick: this actor's entry, or one not used this tick
    cmp   r4, r0
    beq   3f
    add   r7, r7, #32
    subs  r2, r2, #1
    bne   1b
    mov   r7, r12
    mov   r2, #4
2:  ldr   r4, [r7, #4]
    cmp   r4, r8
    bne   3f
    add   r7, r7, #32
    subs  r2, r2, #1
    bne   2b
    b     6f
3:  ldmia r1, {r4-r6}
    str   r0, [r7], #4
    str   r8, [r7], #4
    stmia r7, {r4-r6}
    b     6f
4:  ldr   r4, [r7]
    cmp   r4, r0
    ldreq r4, [r7, #4]
    cmpeq r4, r8
    addeq r7, r7, #8
    ldmiaeq r7, {r4-r6}
    stmiaeq r1, {r4-r6}
    beq   6f
    add   r7, r7, #32
    subs  r2, r2, #1
    bne   4b
6:  pop   {r4-r8}
    ldr   r3, =0x020142D5
    bx    r3

@ HIST: the playable characters' late update (every pass) keeps their last positions, one per step
@ (0x02032854). Site 0x020351DC (Thumb blx), was `bl 0x02032854`: only on ticks.
HIST: ldr r12, =DATA
    ldr   r12, [r12, #TICK]
    cmp   r12, #0
    ldrne r12, =0x02032855
    bxne  r12
    bx    lr

@ TMR: three u16 countdowns of the playable characters (+0x96E, +0x970, +0x972), one per step, in the
@ same late update. Site 0x02032A8C (Thumb blx), was `bl 0x02032A34`, which returns how many still run.
TMR: ldr  r12, =DATA
    ldr   r12, [r12, #TICK]
    cmp   r12, #0
    ldrne r12, =0x02032A35
    bxne  r12
    add   r0, r0, #0x960
    ldrh  r1, [r0, #0x0E]
    ldrh  r2, [r0, #0x10]
    ldrh  r3, [r0, #0x12]
    mov   r0, #0
    cmp   r1, #0
    addne r0, r0, #1
    cmp   r2, #0
    addne r0, r0, #1
    cmp   r3, #0
    addne r0, r0, #1
    bx    lr

@ SPIN: things that turn 0xCD per step in their late update. Sites 0x02040DB6 and 0x02044612 (Thumb blx),
@ were `movs r0,#0xCD` + `str r0,[sp]`.
SPIN: push {lr}
    mov   r0, #0xCD
    bl    EX
    pop   {lr}
    str   r0, [sp]
    bx    lr
    .ltorg
