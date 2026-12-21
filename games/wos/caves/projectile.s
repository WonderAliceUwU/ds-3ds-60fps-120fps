@ Spider-Man: Web of Shadows (USA): launch velocity of a projectile, / F. Base 0x02370C80.
@ The constructor 0x020579F0 stores the caller's velocity (r4 -> vx, vy per step) in the projectile
@ (+0x194, +0x198). The rest of its motion comes from its type row (0x02138C54 + type x 0x50),
@ scaled in the patch list. r1 = vx at 0x02057B18, r2 = vy at 0x02057B24. No flags changed.
launch_vx:
    ldr   r1, [r4]
    asr   r1, r1, #SH
    bx    lr
launch_vy:                      @ 0x02370C8C
    ldr   r2, [r4, #4]
    asr   r2, r2, #SH
    bx    lr
