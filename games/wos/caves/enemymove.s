@ Spider-Man: Web of Shadows (USA): enemy movement and ground friction (added 2026-12-21, found
@ while building the 120 fps version). F, SH, FRIC: see notes/build_codes.py. Base 0x023708A0.

@ Enemy ramps 0x0209ED18 (vx, +0x18) and 0x0209ED60 (vy, +0x1C) of component [r0,#0x44]: move the
@ speed towards *r1 by *r2. Replaced: target / F and step / F^2 (at least 1) unless the component
@ is the hero (vtable 0x0212E3F0). Leaf functions: entered by `b`. (Before 2026-12-21 the 60 fps
@ code left the ramp alone and its chase cave caught the +-4096 the ramp landed on.)
.macro RAMP off
    ldr   r3, [r0, #0x44]
    ldr   r12, [r1]             @ target
    ldr   r0, [r2]              @ step
    ldr   r1, [r3]
    ldr   r2, 9f
    cmp   r1, r2
    beq   1f                    @ the hero: unchanged
    asr   r12, r12, #SH
    asrs  r0, r0, #(2*SH)
    moveq r0, #1
1:  ldr   r1, [r3, #\off]
    cmp   r1, r12
    bxeq  lr
    cmp   r12, r1
    ble   2f
    add   r0, r1, r0
    cmp   r0, r12
    strgt r12, [r3, #\off]
    strle r0, [r3, #\off]
    bx    lr
2:  sub   r0, r1, r0
    cmp   r0, r12
    strlt r12, [r3, #\off]
    strge r0, [r3, #\off]
    bx    lr
9:  .word 0x0212E3F0
.endm

@ Address 0x023708A0. Site 0x0209ED18 (ldr r3,[r0,#0x44]) -> b.
ramp_vx:
    RAMP  0x18

    .org  0x80
@ Address 0x02370920. Site 0x0209ED60 -> b.
ramp_vy:
    RAMP  0x1C

    .org  0xF0
@ Address 0x02370990. Ground friction of moving objects (0x02074290-0x020742C8): vx = vx / 2 every
@ step with the hardware divider. Per step at F it should be vx * 2^(-1/F) = FRIC/4096 (FRIC from
@ notes/build_codes.py: 2896 at F = 2, 3444 at F = 4), rounded towards zero as the divider does. Site 0x020742C4 (ldr r0,[r0]: read the
@ quotient), then `str r0,[r4,#0x18]`.
friction:
    ldr   r0, [r4, #0x18]
    ldr   r12, 1f
    cmp   r0, #0
    rsblt r0, r0, #0
    mul   r0, r12, r0
    lsr   r0, r0, #12
    rsblt r0, r0, #0
    bx    lr
1:  .word FRIC

    .org  0x120
@ Address 0x023709C0. Enemy walk speed after landing ([0x021329B8]+0x24 = 0x400, set as vx at
@ 0x020986FC): / F.  Site 0x020986DC (ldr r0,[r1,#0x24]). Flags kept (the rsbeq after it).
walk_speed:
    ldr   r0, [r1, #0x24]
    asr   r0, r0, #SH
    bx    lr
