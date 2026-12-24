@ Pokemon SoulSilver (US), 120 fps: the end of load.s. r0 = 1 if the step may run without the extra VBlank
@ wait, r1 = gSystem.frameCounter, r12 = FLAG's address. Assembled at 0x023DFD40 with GATE = menu.c's gate.
@ FLAG = how often the per-step values are halved: 2 when the emulator can refresh at 120 Hz (its
@ register 0x04FFFA80 reads 2, elsewhere the game stays at its own 30). menu.c's gate asks for that rate, here
@ and in the menus, dialogue, battles and title, where the steps stay 30 and pictures are drawn in between.
refresh:
    ldr   r2, litReg
    cmp   r0, #0
    ldrne r3, [r2]
    cmpne r3, #2
    movne r0, #0
    cmp   r0, #0
    movne r0, #2
    strb  r0, [r12]
    stmfd sp!, {r0, r1, r2, lr}
    ldr   r3, litGate
    blx   r3
    ldmfd sp!, {r0, r1, r2, lr}
    orr   r0, r0, r1
    b     0x023DF1A8            @ ovpatch (overlay.s)
litReg:  .word 0x04FFFA80
litGate: .word GATE
