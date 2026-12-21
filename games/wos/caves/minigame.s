@ Spider-Man: Web of Shadows (USA): revive minigame timer at 30 fps (half its steps skipped).
@ UNUSED: its patch at 0x020EAAE0 was removed when the limiter gate began keeping the minigame at
@ the original 30 fps (G does not advance in it). Kept only in the 60 fps build so its codes stay
@ as delivered. Base 0x02370640, parity word 0x02370680.
minigame:
    stmdb sp!, {r1}
    ldr   r12, 1f
    ldr   r1, [r12]
    eors  r1, r1, #1
    str   r1, [r12]
    ldmia sp!, {r1}
    bxeq  lr
    push  {r4, r5, lr}
    b     0x020EAAE4
1:  .word 0x02370680
