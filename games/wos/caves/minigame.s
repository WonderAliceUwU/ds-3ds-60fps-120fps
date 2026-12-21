@ Spider-Man: Web of Shadows (USA): revive minigame shown at the full rate. Base 0x02370B20.
@ Its play function 0x020EAAE0 (r0 = minigame M) is one 30 Hz step: orbs, timer, spawns. G stalls
@ in it, so the limiter gate kept it at 30 fps. Now it runs F times per step: the step itself runs
@ once in F calls (same rules, same difficulty) and on the other calls only the orb sprites move, to
@ position + velocity x k / F. An orb being dragged goes to the stylus directly.
@ A new key or a new touch lasts one call: it runs the step at once (and restarts the count of F),
@ otherwise F - 1 taps in F would be lost.
@ The gate (limiter.s) compares G with its value of the previous iteration (0x02370690): writing a
@ different value there makes it see a gameplay step, so it keeps 1 VBlank and 120 Hz.
@ Counter k at 0x02370684. Site 0x020EAAE0 (push {r4,r5,lr}) -> b.
@ M: +0xC8 orb list (node: next, -, orb + 4), +0x1C0 paused. Orb: +0xC position, +0x18 velocity,
@ +0x24 sprite, +0xCC dragged, +0xD0 offset to the stylus.
@ Input: 0x02145A48 +6 keys just pressed. Touch at 0x02145A88: x, y, touched, error (4 halfwords),
@ and the previous sample at +8.
minigame:
    ldr   r12, litPrevG
    ldr   r1, litG
    ldr   r1, [r1]
    mvn   r1, r1
    str   r1, [r12]
    ldr   r3, litK
    ldr   r2, [r3]
    add   r2, r2, #1
    cmp   r2, #F
    bhs   step
    ldr   r1, litKeys
    ldrh  r1, [r1, #6]
    cmp   r1, #0
    bne   step
    ldr   r12, litTouch         @ same test as 0x020EAC4C: touched now, not before
    ldrh  r1, [r12, #6]
    cmp   r1, #0
    bne   between
    ldrh  r1, [r12, #4]
    cmp   r1, #0
    beq   between
    ldrh  r1, [r12, #0xE]
    cmp   r1, #0
    bne   step
    ldrh  r1, [r12, #0xC]
    cmp   r1, #0
    bne   between
step:
    mov   r2, #0
    str   r2, [r3]
    push  {r4, r5, lr}
    b     0x020EAAE4

between:
    str   r2, [r3]
    ldrb  r1, [r0, #0x1C0]
    cmp   r1, #0
    bxne  lr
    push  {r4, r5, r6, lr}
    sub   sp, sp, #8
    mov   r5, r2                @ k
    ldr   r4, [r0, #0xC8]
orb:
    cmp   r4, #0
    beq   done
    ldr   r6, [r4, #8]
    cmp   r6, #0
    beq   next
    sub   r6, r6, #4
    ldrb  r0, [r6, #0xCC]
    cmp   r0, #0
    bne   dragged
    ldr   r0, [r6, #0x18]
    mul   r1, r0, r5
    ldr   r0, [r6, #0xC]
    add   r0, r0, r1, asr #SH
    str   r0, [sp]
    ldr   r0, [r6, #0x1C]
    mul   r1, r0, r5
    ldr   r0, [r6, #0x10]
    add   r0, r0, r1, asr #SH
    str   r0, [sp, #4]
    b     place
dragged:
    ldr   r12, litTouch
    ldrh  r0, [r12, #4]
    cmp   r0, #0
    beq   next
    ldrh  r0, [r12, #6]
    cmp   r0, #0
    bne   next
    ldrh  r0, [r12]
    ldr   r1, [r6, #0xD0]
    add   r0, r1, r0, lsl #12
    str   r0, [sp]
    ldrh  r0, [r12, #2]
    ldr   r1, [r6, #0xD4]
    add   r0, r1, r0, lsl #12
    str   r0, [sp, #4]
place:
    add   r0, r6, #0x24
    mov   r1, sp
    bl    0x0200E23C            @ sprite position
next:
    ldr   r4, [r4]
    b     orb
done:
    add   sp, sp, #8
    pop   {r4, r5, r6, pc}
litPrevG: .word 0x02370690
litG:     .word GCOPY
litK:     .word 0x02370684
litKeys:  .word 0x02145A48
litTouch: .word 0x02145A88
