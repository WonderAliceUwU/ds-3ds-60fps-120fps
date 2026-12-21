.thumb
@ Sonic Chronicles (USA), 120 fps in WideMelon 120. Called from OS_WaitVBlankIntr (Thumb, 0x020D96FC):
@ its movs r0,#1 / adds r1,r0,#0 at 0x020D9704 is replaced with bl 0x023DB000.
@ Every step asks the emulator for a 120 Hz display (register 0x04FFFA80 = 2, a WideMelon 120 register,
@ ignored by other emulators), then does the two replaced instructions.
@ Assemble with tools/asm.py asm 023DB000 -f games/sonicc/caves/refresh.s
    ldr   r0, =0x04FFFA80
    movs  r1, #2
    str   r1, [r0]
    movs  r0, #1
    movs  r1, #1
    bx    lr
.ltorg
