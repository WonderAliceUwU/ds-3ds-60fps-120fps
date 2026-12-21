@ Spider-Man: Web of Shadows (USA): readers of T+0x3C (0x02134230, max air speed 0x1800, kept
@ unscaled in the table because the ramp also reads it as a target through CT).
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py). Base 0x023706A0.
@ The air-control compares 0x020C9BE8 and 0x020C9C44 use `cmp r2, r3, asr #SH` directly.

@ Entry of the air state.  Site 0x020BF838 (ldr r1,[r0,#0x3C]).
air_entry:
    ldr   r1, [r0, #0x3C]
    asr   r1, r1, #SH
    bx    lr
