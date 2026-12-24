.thumb
@ Sonic Chronicles (USA): interpolated rotation of a joint. Called from 0x020CF16C (Thumb), where the library has
@ the first two rows of this frame's matrix at sp+0x40 and of the next one at sp+0x1C, and the fraction at sp+0x18.
@ If a row turns more than 90 degrees in one frame, half way would be a squashed model: use fraction 0 (this frame).
@ Ends with the two replaced instructions: ldr r1,[sp] / ldr r2,[sp,#0x40].
@ Assemble with tools/asm.py asm 023DB060 -f games/sonicc/caves/anim_turn.s
    push  {r0, r3, r4, r5, r6, r7, lr}      @ the caller's sp is sp+0x1C
    movs  r7, #2
    add   r4, sp, #0x5C
    add   r5, sp, #0x38
row:
    ldmia r4!, {r0, r1, r2}
    ldmia r5!, {r3, r6}
    muls  r0, r3
    muls  r1, r6
    adds  r0, r0, r1
    ldmia r5!, {r3}
    muls  r2, r3
    adds  r0, r0, r2
    bmi   turn
    subs  r7, #1
    bne   row
    b     done
turn:
    movs  r0, #0
    str   r0, [sp, #0x34]
done:
    ldr   r1, [sp, #0x1C]
    ldr   r2, [sp, #0x5C]
    pop   {r0, r3, r4, r5, r6, r7, pc}
