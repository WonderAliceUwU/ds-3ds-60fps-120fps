@ Spider-Man 3: animation clock at the original speed.
@ Patch site: 0x0205BA98 `b` (was `mov r1, #4`).
@ 0x0205BA94 is the per-step animation update wrapper: ldr ip, =0x0205BAA4, mov r1, #4, bx ip.
@ 0x0205BAA4(anim, r1) adds r1 to the animation time [anim+0x18] (quarter frames: frame = time >> 2)
@ and handles the end/loop. It is called once per game step for every animated object, with no
@ interval scaling, so at 60 every animation and every animation event (attack windows, state ends
@ such as the web-pull wind-up 479) ran twice as fast. 4 / n quarter frames per step: 2 at 60, 1 at 120.
anim_step:
    mov   r1, #4
    getsh r2
    lsr   r1, r1, r2
    bx    r12
    .ltorg
