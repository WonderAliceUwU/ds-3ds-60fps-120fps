.thumb
@ Sonic Chronicles (USA) at 120 fps: character animations between their own frames.
@ 0x0205A21C moves one animation: object r5 (+8 ms not used yet, +0xC speed, +0x10 loops, +0x2C the library's
@ animation object). It only sets whole frames of about 33 ms, so the characters moved 30 times a second. Here the
@ part of a frame already gone (ms left / ms of a frame) goes into the low 12 bits of the frame. Every reader but the
@ library's joint calculation drops those bits (>> 12), so sounds and events come on the same frame as before.
@ The library blends joints only if the animation file says so (flags at +8: 1 = blend, 2 = also last to first).
@ hook 0x0205A3F8: add sp,#0x1c / pop {r4-r7,pc} -> bl PART. r7 = "has ended", sp+0x10 = ms of a frame.
PART:
    ldr r4, [r5, #0x2c]
    ldr r6, [r4]
    lsrs r6, r6, #12
    lsls r6, r6, #12          @ whole frame
    cmp r7, #0
    bne 9f
    ldr r0, [r5, #0xc]
    cmp r0, #0
    ble 9f                    @ backwards: whole frames
    ldr r2, [r4, #8]
    ldr r0, [r2]
    ldr r3, =0x5441004D       @ "M", "AT": textures that slide (TEXB does the part between frames)
    cmp r0, r3
    beq 3f
    ldr r3, =0x4341004A       @ "J", "AC": joints
    cmp r0, r3
    bne 9f
    movs r3, #3
    ldr r0, [r5, #0x10]
    cmp r0, #0
    bne 1f
    ldrh r0, [r2, #4]         @ does not loop: the last frame stays whole
    subs r0, #1
    lsrs r1, r6, #12
    cmp r1, r0
    bge 9f
    movs r3, #1
1:  ldr r0, [r2, #8]
    movs r1, #3
    bics r0, r1
    orrs r0, r3
    str r0, [r2, #8]
    b 4f
3:  ldr r0, [r5, #0x10]
    cmp r0, #0
    bne 4f
    ldrh r0, [r2, #4]
    subs r0, #1
    lsrs r1, r6, #12
    cmp r1, r0
    bge 9f
4:  ldr r0, [r5, #8]
    ldr r1, [sp, #0x10]
    cmp r0, r1
    bhs 9f
    ldr r3, =0x020D5CFD       @ FX_Div(ms left, ms of a frame)
    bl  CALL
    ldr r1, =0xFFF
    cmp r0, r1
    bls 2f
    movs r0, r1
2:  orrs r6, r0
9:  str r6, [r4]
    movs r0, r7
    add sp, #0x1c
    pop {r4, r5, r6, r7, pc}
CALL: bx r3

@ Texture animations (0x020CF98C): the library has no blending for these. The next frame is worked out too and the
@ slide goes part of the way to it, the short way round (a jump of a whole texture is a loop, not a slide).
@ hook 0x020CF998: lsrs r1,r1,#0x10 / asrs r2,r2,#0xc -> bl TEXA. r0 = file, r1 = material << 16, r2 = frame, r4 = result.
.equ TEX, 0x023DBF20
TEXA:
    lsrs r1, r1, #16
    ldr r3, =TEX
    stmia r3!, {r0, r1, r2}
    asrs r2, r2, #12
    bx lr

@ hook 0x020CF9A4: ldr r0,=0x3FFFFFFF / ands r1,r0 -> bl TEXB. r1 = [r4,#0x10], r4 = result. Keeps r4; returns r0, r1.
TEXB:
    push {r1, r5, r6, r7, lr}
    sub sp, #0x40
    ldr r3, =TEX
    ldmia r3!, {r0, r1, r2}
    lsls r7, r2, #20
    lsrs r7, r7, #20          @ part of the frame gone
    beq 9f
    asrs r2, r2, #12
    adds r2, #1
    ldrh r3, [r0, #4]
    cmp r2, r3
    blo 1f
    movs r2, #0
1:  mov r3, sp
    movs r5, #0
    str r5, [r3]
    bl  SRT
    ldr r0, [r4]
    ldr r1, [sp]
    movs r5, #4               @ 4 = "no slide", the values are not written then
    tst r0, r5
    beq 2f
    tst r1, r5
    bne 9f
    movs r6, #0
    str r6, [r4, #0x24]
    str r6, [r4, #0x28]
    bics r0, r5
    str r0, [r4]
2:  tst r1, r5
    beq 3f
    movs r6, #0
    str r6, [sp, #0x24]
    str r6, [sp, #0x28]
3:  ldr r0, [r4, #0x24]
    ldr r1, [sp, #0x24]
    bl  LERP
    str r0, [r4, #0x24]
    ldr r0, [r4, #0x28]
    ldr r1, [sp, #0x28]
    bl  LERP
    str r0, [r4, #0x28]
9:  add sp, #0x40
    pop {r1, r5, r6, r7}
    pop {r3}
    ldr r0, =0x3FFFFFFF
    ands r1, r0
    bx r3
LERP:
    subs r1, r1, r0
    lsls r1, r1, #20
    asrs r1, r1, #20
    muls r1, r7
    asrs r1, r1, #12
    adds r0, r0, r1
    bx lr
SRT: ldr r5, =0x020CF83D
    bx r5
