@ Pokemon Platinum (US), 120 fps (F = 4 only): what in the free overworld is not motion runs at the original
@ rate: once every F steps (STEP % F = 0), with FLAG cleared, so it needs no rescaling and does exactly what
@ it did: the map name banner, wipes, weather, light changes, the Poketch, fades and sound fades.
@ Built at 0x023DF400 by notes/build_codes.py. FLAG 0x023DF0F0, STEP 0x023DF0F3 (gate120.s).
@ Fixed entry table: the patched sites jump here.
    b     task                  @ 400
    b     effect                @ 404
    b     input                 @ 408
    b     fade                  @ 40C
    b     sound                 @ 410
    b     bright                @ 414
    b     pktick                @ 418

@ once(r12 = function, Thumb + 1, r0-r3 its arguments): plain call at 30, else as above.
once:
    ldr   r3, litFlag           @ (no caller passes a 4th argument)
    ldrb  r3, [r3]
    cmp   r3, #0
    bxeq  r12
    ldr   r3, litFlag
    ldrb  r3, [r3, #3]
    tst   r3, #F-1
    bxne  lr
    stmfd sp!, {r4, lr}
    ldr   r4, litFlag
    mov   r3, #0
    strb  r3, [r4]
    blx   r12
    mov   r3, #1
    strb  r3, [r4]
    ldmfd sp!, {r4, pc}

@ SysTaskManager_ExecuteTasks 0x0201CDD4, site 0x0201CDFC (was ldr r1,[r0,#0x10] + blx r2): r0 task, r2
@ callback, r5 manager. The VBlank manager (IRQ) and the WHITE list run every step.
@ Key presses and touches of the skipped steps are shown to the task when it runs (ACC, see input).
task:
    ldr   r1, [r0, #0x10]
    mov   r12, r2
    ldr   r3, litFlag
    ldrb  r3, [r3]
    cmp   r3, #0
    bxeq  r12
    ldr   r3, litSys
    ldr   r3, [r3, #0x1C]
    cmp   r3, r5
    bxeq  r12
    adr   r3, white
1:  ldr   r2, [r3], #4
    cmp   r2, r12
    bxeq  r12
    cmp   r2, #0
    bne   1b
    ldr   r3, litFlag
    ldrb  r3, [r3, #3]
    tst   r3, #F-1
    bxne  lr
    stmfd sp!, {r4, lr}
    bl    swap
    bl    once
    bl    swap
    ldmfd sp!, {r4, pc}
@ swap the pressed keys / touch of gSystem with ACC. Keeps r0, r1, r12.
swap:
    stmfd sp!, {r0, r1, r5, r6}
    ldr   r0, litSys
    ldr   r1, litAcc
    ldr   r2, [r0, #0x3C]       @ pressedKeysRaw
    ldr   r3, [r1]
    str   r3, [r0, #0x3C]
    str   r2, [r1]
    ldr   r2, [r0, #0x40]       @ pressedKeysRepeatableRaw
    ldr   r3, [r1, #4]
    str   r3, [r0, #0x40]
    str   r2, [r1, #4]
    ldr   r2, [r0, #0x48]       @ pressedKeys
    ldr   r3, [r1, #8]
    str   r3, [r0, #0x48]
    str   r2, [r1, #8]
    ldr   r2, [r0, #0x4C]       @ pressedKeysRepeatable
    ldr   r3, [r1, #0xC]
    str   r3, [r0, #0x4C]
    str   r2, [r1, #0xC]
    add   r0, r0, #0x60
    ldrh  r2, [r0]              @ touchPressed
    ldrh  r3, [r1, #0x10]
    strh  r3, [r0]
    strh  r2, [r1, #0x10]
    ldmfd sp!, {r0, r1, r5, r6}
    bx    lr

@ Main loop: ReadKeypadAndTouchpad, site 0x02000D8C. ACC = presses since the last step with STEP % F = 0.
input:
    stmfd sp!, {r4, lr}
    ldr   r12, litBegin         @ caves/menu.c
    blx   r12
    ldr   r12, litRead
    blx   r12
    ldr   r0, litSys
    ldr   r1, litAcc
    ldr   r2, litFlag
    ldrb  r3, [r2, #3]
    ldrb  r2, [r2]
    and   r3, r3, #F-1
    cmp   r2, #0
    cmpne r3, #1                @ at 30, or the first step after one that showed them
    mov   r4, #0
    streq r4, [r1]
    streq r4, [r1, #4]
    streq r4, [r1, #8]
    streq r4, [r1, #0xC]
    streqh r4, [r1, #0x10]
    ldr   r2, [r0, #0x3C]
    ldr   r3, [r1]
    orr   r3, r3, r2
    str   r3, [r1]
    ldr   r2, [r0, #0x40]
    ldr   r3, [r1, #4]
    orr   r3, r3, r2
    str   r3, [r1, #4]
    ldr   r2, [r0, #0x48]
    ldr   r3, [r1, #8]
    orr   r3, r3, r2
    str   r3, [r1, #8]
    ldr   r2, [r0, #0x4C]
    ldr   r3, [r1, #0xC]
    orr   r3, r3, r2
    str   r3, [r1, #0xC]
    add   r0, r0, #0x60
    ldrh  r2, [r0]
    ldrh  r3, [r1, #0x10]
    orr   r3, r3, r2
    strh  r3, [r1, #0x10]
    ldmfd sp!, {r4, pc}

@ Field effect manager 0x0207153C: the update of one effect, site 0x0207154A (was ldr r2,[r4] + blx r2). Effects
@ follow their character every step and their animations are scaled by FLAG, those that only count (THR) run
@ at the original rate. Drawing is another callback and always runs.
effect:
    ldr   r12, [r4]
    adr   r3, thr
1:  ldr   r2, [r3], #4
    cmp   r2, r12
    beq   once
    cmp   r2, #0
    bne   1b
    bx    r12

@ Main loop: ExecScreenFade (site 0x02000DFE), SoundSystem_Tick (0x02000E0C), BrightnessController_Update
@ (0x02000DFA, so the codes' guard word is another one than in the 60 fps codes).
fade:
    ldr   r12, litFade
    b     once
sound:
    ldr   r12, litSound
    b     once
bright:
    ldr   r12, litBright
    b     once

@ Poketch (overlay 25): its sprites must be sent to the sprite list every step (the list is emptied every
@ step), but their animation clock ticks at the original rate. Site 0x02255636 in the update of all its sprites
@ (was adds r0,#8 + lsls r1,r1,#0xc, r1 = 2: two ticks).
pktick:
    add   r0, r0, #8
    mov   r1, #0x2000
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    bxeq  lr
    ldr   r12, litFlag
    ldrb  r12, [r12, #3]
    tst   r12, #F-1
    movne r1, #0
    bx    lr

litFlag:   .word 0x023DF0F0
litSys:    .word 0x021BF67C
litAcc:    .word 0x023DFB40     @ 5 words (not written by the codes)
litRead:   .word 0x02017B9D
litBegin:  .word BEGIN
litFade:   .word 0x0200F27D
litSound:  .word 0x02003BD9
litBright: .word 0x0200ABF1
@ Tasks of the free overworld that must run every step (Thumb + 1). ov5 is loaded whenever FLAG = 1.
white:
    .word 0x020627E9            @ map objects (movement)
    .word 0x02071421            @ field effects (see effect)
    .word 0x021D1B25, 0x021D1B49    @ map feature manager
    .word 0x021D6285            @ field sprite list: draws (its animation is scaled by FLAG)
    .word 0x021EE031, 0x021EE1E9, 0x021EE2C5, 0x021EE2D1    @ characters' textures and frames
    .word 0x021E964D, 0x021EF05D    @ map loading while walking
    .word 0x02254655            @ Poketch sprites (see pktick)
    .word 0
thr:
    .word 0x021F1FE5            @ waits 16 steps, then fades out 2 levels a step
    .word 0x021F235D            @ 5-frame animation with a wait step between frames
    .word 0x021F5515            @ stays for a number of steps
    .word 0x021F5E59, 0x021F5CD5, 0x021F5F25    @ "!" and the other emotes: bounce and wait
    .word 0
