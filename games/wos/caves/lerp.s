@ Spider-Man: Web of Shadows (USA): generic "move position smoothly over n steps" 0x02073098
@ (n = 5th argument, signed byte [sp,#0x68], stored in render+0x2F0 and counted down by
@ 0x02071338). Every caller's n * F: snap onto the wall at the start of a wall run, climb over
@ the edge, yoyo.
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py). Base 0x02370860.

@ Site 0x0207325C (ldrsb r1,[sp,#0x68]).
lerp_n1:
    ldrsb r1, [sp, #0x68]
    lsl   r1, r1, #SH
    bx    lr
    .org  0x10
@ Site 0x02073278 (ldrsb r0,[sp,#0x68]).
lerp_n0:
    ldrsb r0, [sp, #0x68]
    lsl   r0, r0, #SH
    bx    lr
