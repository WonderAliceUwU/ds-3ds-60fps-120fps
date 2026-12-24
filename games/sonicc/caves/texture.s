.thumb
@ Sonic Chronicles (USA): sliding, growing and turning textures (water, effects) at the game's own frame rate.
@ The NitroSystem library has no interpolation for texture animations ('M',0,'AT'): 30 steps a second. Called from its
@ calculation (Thumb, 0x020CF98C) instead of bl 0x020CF83C. The asrs r2,#12 before it is removed, so r2 still has the
@ fraction that anim.s writes. Calculates this frame and the next one and places the texture between both.
@ If something changes by a whole texture or more in one frame it is another picture or a restart: not interpolated.
@ In: r0 = resource, r1 = index, r2 = frame fx32, r3 = result: +0 flags (1 no scale, 2 no turn, 4 no move),
@ +0x18/+0x1C scale, +0x20/+0x22 sine and cosine, +0x24/+0x28 move.
@ Assemble with tools/asm.py asm 023DB170 -f games/sonicc/caves/texture.s
    push  {r4, r5, r6, r7, lr}
    sub   sp, #0x5C             @ sp+0 this frame (6 words), sp+0x18 next frame (6 words), sp+0x30 result of the next
    movs  r4, r0
    movs  r5, r1
    movs  r6, r2
    movs  r7, r3
    asrs  r2, r2, #12
    bl    0x020CF83C
    lsls  r0, r6, #20
    beq   end                   @ no fraction
    asrs  r2, r6, #12
    adds  r2, #1
    ldrh  r0, [r4, #4]
    cmp   r2, r0
    bhs   end                   @ last frame
    movs  r0, #0
    str   r0, [sp, #0x30]
    movs  r0, r4
    movs  r1, r5
    add   r3, sp, #0x30
    bl    0x020CF83C
    mov   r0, sp
    movs  r1, r7
    bl    values
    add   r0, sp, #0x18
    add   r1, sp, #0x30
    bl    values
    lsls  r6, r6, #20
    lsrs  r6, r6, #20           @ fraction
    mov   r0, sp
    movs  r3, #6
    movs  r5, #0
    ldr   r4, =0xFFF
check:
    ldr   r1, [r0]
    ldr   r2, [r0, #0x18]
    subs  r2, r2, r1
    orrs  r5, r2
    adds  r2, r2, r4
    lsrs  r2, r2, #13
    bne   end                   @ a whole texture or more
    adds  r0, #4
    subs  r3, #1
    bne   check
    cmp   r5, #0
    beq   end                   @ nothing changes
    mov   r0, sp
    movs  r3, #6
mix:
    ldr   r1, [r0]
    ldr   r2, [r0, #0x18]
    subs  r2, r2, r1
    muls  r2, r6
    asrs  r2, r2, #12
    adds  r1, r1, r2
    stmia r0!, {r1}
    subs  r3, #1
    bne   mix
    ldr   r0, [r7]
    movs  r1, #7
    bics  r0, r1
    str   r0, [r7]
    mov   r0, sp
    ldmia r0!, {r1, r2, r3, r4, r5, r6}
    str   r1, [r7, #0x18]
    str   r2, [r7, #0x1C]
    strh  r3, [r7, #0x20]
    strh  r4, [r7, #0x22]
    str   r5, [r7, #0x24]
    str   r6, [r7, #0x28]
end:
    add   sp, #0x5C
    pop   {r4, r5, r6, r7, pc}
values:                         @ r0 = 6 words to write, r1 = result to read
    push  {r4, r5, r6, r7, lr}
    ldr   r7, [r1]
    movs  r2, #1
    lsls  r2, r2, #12
    movs  r3, r2
    lsrs  r6, r7, #1
    bcs   1f
    ldr   r2, [r1, #0x18]
    ldr   r3, [r1, #0x1C]
1:  movs  r4, #0
    movs  r5, #1
    lsls  r5, r5, #12
    lsrs  r6, r7, #2
    bcs   2f
    movs  r6, #0x20
    ldrsh r4, [r1, r6]
    movs  r6, #0x22
    ldrsh r5, [r1, r6]
2:  stmia r0!, {r2, r3, r4, r5}
    movs  r2, #0
    movs  r3, #0
    lsrs  r6, r7, #3
    bcs   3f
    ldr   r2, [r1, #0x24]
    ldr   r3, [r1, #0x28]
3:  stmia r0!, {r2, r3}
    pop   {r4, r5, r6, r7, pc}
.ltorg
