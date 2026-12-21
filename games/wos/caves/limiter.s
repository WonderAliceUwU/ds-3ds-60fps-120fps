@ Spider-Man: Web of Shadows (USA): gated frame limiter. The main loop waits until the VBlank
@ count r0 reaches 2 (`cmp r0,#2` at 0x020067BC and 0x020067CC). Both compares now call these
@ caves and compare r0 with a threshold instead:
@ - 1 VBlank while gameplay runs: the global step counter G (its copy, see gcopy.s) advanced since the
@   previous main-loop iteration,
@ - 2 VBlanks (the original 30 fps) once G has stalled for 3 iterations: intro comic, menus and
@   pause, whose timings count iterations and not G (the revive minigame: see minigame.s).
@ State at 0x02370690: previous G (+0), stall count (+4, capped at 4), threshold (+8).
@ F = game steps per original step (see notes/build_codes.py). With F = 4 (120 fps) the gate
@ also asks WideMelon 120 for a 120 Hz display while gameplay runs (register 0x04FFFA80 = 2: one
@ VBlank is then 1/120 s) and for 60 Hz otherwise (= 1: two VBlanks are the original 1/30 s).
@ The register is ARM9-only, so this cave writes it, not an AR code. Other emulators ignore it.
@ Base 0x023706AC.

@ Second compare (0x020067CC): use the threshold the first one stored.
limiter_cmp:
    ldr   r12, 1f
    ldr   r12, [r12, #8]
    cmp   r0, r12
    bx    lr
1:  .word 0x02370690

@ First compare (0x020067BC): update the gate, then compare.  Address 0x023706C0.
gate:
    push  {r1, r2, r3}
    ldr   r1, litG
    ldr   r1, [r1]
    ldr   r2, litState
    ldr   r3, [r2]
    cmp   r1, r3
    str   r1, [r2]              @ previous G = G
    beq   1f
    mov   r3, #0                @ G advanced: stall count 0, threshold 1
    str   r3, [r2, #4]
    mov   r3, #1
    b     2f
1:  ldr   r3, [r2, #4]          @ G stalled: count up to 4
    add   r3, r3, #1
    cmp   r3, #4
    movgt r3, #4
    str   r3, [r2, #4]
    cmp   r3, #3
    movge r3, #2
    movlt r3, #1
2:  str   r3, [r2, #8]
.if F == 4
    ldr   r1, litReg            @ display rate: 2 (120 Hz) with threshold 1, 1 (60 Hz) with 2
    rsb   r2, r3, #3
    str   r2, [r1]
.endif
    mov   r12, r3
    pop   {r1, r2, r3}
    cmp   r0, r12
    bx    lr
litG:     .word GCOPY
litState: .word 0x02370690
.if F == 4
litReg:   .word 0x04FFFA80
.endif
