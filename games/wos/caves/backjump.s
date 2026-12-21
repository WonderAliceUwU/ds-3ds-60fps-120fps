@ Spider-Man: Web of Shadows (USA): back jump entry vx = T+0x3C / F (the only raw reader of the
@ max air speed).  Site 0x020BF9E8 (ldr r0,[r1,#0x3C]).
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py). Base 0x02370740.
back_jump:
    ldr   r0, [r1, #0x3C]
    asr   r0, r0, #SH
    bx    lr
