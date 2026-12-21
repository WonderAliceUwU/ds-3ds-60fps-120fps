@ Spider-Man: Web of Shadows (USA): hero air attack lockout and input buffer. Base 0x023709E0.

@ The hero state machine (class 0x021352A4, update 0x020B42F8) keeps byte countdowns at
@ +0x8A..+0x91 and +0x94, decremented once per game step in 0x020B4320..0x020B4460. One of them,
@ +0x90, is the air attack lockout: an air attack (state 51) that ends sets +0x80 = 2 (no more air
@ attacks this jump) and +0x90 = 10 (0x020C405C, also 0x020C32E4, 0x020C377C, 0x020C3D5C). At 0,
@ 0x020CA840 clears +0x80. Unscaled, the lockout lasted 10 / F original steps, air attacks chained
@ and kept Spider-Man up after an uppercut. 10 x F would fit the byte, but there are four setters
@ (and 0x020A2150.. set the same offset of another class), so +0x90 counts only on steps where
@ G is a multiple of F instead.
@ Gating the whole block was tried: the web zip up (tests/webzip_up.json at F = 4) then let
@ Spider-Man slide off the top. The other countdowns are left as they were.
@ Site 0x020B437C (ldrsb r0,[r4,#0x90]). On the other steps it returns to 0x020B43A4, the next
@ countdown (+0x8A). r0 and r1 are free here.
sm_timers:
    ldr   r0, 1f
    ldr   r0, [r0]
    tst   r0, #(F - 1)
    ldrsbeq r0, [r4, #0x90]
    bxeq  lr
    ldr   lr, 2f
    bx    lr
1:  .word 0x02296248
2:  .word 0x020B43A4

@ Input buffer at +0x28 (16-byte entries: command, time to live at +4, ...): 0x020CF908 drops the
@ expired entries and decrements every time to live, once per game step. A Y pressed during the air
@ attack lockout stays buffered about 8 original steps and fires when the lockout ends. Unscaled,
@ it expired F times sooner and the press was lost. Site 0x020B4308 (bl 0x020CF908), r0 = buffer.
@ Base + 0x24.
buf_age:
    ldr   r1, 1b
    ldr   r1, [r1]
    tst   r1, #(F - 1)
    bxne  lr
    b     0x020CF908
