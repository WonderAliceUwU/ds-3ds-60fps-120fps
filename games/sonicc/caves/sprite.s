.thumb
@ Sonic Chronicles (USA): menu and icon animations (2D sprites) at the game's own frame rate.
@ The game's sprite drawing (Thumb, 0x0202B958) takes angle, size and position from the current frame of the
@ animation, which changes 30 or 60 times a second. At 0x0202B98A it asks for that frame's content (bl 0x020C9404).
@ This is called instead: when the next frame shows the same drawing, it returns a copy placed between both, by time.
@ In: r0 = NNSG2dCellAnimation: +0 frame, +8 reverse, +0xC playing, +0x10 time (fx32), +0x14 speed, +0x1C sequence.
@ Out: r0 = content (+0 drawing, +2 angle, +4/+8 scale, +0xC/+0xE position, or +4/+6 position if the element is 2).
@ Frame: +0 content, +4 length. Sequence: +0 frames, +2 loop start, +4 element (1 angle, scale, position / 2 position),
@ +8 play mode (2 = loop), +0xC first frame. The copy is at 0x023DB400, away from the code.
@ Assemble with tools/asm.py asm 023DB0B0 -f games/sonicc/caves/sprite.s
    push  {r4, r5, r6, r7, lr}
    movs  r4, r0
    ldr   r5, [r4]
    ldr   r3, [r4, #0x1C]
    ldrh  r1, [r5, #4]
    ldr   r6, [r5]              @ content of this frame
    cmp   r1, #0
    beq   same
    ldr   r0, [r4, #0xC]
    cmp   r0, #0
    beq   same                  @ stopped
    ldr   r0, [r4, #8]
    cmp   r0, #0
    bne   same                  @ backwards: as in the original
    ldr   r0, [r4, #0x14]
    cmp   r0, #0
    ble   same
    ldrb  r7, [r3, #4]
    cmp   r7, #0
    beq   same                  @ only drawings
    ldr   r0, [r3, #0xC]
    ldrh  r2, [r3]
    lsls  r2, r2, #3
    adds  r2, r0, r2            @ end of the sequence
    adds  r5, #8
    cmp   r5, r2
    blo   next
    ldr   r2, [r3, #8]
    cmp   r2, #2
    bne   same                  @ last frame, does not loop
    ldrh  r2, [r3, #2]
    lsls  r2, r2, #3
    adds  r5, r0, r2
next:
    ldr   r5, [r5]              @ content of the next frame
    ldrh  r0, [r6]
    ldrh  r2, [r5]
    cmp   r0, r2
    bne   same                  @ another drawing
    ldr   r0, [r4, #0x10]
    blx   0x020EAF5C            @ time / length = fraction, fx12
    movs  r3, r0
    ldr   r4, =0x023DB400
    ldrh  r0, [r6]
    strh  r0, [r4]
    cmp   r7, #2
    beq   place
    ldrh  r0, [r6, #2]
    ldrh  r1, [r5, #2]
    subs  r1, r1, r0
    lsls  r1, r1, #16
    asrs  r1, r1, #16           @ the short way round
    bl    mix
    strh  r0, [r4, #2]
    ldr   r0, [r6, #4]
    ldr   r1, [r5, #4]
    subs  r1, r1, r0
    bl    mix
    str   r0, [r4, #4]
    ldr   r0, [r6, #8]
    ldr   r1, [r5, #8]
    subs  r1, r1, r0
    bl    mix
    str   r0, [r4, #8]
    adds  r4, #8
    adds  r5, #8
    adds  r6, #8
place:
    movs  r2, #4
    ldrsh r0, [r6, r2]
    ldrsh r1, [r5, r2]
    subs  r1, r1, r0
    bl    mix
    strh  r0, [r4, #4]
    movs  r2, #6
    ldrsh r0, [r6, r2]
    ldrsh r1, [r5, r2]
    subs  r1, r1, r0
    bl    mix
    strh  r0, [r4, #6]
    ldr   r6, =0x023DB400
same:
    movs  r0, r6
    pop   {r4, r5, r6, r7, pc}
mix:                            @ r0 + r1 * fraction
    muls  r1, r3
    asrs  r1, r1, #12
    adds  r0, r0, r1
    bx    lr
.ltorg
