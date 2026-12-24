.if !HAS_ANIM
.equ JNT_FLAG, 0x023DA018
@ Added at the end of battle.s and of menu.s (whichever of the two patches the format table first serves both).
@ Joint animation at a fractional frame, only while JNT_FLAG (battle.s: BV + B_HALF) is not 0: frames F and F+1 blended (scale, rotation
@ matrix, translation), as anim.s does in Black. r0 = result (0x58 bytes: flags, 21 words), r1 = anim object
@ (+0 frame, +8 resource, whose +4 is the number of frames), r2 = node
jnt_half:
    ldr r12, =JNT_FLAG
    ldr r12, [r12]
    ldr r3, [r1]
    cmp r12, #0
    movsne r12, r3, lsl #20
    ldreq r12, =JNT_CALC
    bxeq r12
    push {r4, r5, r6, r7, r8, lr}
    sub sp, sp, #0x58
    mov r4, r0
    mov r5, r1
    mov r6, r2
    mov r7, r3
    mov r0, #0
jh_copy:
    ldr r1, [r4, r0]
    str r1, [sp, r0]
    add r0, r0, #4
    cmp r0, #0x58
    blt jh_copy
    mov r0, r4
    mov r1, r5
    mov r2, r6
    ldr r12, =JNT_CALC
    blx r12
    mov r8, r7, lsr #12
    add r8, r8, #1
    ldr r0, [r5, #8]
    ldrh r0, [r0, #4]
    cmp r8, r0
    bge jh_done
    mov r8, r8, lsl #12
    str r8, [r5]
    mov r0, sp
    mov r1, r5
    mov r2, r6
    ldr r12, =JNT_CALC
    blx r12
    str r7, [r5]
    ldr r0, [r4]
    ldr r1, [sp]
    cmp r0, r1
    bne jh_done
    mov r8, r7, lsl #20
    mov r8, r8, lsr #20
    mov r0, #4
jh_lerp:
    ldr r1, [r4, r0]
    ldr r2, [sp, r0]
    sub r2, r2, r1
    smull r2, r3, r8, r2
    mov r2, r2, lsr #12
    orr r2, r2, r3, lsl #20
    add r1, r1, r2
    str r1, [r4, r0]
    add r0, r0, #4
    cmp r0, #0x58
    blt jh_lerp
jh_done:
    add sp, sp, #0x58
    pop {r4, r5, r6, r7, r8, pc}
    .ltorg
.endif
