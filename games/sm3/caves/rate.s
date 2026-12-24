@ Spider-Man 3: the step rate, decided once per game step. First cave of the block (see notes/build_codes.py).
@
@ The game runs a fixed step. With the codes a step lasts 1 VBlank (interval 0x02134C70 = 1) instead of 2,
@ so one original step (1/30 s) becomes n = 1 << SH game steps:
@   SH = 0  limiter off (cutscenes, menus with their own timing: 60 steps a second in the original too, and at
@           120 Hz each step is shown for two pictures, see half.c)
@   SH = 1  60 Hz display: 60 steps a second
@   SH = 2  120 Hz display (WideMelon 120): 120 steps a second. Only in the F = 4 build, and only while
@           the emulator offers it: its register 0x04FFFA80 reads 2 there and 0 elsewhere, where the same
@           codes run at 60.
@ Every other cave reads SH, MASK = n - 1 or PH = G & MASK (which of the n steps this is) and none of
@ them has its own test of the limiter. Variables, outside the delivered words (the cheat engine rewrites
@ those every frame):
.equ SHV,   VARS
.equ MASKV, VARS + 4
.equ PHV,   VARS + 8
.equ GOLD,  VARS + 12
.equ STALL, VARS + 16
.equ LIMITER, 0x02134C64        @ +0xC interval, +0x10 enable byte
.equ G, 0x02133CB8              @ game steps
.equ SPEED_REG, 0x04FFFA80      @ WideMelon 120: write 2 for 120 Hz, 1 for 60

@ rd = SH (0, 1, 2)
.macro getsh rd
    ldr   \rd, =SHV
    ldr   \rd, [\rd]
.endm
@ rd = PH, flags set on it. PH 0 is the last of the n steps of an original one.
.macro getph rd
    ldr   \rd, =PHV
    ldr   \rd, [\rd]
.endm

@ Site 0x02048AA0, end of the VBlank sync 0x02048A38: `ldrb r0, [r1, #0x10]` (limiter enable), then
@ `cmp r0, #0`. r1 = LIMITER must survive. G has already advanced: PH is right for the next step.
rate_update:
    push  {r1, r4, r5}
    ldr   r12, =SHV
    ldr   r2, =G
    ldr   r2, [r2]
    ldrb  r0, [r1, #0x10]
    ldr   r3, [r1, #0xc]
    cmp   r3, #1
    cmpeq r0, #1
    movne r3, #0                @ SH = 0 unless the limiter is on with interval 1
.if F == 4
    ldr   r5, =SPEED_REG
    ldr   r4, [r12, #GOLD - SHV]
    str   r2, [r12, #GOLD - SHV]
    ldr   r1, [r12, #STALL - SHV]
    cmp   r4, r2                @ G stands still (loading): leave 120 after 3 iterations
    addeq r1, r1, #1
    movne r1, #0
    cmp   r1, #3
    movgt r1, #3
    str   r1, [r12, #STALL - SHV]
    movge r4, #1
    movlt r4, #2
.if BENCH                      @ DeSmuME has no 120 Hz: run the 120 steps anyway (tests by game step)
    mov   r1, #2
.else
    ldr   r1, [r5]
.endif
    str   r4, [r5]              @ limiter off: 120 Hz too, with 60 steps and half-way pictures (half.c)
    cmp   r3, #1
    cmpeq r4, #2
    cmpeq r1, #2
    moveq r3, #2
.endif
    str   r3, [r12]
    mov   r1, #1
    lsl   r1, r1, r3
    sub   r1, r1, #1
    str   r1, [r12, #MASKV - SHV]
    and   r1, r1, r2
    str   r1, [r12, #PHV - SHV]
    pop   {r1, r4, r5}
    bx    lr
    .ltorg
