@ Spider-Man: Web of Shadows (USA): generic ramp 0x020C9AD0 (r0 object, r1 -> target, r2 -> step).
@ Running, air control, skidding and braking move a speed towards a target by a step per step.
@ Built by notes/build_codes.py with F = game steps per original step (2 at 60 fps, 4 at 120) and
@ SH = log2(F). Base 0x02370400.

@ CT: the ramp target is a speed: target / F.  Sites 0x020C9AE8 and 0x020C9B40 (ldr r1,[r5]).
ct:
    ldr   r1, [r5]
    asr   r1, r1, #SH
    bx    lr

    .org  0x10
@ CA: the ramp step is an acceleration: step / F^2. The table already holds most steps / F
@ (T+0x4C, T+0x98, T+0x9C, T+0x158), so the cave divides by F again. T+0x174 (0x02134368) is
@ not scaled in the table: / F^2 here.  Site 0x020C9B48 (ldr r3,[r4]).
ca:
    ldr   r3, [r4]
    ldr   r12, 1f
    cmp   r4, r12
    asreq r3, r3, #(2*SH)
    asrne r3, r3, #SH
    bx    lr
1:  .word 0x02134368
