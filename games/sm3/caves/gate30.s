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
