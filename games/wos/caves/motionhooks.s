@ Spider-Man: Web of Shadows (USA): stubs of motion.c.

@ Site 0x02070928 (bl 0x02077CF0: the speed that is left after the move; r1 wanted, r2 moved): the move without the extra.
    .global fall_speed
fall_speed:
    ldr   r12, 1f
    push  {r3}
    ldr   r3, [r12]
    add   r2, r2, r3
    mov   r3, #0
    str   r3, [r12]
    pop   {r3}
    ldr   pc, 2f
1:  .word fall_extra
2:  .word 0x02077CF0

@ Site 0x02070960 (ldr r0, [r9, #0x264]: way moved sideways, to see if something stopped it): without the extra.
    .global side_way
side_way:
    ldr   r0, [r9, #0x264]
    ldr   r12, 1f
    ldr   r12, [r12]
    sub   r0, r0, r12
    bx    lr
1:  .word side_extra

@ Site 0x020C11AC (asr r4, r2, #1: distance to the anchor, rounded).
    .global rope_dist
rope_dist:
    asr   r4, r2, #1
    ldr   r12, 1f
    str   r4, [r12]
    bx    lr
1:  .word rope_last

@ Site 0x020C1284 (str r1, [r0, #0x18]; the next one stores r3 in +0x1C): speed on the rope.
    .global rope_fix
rope_fix:
    push  {r0, r1, r2, r3, r12, lr}
    str   r3, [sp, #8]
    add   r1, sp, #4
    bl    rope
    pop   {r0, r1, r2, r3, r12, lr}
    mov   r3, r2
    str   r1, [r0, #0x18]
    bx    lr

@ Site 0x020132E8 (bl 0x02013304: new position of an animation; the way it advances is in the caller's frame).
    .global anim_step
anim_step:
    ldr   r2, [sp, #0x34]
    b     anim_step_c

@ Site 0x020131A4 (str r0, [r4, #0xc] with r0 = 0): an animation is cleared before another one starts.
    .global anim_clear
anim_clear:
    str   r0, [r4, #0xc]
    strb  r0, [r4, #9]
    strh  r0, [r4, #10]
    bx    lr

@ Waits that no other cave counts: they move only when G % F == 0, like count_1_in_F of enemy.s.
@ Site 0x0207FF40 (bl 0x02083718): the combo meter and its pop-ups, one step in F.
    .global combo
combo:
    ldr   r1, 1f
    ldr   r1, [r1]
    tst   r1, #(F - 1)
    bxne  lr
    ldr   pc, 2f
2:  .word 0x02083718

@ Site 0x0209F924 (ldr r1, [r7, #0xb0]: an enemy calms down, x 0.8 a step): 0 = not on this step.
    .global calm
calm:
    ldr   r1, 1f
    ldr   r1, [r1]
    tst   r1, #(F - 1)
    ldreq r1, [r7, #0xb0]
    movne r1, #0
    bx    lr

@ Site 0x020A87BC (sub r1, r2, #1 in a function without a frame: a wait from the enemy type).
    .global leaf_wait
leaf_wait:
    ldr   r1, 1f
    ldr   r1, [r1]
    tst   r1, #(F - 1)
    subeq r1, r2, #1
    movne r1, r2
    ldr   pc, 3f
3:  .word 0x020A87C0

@ Sites (add r1, r0, #1 of a byte): seconds the hero stands idle.
    .global idle_up
idle_up:
    ldr   r1, 1f
    ldr   r1, [r1]
    tst   r1, #(F - 1)
    addeq r1, r0, #1
    movne r1, r0
    bx    lr
1:  .word GCOPY

@ Site 0x0205A3EC (subgt r1, r1, #1). The flags are used after it.
    .global count_r1
count_r1:
    ldr   r12, 1b
    ldr   r12, [r12]
    sub   r1, r1, #1
    and   r12, r12, #(F - 1)
    add   r12, r12, #(F - 1)
    add   r1, r1, r12, lsr #SH
    bx    lr

@ Site 0x020B4344 (subgt r0, r0, #1: the hero stands still while +0x91 > 0). The original counts at the start of a
@ step, so a wait of n set inside a step holds the n - 1 steps after it: the last 1 goes at the next small step.
@ (With that 1 held until G % F == 0 the hero crawled down a wall after a web zip, and fell out of small rooms.)
    .global still
still:
    ldr   r12, 1b
    ldr   r12, [r12]
    cmp   r0, #1
    moveq r0, #0
    beq   3f
    tst   r12, #(F - 1)
    subeq r0, r0, #1
3:  cmn   r0, #1                @ greater: the store after this one is conditional
    bx    lr
