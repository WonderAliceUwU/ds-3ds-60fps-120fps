@ Spider-Man: Web of Shadows (USA): readers of the physics table T (0x021341F4) that need another
@ scale than the table entry. F, SH = log2(F): see notes/build_codes.py. Base 0x02370A80.
@ The horizontal ramp 0x020C9AD0 divides its target by F (caves/ramp.s, CT). Some entries are used
@ both as a ramp target and directly (stored in vx or compared with it). The table holds them / F
@ and the ramp target readers get them back x F here. No flags changed.

t254_target:                    @ 0x020C2620, 0x020C27B0, 0x020C3F70, 0x020C6D9C
    ldr   r0, [r0, #0x254]
    lsl   r0, r0, #SH
    bx    lr

    .org  0x10
t1f0_target:                    @ 0x020C59C8, 0x020C5A64
    ldr   r0, [r0, #0x1f0]
    lsl   r0, r0, #SH
    bx    lr

    .org  0x20
t218_target:                    @ 0x020C4B7C
    ldr   r0, [r1, #0x218]
    lsl   r0, r0, #SH
    bx    lr

    .org  0x30
t15c_target:                    @ 0x020BDF80, 0x020C09A8
    ldr   r0, [r1, #0x15c]
    lsl   r0, r0, #SH
    bx    lr

    .org  0x40
@ T+0x268 is a distance (wall probes) except here, where it is stored in vx: / F.
t268_speed:                     @ 0x020C03A8
    ldr   r0, [r1, #0x268]
    asr   r0, r0, #SH
    bx    lr

    .org  0x50
@ T+0x80 / T+0x14C are ramp targets except here (minimum vx carrying a crate): / F.
crate_min_vx:                   @ 0x020C68A0
    ldr   r1, [r0]
    asr   r1, r1, #SH
    bx    lr

    .org  0x60
@ Enemy tables (0x021329B8, 0x0213366C): their ramps divide the target by F (caves/enemymove.s), but
@ these sites compare the same entry with |vx|: / F.
e24_limit:                      @ 0x020986B8
    ldr   r0, [r0, #0x24]
    asr   r0, r0, #SH
    bx    lr

    .org  0x70
e88_limit:                      @ 0x0209D9DC
    ldr   r0, [r0, #0x88]
    asr   r0, r0, #SH
    bx    lr

    .org  0x80
e14_limit:                      @ 0x020A3914
    ldr   r0, [r0, #0x14]
    asr   r0, r0, #SH
    bx    lr
