@ Spider-Man: Web of Shadows (USA): enemy step counters that count up. Base 0x02370A40.
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py).

@ Step counter that only counts one step in F: +1 only when G % F == 0. No flags changed.
@ Sites (add r0,r0,#1): 0x020957E8 (addne), the fall counter of every enemy state machine (byte
@ +0x7E, steps spent falling with vy < 0). On landing 0x0209E2A0 turns it into fall damage: 0x12
@ steps = 0x800, 0x19 = 0x1000, 0x23 or more = all the health left. Unscaled, a normal uppercut
@ killed the enemy when it landed. Also the attack sequence counter +0xAC (0x020AC0E8...).
@ r1 is free at every site.
add_1_in_F:
    ldr   r1, 1f
    ldr   r1, [r1]
    and   r1, r1, #(F - 1)
    sub   r1, r1, #1            @ -1 if G % F == 0
    add   r0, r0, r1, lsr #31
    bx    lr
1:  .word GCOPY

    .org  0x20
@ State duration read from the enemy type (byte +0x4C), compared with the state counter ("counter >
@ n ends it"): F(n+1)-1. Site 0x02097214 (ldrb r0,[r1,#0x4c]).
type_steps:
    ldrb  r0, [r1, #0x4c]
    add   r0, r0, #1
    lsl   r0, r0, #SH
    sub   r0, r0, #1
    bx    lr
