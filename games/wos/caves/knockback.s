@ Spider-Man: Web of Shadows (USA): impulses given to enemies (speeds: / F).
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py). Base 0x02370440.

@ Enemy knockback vx, vy.  Sites 0x02094D54 (str r0,[r1,#0x18]) and 0x02094D5C (str r0,[r1,#0x1C]).
kb_vx:
    asr   r0, r0, #SH
    str   r0, [r1, #0x18]
    bx    lr
    .org  0x10
kb_vy:
    asr   r0, r0, #SH
    str   r0, [r1, #0x1C]
    bx    lr

    .org  0x130
@ Launch vector on death (height of the last hit).  Sites 0x020B3E40 (str r1,[r3,#0x18]) and
@ 0x020B3E4C (str r2,[r3,#0x1C]).  Address 0x02370570.
death_vx:
    asr   r1, r1, #SH
    str   r1, [r3, #0x18]
    bx    lr
    .org  0x140
death_vy:
    asr   r2, r2, #SH
    str   r2, [r3, #0x1C]
    bx    lr
