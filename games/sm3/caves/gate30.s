@ Spider-Man 3: the touch pipeline and the character push-apart run once per original step (30 Hz).
@
@ Step order: game logic (sees G = k) ... touch sample (G = k) ... G++ ... VBlank sync.
@ Attacks start in the step where the gesture manager runs (phase 1 = first of the n steps) and the body
@ moves from the next step on, so an original step is phases 2, 3, 0, 1 at 120 and 0, 1 at 60 (phases
@ are taken modulo n):
@   - touch sample in phase 0, gesture manager in phase 1, with the same samples, thresholds and
@     counters as at 30 Hz.
@   - push-apart: player (updated first in a step) in phase 2, every other character in phase 1.
@     At 30 the player's check sees both its substeps of the previous step and the other
@     character's check sees both substeps of the current one. This keeps that order.
@ With SH = 0 (cutscenes and menus, natively 60) everything runs every step, as in the original.

@ Z set if this step is phase (\n modulo n). Uses r0-like register \r and \t.
.macro phase n, r, t
    ldr   \r, =SHV
    ldr   \t, [\r, #PHV - SHV]
    ldr   \r, [\r, #MASKV - SHV]
    and   \r, \r, #\n
    cmp   \t, \r
.endm

@ --- push-apart 0x02087F98(self r4, other r1), site 0x02087FA0 (was `ldrb r0,[r4,#0x21]`).
@ returning r0 = 0 makes the caller return without pushing.
push_gate:
    push  {r2, r3}
    ldr   r12, [r4]
    ldr   r0, =0x0211C08C           @ player vtable
    cmp   r12, r0
    bne   1f
    phase 2, r2, r3
    b     2f
1:  phase 1, r2, r3
2:  pop   {r2, r3}
    movne r0, #0
    ldrbeq r0, [r4, #0x21]
    bx    lr

@ --- Sites 0x02087FEC, 0x02088020 (was `bl 0x02087E00`, body speed [r0+0xC] = r1): the push starts. r4 = self.
@ At 30 an enemy found touching the player is pushed at once for the whole step: speed +-0x80, then both
@ ticks of its body. Here its check is in the last of the n steps, so only 1/n of that movement was left
@ (each push moved it 1 tick less at 60, 1.5 at 120, and what follows, a hit that stops it or the next
@ contact, came too soon): give it the rest now, minus what it moved in the step with its old speed.
@ x only (y keeps its own steps), and only for bodies: in mover mode the body is not integrated. The
@ player's own check is in the first of the n steps: nothing to add.
push_start:
    push  {r4, r5, r6, r7, r8, lr}
    ldr   r2, [r0, #0xc]            @ old speed
    str   r1, [r0, #0xc]
    ldr   r3, [r4]
    ldr   r5, =0x0211C08C           @ player vtable
    cmp   r3, r5
    beq   2f
    ldrb  r3, [r4, #0x22]
    tst   r3, #8
    bne   2f
    getsh r3
    ldr   r8, =MASKV
    ldr   r8, [r8]                  @ n - 1 steps
    cmp   r8, #0
    beq   2f
    ldr   r5, [r4, #0xb0]           @ body: y speed +0x28
    ldr   r6, [r5, #0x28]
    ldr   r7, [r4, #0x58]
    mul   r12, r2, r8               @ (n - 1) old speeds, each of 2 / n ticks
    sub   r3, r3, #1
    ldr   r2, [r4, #0x54]
    sub   r2, r2, r12, asr r3
    str   r2, [r4, #0x54]
1:  mov   r0, r5
    add   r1, r4, #0x54
    bl    0x020933F8                @ one step of the body (body.s)
    subs  r8, r8, #1
    bne   1b
    str   r6, [r5, #0x28]
    str   r7, [r4, #0x58]
2:  pop   {r4, r5, r6, r7, r8, pc}
    .ltorg

@ --- touch-gesture manager 0x02045708 (stroke tracker 0x0204900C, hold counter +0xA8,
@ countdowns). Its first instruction (push {r3,r4,lr}) becomes `b gest_gate`.
gest_gate:
    push  {r2, r3}
    phase 1, r2, r3
    pop   {r2, r3}
    bxne  lr
    push  {r3, r4, lr}
    b     0x0204570C

@ --- touch sample 0x020486EC(r0, r1 = touch state, r2 = point), site 0x020488A4.
@ Skipped steps only clear the one-step edges (+0xA release, +0xB press), so they last one step, as at 30.
input_gate:
    push  {r2, r3}
    getph r2
    cmp   r2, #0
    pop   {r2, r3}
    beq   0x020486EC
    mov   r12, #0
    strb  r12, [r1, #0xA]
    strb  r12, [r1, #0xB]
    bx    lr
    .ltorg

@ --- thrown objects and projectiles: contact check 0x02051A34(self r0), its first instruction (push {r3, r4, r5, lr})
@ becomes `b throw_gate`. They fly the same path at every rate, but up to 1024 units (a third of a character) per
@ original step, and what is left where they burst (fire, blast) pushes the target away from it. With a check
@ in every step they burst up to an original step sooner, always short of the target's centre, and pushed it to the
@ other side. They are thrown by an animation, so in phase 0, and are at the original's places in phase 0.
@ The floor and the walls (objects touched, [+0x18] and [+0x1C]) are seen at once, but a character (bit 0x10 of
@ [+0x20]) one step after the place where it is touched. At 30 that place is a whole one, and the check sees it one
@ original step later. So the bit counts only if it was there in phase 2, which sees the place of phase 0. A free byte
@ keeps it until the next phase 0. At 60 both are the same phase.
.equ TOUCHED, 0x1D9             @ padding after the byte flag +0x1D8 of the object
throw_gate:
    push  {r2, r3, r4, r5}
    ldr   r5, =SHV
    ldr   r2, [r5, #MASKV - SHV]
    ldr   r3, [r5, #PHV - SHV]
    ldrb  r4, [r0, #0x20]
    and   r4, r4, #0x10
    and   r5, r2, #2
    cmp   r3, r5
    strbeq r4, [r0, #TOUCHED]
    cmp   r3, #0
    bne   2f
    cmp   r4, #0
    beq   1f
    ldrb  r5, [r0, #TOUCHED]
    cmp   r5, #0
    beq   2f
1:  pop   {r2, r3, r4, r5}
    push  {r3, r4, r5, lr}
    b     0x02051A38
2:  pop   {r2, r3, r4, r5}
    bx    lr
    .ltorg
