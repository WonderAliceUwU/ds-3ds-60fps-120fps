@ Pokemon SoulSilver (US), 120 fps: animation clocks of the overworld at the original speed while the
@ gate flag (0x023DF0F0, written by gate.s) is set. Same functions as Platinum (found by signature,
@ notes/sigfind.py). Assemble:  tools/asm.py asm 023DF060 -f games/soulsilver120/caves/field.s
@ Thumb sites call the ARM entries with blx and they return with bx lr, the two entry hooks (functions
@ that push no lr) jump back with a register the function sets later anyway. Uses r12 (+ noted regs).

@ 0x023DF060 Sprite_UpdateAnim 0x020249B0 (2D cell anims), site 0x020249B2 (was adds r2,r0,#0 + adds r2,#0xec)
sprite:
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r1, r1, asr r12
    adds  r2, r0, #0xec
    bx    lr
@ 0x023DF078 billboard GetAndAdvanceAnim 0x020243A4 (overworld characters), site 0x020243A6
@ (was adds r5,r0,#0 + adds r4,r1,#0)
billboard:
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r1, r1, asr r12
    mov   r5, r0
    mov   r4, r1
    bx    lr
@ 0x023DF094 Easy3DAnim_UpdateLooped 0x02018124, site 0x02018126 (was adds r4,r0,#0 + ldr r0,[r4,#8])
easy3d:
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r1, r1, asr r12
    mov   r4, r0
    ldr   r0, [r4, #8]
    bx    lr
litFlag: .word 0x023DF0F0
