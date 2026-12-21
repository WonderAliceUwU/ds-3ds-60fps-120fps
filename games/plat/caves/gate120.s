@ Pokemon Platinum (US), 120 fps gate for WideMelon 120 (F = 4 only, gate.s is the 60 fps one).
@ Built at 0x023DF260 by notes/build_codes.py.
@ Patch site: 0x02000DC4 (Thumb) blx, was `ldr r0,[r4,#0x30]` + `cmp r0,#0`, the `bne` that follows skips
@ the extra VBlank wait when Z is clear. The free overworld (field system application, field map running, no
@ field task) runs one step per VBlank at 120 Hz. Everything else (battles, menus, dialogue, scripts, warps)
@ keeps the original two VBlanks at 60 Hz.
@ The emulator's register 0x04FFFA80 reads 2 where 120 Hz is available, 0 on a DS or in other emulators: then
@ the game stays at its own 30 and nothing is rescaled. It only listens to the ARM9: hence a cave.
@ FLAG 0x023DF0F0 = 1: this step is one of F (all rescale caves read it). STEP 0x023DF0F3 counts steps: what
@ must run at the original rate runs when STEP % F = 0 (caves/throttle120.s). Uses r0-r3, r12.
gate:
    mov   r0, #0
    ldr   r1, litApp
    ldr   r1, [r1, #0xC]        @ sApplication current ApplicationManager
    cmp   r1, #0
    beq   1f
    ldr   r2, [r1, #4]          @ template.main
    ldr   r3, litMain
    cmp   r2, r3
    bne   1f
    ldr   r1, [r1, #0x1C]       @ FieldSystem
    ldr   r2, [r1, #0x68]       @ runningFieldMap
    cmp   r2, #0
    beq   1f
    ldr   r2, [r1, #0x10]       @ field task
    cmp   r2, #0
    bne   1f
    ldr   r2, litReg
    ldr   r2, [r2]
    cmp   r2, #2                @ 120 Hz available
    moveq r0, #1
1:  ldr   r2, litReg
    add   r1, r0, #1
    str   r1, [r2]              @ ask for 120 Hz (2) or 60 Hz (1)
    ldr   r12, litFlag
    strb  r0, [r12]
    ldrb  r1, [r12, #3]
    add   r1, r1, #1
    strb  r1, [r12, #3]
    ldr   r1, [r4, #0x30]       @ gSystem.frameCounter
    orr   r0, r0, r1
    b     0x023DF120            @ ovpatch (caves/overlay.s): returns cmp r0,#0 + bx lr
litApp:  .word 0x02101D20
litMain: .word 0x0203CCCD
litFlag: .word 0x023DF0F0
litReg:  .word 0x04FFFA80
