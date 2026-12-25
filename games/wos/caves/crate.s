@ Spider-Man: Web of Shadows (USA): thrown props (crates): launch velocity and the throw wind-up.
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py). Base 0x02370800.

@ Launch velocity vx (+0x174), vy (+0x178) / F after 0x0206FC24-0x0206FCE8 computed them, then
@ the replaced `ldr r0,[r6,#0x108]` at 0x0206FCEC (prop parameter row).
crate_launch:
    ldr   r0, [r6, #0x174]
    asr   r0, r0, #SH
    str   r0, [r6, #0x174]
    ldr   r0, [r6, #0x178]
    b     crate_vy

    .org  0x20

@ Throw function 0x020C6C58, switch over the substate counter +8 (cases 0-5) at 0x020C6E4C
@ (ldr r0,[r5,#8]): counter / F when it is a multiple of F, else 100 (the default case), so each
@ case runs once. Case 5, the launch, on the last small step of its original step: the prop flies from the next step
@ on, which in the original is a whole one later.  Address 0x02370820.
crate_switch:
    ldr   r0, [r5, #8]
    cmp   r0, #(5*F)
    subge r0, r0, #(F-1)
    tst   r0, #(F-1)
    movne r0, #100
    asreq r0, r0, #SH
    bx    lr

    .org  0x40
@ Same counter compared with 3 and 5 at 0x020C6C88 and 0x020C6CD4: counter / F.
@ Address 0x02370840.
crate_counter:
    ldr   r0, [r5, #8]
    asr   r0, r0, #SH
    bx    lr

@ Rest of the launch. The way fallen in shorter steps is g (F-1) / 2F^2 short in each one (g = 922, the row's
@ gravity, see motion.c), always the same: taken from the first speed.
crate_vy:
    asr   r0, r0, #SH
    sub   r0, r0, #(922 * (F-1) / (2*F*F))
    str   r0, [r6, #0x178]
    ldr   r0, [r6, #0x108]
    bx    lr
