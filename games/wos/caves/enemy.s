@ Spider-Man: Web of Shadows (USA): enemies and scripted step counters.
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py). Base 0x023707B0.

@ Enemy jump impulse ([this+0x48]+0x24, 0x3800) is a speed: / F.  Site 0x02098314
@ (ldr r1,[r1,#0x24]) in FUN_02098268.
enemy_jump:
    ldr   r1, [r1, #0x24]
    asr   r1, r1, #SH
    bx    lr

    .org  0x10
@ Step countdown that only counts one step in F: decrement, then give the step back unless
@ G % F == 0. No flags changed (some sites are conditional: `blgt`). Sites (all `sub r0,r0,#1`):
@ enemy AI countdown brain+0x7C 0x02090B30 (subgt), 0x0209201C, 0x02092134, camera track node
@ duration +0x1C 0x02075A8C (path objects, class 0x02075718: intro camera).  Address 0x023707C0.
count_1_in_F:
    sub   r0, r0, #1
    ldr   r12, 1f
    ldr   r12, [r12]
.if F == 2
    and   r12, r12, #1
    add   r0, r0, r12
.else
    and   r12, r12, #(F-1)
    add   r12, r12, #(F-1)      @ 0 if G % F == 0, else 1 after the shift
    add   r0, r0, r12, lsr #SH
.endif
    bx    lr
1:  .word 0x02296248
