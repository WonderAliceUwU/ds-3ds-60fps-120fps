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
