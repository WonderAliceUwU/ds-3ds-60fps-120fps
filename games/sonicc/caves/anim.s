.thumb
@ Sonic Chronicles (USA): character animations at the game's own frame rate. Called from the animation update
@ (Thumb, 0x0205A21C): its str r0,[r5,#8] / cmp r3,#0 at 0x0205A2C4 are replaced with bl 0x023DB010.
@ The game moves skeletal animations in whole frames (30 poses a second) and keeps the time left over in
@ this+8. This gives the animation that time as a fraction of a frame, and turns on the interpolation that the
@ NitroSystem library already has (flags in the 'J',0,'AC' resource: 1 interpolate, 2 last frame to first).
@ In: r0 = ms left over, r5 = this, [sp,#0x10] of the caller = ms per frame. Keeps r2-r5 and r7 (r6 is free there).
@ this+0x10 = loops, this+0x2C = NNSG3dAnmObj (+0 frame fx32, +8 resource).
@ Assemble with tools/asm.py asm 023DB010 -f games/sonicc/caves/anim.s
    push  {r2, r3, r4, lr}
    str   r0, [r5, #8]
    ldr   r4, [r5, #0x2c]
    ldr   r1, [r4, #8]
    ldr   r2, [r1]
    ldr   r3, =0x4341004A
    cmp   r2, r3
    beq   joints
    ldr   r3, =0x5441004D
    cmp   r2, r3
    beq   last                  @ 'M',0,'AT' texture movement: texture.s uses the fraction
    b     out                   @ texture changes, colours: whole frames
joints:
    ldr   r3, [r1, #8]
    movs  r2, #3
    orrs  r3, r2
    str   r3, [r1, #8]
last:
    movs  r6, #0
    ldrh  r2, [r1, #4]
    subs  r2, #1
    ldr   r3, [r4]
    asrs  r3, r3, #12
    cmp   r3, r2
    blt   frac
    ldr   r2, [r5, #0x10]
    cmp   r2, #0
    beq   set                   @ does not loop and is on its last pose: stay there
frac:
    lsls  r0, r0, #12
    ldr   r1, [sp, #0x20]
    blx   0x020EAF5C            @ r0 / r1
    movs  r6, r0
set:
    ldr   r3, [r4]
    lsrs  r3, r3, #12
    lsls  r3, r3, #12
    orrs  r3, r6
    str   r3, [r4]
out:
    ldr   r3, [sp, #4]
    cmp   r3, #0
    pop   {r2, r3, r4, pc}
.ltorg
