.thumb
@ Sonic Chronicles (USA) at 120 fps: the game's clock (object 0x02109B60, updated once per step by 0x02003EFC).
@ A step of the original lasts one VBlank of 60 Hz or more. At 120 Hz every second VBlank closes one of those:
@ that step is REAL. Things that count steps (0x02003F6C: steps/30 as "seconds", used by the POW moves;
@ the victory sequence) only move on in REAL steps, and the ms of the two halves always add up to the ms the
@ original would have given to the whole step, with the slow motion factors too.
@ Data: 0x023DBF00 REAL, +4 VBlank pair of the last REAL step, +8/+C ticks of the last REAL step, +10 ms given since,
@ +14 REAL of the step before, +18 see refresh.s, +1C ms of the half step before.
@ Assemble with games/sonicc/notes/build.py
.equ DATA, 0x023DBF00

@ hook 0x02003F00: ldr r0,[r4,#4] / adds r0,#1 -> bl COUNT ; 0x02003F04: str r0,[r4,#4] -> nop
COUNT:
    ldr r3, =DATA
    ldr r0, [r3]
    str r0, [r3, #0x14]
    ldr r0, [r3, #0x18]       @ 2 at 120 Hz (refresh.s)
    ldr r1, =0x027FFC3C       @ VBlank counter
    ldr r1, [r1]
    cmp r0, #2
    bne real                  @ no 120 Hz: every step is a step of the original
    lsrs r1, r1, #1
    ldr r2, [r3, #4]
    movs r0, #0
    cmp r1, r2
    beq half
real:
    str r1, [r3, #4]
    ldr r0, [r4, #4]
    adds r0, #1
    str r0, [r4, #4]
    movs r0, #1
half:
    str r0, [r3]
    bx lr

@ hook 0x02003F1C: ldr r2,[r4,#0x28] / ldr r0,[r4,#0x2c] -> bl SINCE. r3,r1 = ticks now. Returns r2,r0 = ticks to count from.
SINCE:
    push {r3, r5, r6}
    ldr r5, =DATA
    ldr r6, [r5]
    ldr r2, [r4, #0x28]
    ldr r0, [r4, #0x2c]
    cmp r6, #0
    beq 1f
    ldr r6, [r5, #8]
    str r3, [r5, #8]
    ldr r3, [r5, #0xc]
    str r1, [r5, #0xc]
    ldr r5, [r5, #0x14]
    cmp r5, #0                @ no half step in between: the previous step, as always
    bne 1f
    cmp r6, #0                @ codes just switched on: no last REAL step yet
    beq 1f
    movs r2, r6
    movs r0, r3
1:  pop {r3, r5, r6}
    bx lr

@ hook 0x02003F4C: ldr r1,[r4,#0x34] / ldr r0,[r4,#0x30] -> bl GIVE. Returns r1 = total, r0 = ms of this step.
GIVE:
    push {r2, r3}
    ldr r2, =DATA
    ldr r0, [r4, #0x30]
    ldr r3, [r2]
    ldr r1, [r2, #0x10]
    cmp r3, #0
    bne 1f
    adds r1, r1, r0           @ half step: remember what it was given
    str r1, [r2, #0x10]
    b 2f
1:  subs r0, r0, r1
    bpl 3f
    movs r0, #0
3:  str r1, [r2, #0x1c]       @ ms of the half step before (walk.s)
    movs r1, #0
    str r1, [r2, #0x10]
    str r0, [r4, #0x30]
2:  ldr r1, [r4, #0x34]
    pop {r2, r3}
    bx lr
