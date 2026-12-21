@ Spider-Man: Web of Shadows (USA): enemy chase speed. Movement 0x02070A5C (r0 component,
@ r1 -> speed vector) does `mov r5,r1` at 0x02070A6C (patched to `bl` here). If the object is not
@ the hero (vtable 0x0212E3F0) and vx is exactly +-4096 (the chase speed), vx / F. Other values
@ (knockback, already scaled) are left alone. At F = 4 the enemy ramp itself is
@ scaled (caves/only120.s), so only direct +-4096 sets are caught here.
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py). Base 0x02370600.
chase:
    mov   r5, r1
    ldr   r12, [r6]
    ldr   r12, [r12]
    sub   r12, r12, #0x2100000
    sub   r12, r12, #0x2E000
    subs  r12, r12, #252, 30    @ (0x3F0, as delivered) vtable - 0x0212E3F0
    beq   1f                    @ the hero: unchanged
    ldr   r12, [r5]
    stmdb sp!, {r4}             @ (one-register form, as delivered)
    add   r4, r12, #0x1000
    cmp   r4, #0
    cmpne r4, #0x2000
    asreq r12, r12, #SH
    streq r12, [r5]
    ldmia sp!, {r4}
1:  bx    lr
