@ Spider-Man 3: the mover (second integrator at obj+0xB4, update 0x02089748) at n steps per original step,
@ plus the step-rate effects around it. Launched, juggled, pulled and retrieved characters use it.
@
@ The mover, once per step: a = request/[m+0x30] (+0x4C gravity), v ramps toward +-0x800 at rate
@ |a|*f/256, pos += v*f/256, with f = [m+0x3C] a per-step time factor and no interval scaling, so at 60
@ the whole arc (rise, apex slow motion, fall, bounce, slide) played at 2x. A step is 1/n as long:
@   time_factor: f -> f/n (ramp and position), so gravity and per-step requests give the same v(t), x(t).
@   requests: x n before gravity is added: one-shot impulses (launch 0x02022B2C, hit/pull
@      0x0208753C, 0x02050B14, landing bounce 0x0208A28C) must keep their full velocity change.
@   continuous: the two requests made every step while a condition lasts (ground friction 0x0208A328, edge
@      damping 0x0208A428) are divided by n, so with the previous one they are back to 1/n per step.
@   hang_gate: the apex hang (thug state 0x28, 0x02022EB4) counts down [obj+0x310] and f -= 10 once per
@      step: only in phase 0, so the countdown and the slow-motion ramp last as long as at 30.

@ --- Site 0x02089770 (was `mov r7, r0`). r6 = ax, r0 = ay (before gravity). r7 = ay. r0, r12 free.
requests:
    getsh r12
    lsl   r6, r6, r12
    lsl   r7, r0, r12
    bx    lr

@ --- Sites 0x020897E4, 0x020897F0, 0x0208980C, 0x02089818 (was `ldr r1, [r5, #0x3c]`). r0, r12 free.
time_factor:
    ldr   r1, [r5, #0x3c]
    getsh r12
    asr   r1, r1, r12
    bx    lr

@ --- Sites 0x0208A328, 0x0208A428 (was `bl 0x02089850`): (m, dx, dy). r12, r3 free.
continuous:
    getsh r12
    asr   r1, r1, r12
    asr   r2, r2, r12
    b     0x02089850

@ --- Site 0x0202300C, in the hang update, r0 = [obj+0x310] > 0 (was `sub r0, r0, #1`). Outside phase 0
@ return from 0x02022EB4 (it pushed {r4, lr}) without touching counter or f.
hang_gate:
    getph r1
    cmp   r1, #0
    popne {r4, pc}
    sub   r0, r0, #1
    bx    lr

@ --- Site 0x0207C518 (was `bl 0x02070A38`): player attack hit check. 0x0207C50C (player vs one target, per
@ step) starts with it: the hitbox test 0x01FFC054 and the attack's hit vfunc (launch, punch).
@ At 30 the test sees positions at the start of the step (before the player's own 2 substeps), at 60
@ it ran mid-lunge and hit one 30-fps step early. Same phase as the player's push-apart (gate30.s), the
@ first with the body still where the original step left it. Its result is unused.
hit_gate:
    push  {r2, r3}
    phase 0, r2, r3
    pop   {r2, r3}
    bxne  lr
    b     0x02070A38

@ --- Site 0x0208AF78 (was `str ip, [sp, #0x10]`, box height): floor broadphase of the character floor
@ check (vfunc +0x88, 0x0208AF3C). Its query box spans [y - (p + 0x100), y], but a character rests at
@ y = surface - 0x28, so the floor is only found once it sinks 0x28 below rest. The narrowphase
@ 0x0208B2D8 snaps any sinking. At 30 a grounded mover sinks 76 per step (gravity) and touches the floor
@ every step. In shorter steps it sinks less, so contact (friction, vy = 0) came every other step and
@ launched/pulled thugs slid twice as far. For objects in mover mode ([obj+0x22] bit 3), extend the box
@ 0x28 down. At 120 for every enemy: a thug standing still sinks less than 0x28 in half a tick, was off
@ the floor in most steps, and attacks took it for an airborne one. Not the player: a web swing whose
@ lowest point passes just above the ground would land on it. r5 = obj, r2/r3 free.
floor_box:
    getsh r2
    cmp   r2, #1
    blt   1f
    beq   2f
    ldr   r2, [r5]
    ldr   r3, =0x0211C08C           @ player vtable
    cmp   r2, r3
    addne r12, r12, #0x28
    bne   1f
2:  ldrb  r3, [r5, #0x22]
    tst   r3, #8
    addne r12, r12, #0x28
1:  str   r12, [sp, #0x10]
    bx    lr

@ --- Site 0x0208981C (was `ldr r0, [r5, #0x24]`, v_y): gravity term of the y position step. The mover is
@ semi-implicit Euler: v += a*h, then y += v*h. In n steps that gives y += v*h + a*h^2*(n+1)/(2n) instead
@ of a*h^2 (at 60 a launched thug rose ~30 higher per original step, apex +340). With gravity on
@ (r8 != 0), use v + dv*(n-1)/2 in the position step, dv = 0x4C * f/n / 256 = this step's gravity: then
@ n steps give exactly the original one. r1 = f/n (from time_factor), r2 and r12 free.
grav_pos:
    ldr   r0, [r5, #0x24]
    cmp   r8, #0
    bxeq  lr
    ldr   r12, =MASKV
    ldr   r12, [r12]                @ n - 1
    mov   r2, #0x26
    mul   r2, r12, r2
    mul   r12, r1, r2
    add   r0, r0, r12, asr #8
    bx    lr
    .ltorg
