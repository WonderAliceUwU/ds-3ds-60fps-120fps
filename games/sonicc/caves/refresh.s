.thumb
@ Sonic Chronicles (USA), 120 fps in WideMelon 120. Called once per step from OS_WaitVBlankIntr (Thumb, 0x020D96FC).
@ Every step asks the emulator for a 120 Hz display (register 0x04FFFA80 = 2; it reads 2 where that exists, and other
@ emulators ignore it). While wireless is on (PXI callback 10 set, chao trading) it asks for 60: one exchange per VBlank.
@ Data: 0x023DBF00+0x18 = 2 while at 120 Hz, else 1.
@ hook 0x020D9704: movs r0,#1 / adds r1,r0,#0 -> bl ASK
ASK:
    ldr r0, =0x021B6FD0
    ldr r0, [r0]
    movs r1, #1
    cmp r0, #0
    bne 1f
    movs r1, #2
1:  ldr r0, =0x04FFFA80
    ldr r2, [r0]
    str r1, [r0]
    cmp r2, #2
    beq 2f
    movs r1, #1
2:  ldr r0, =0x023DBF18
    str r1, [r0]
    movs r0, #1
    movs r1, #1
    bx lr
