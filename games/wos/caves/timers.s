@ Spider-Man: Web of Shadows (USA): countdowns that only count one step in F, so they last the
@ original real time. G = global step counter, +1 per game step (fixed copy, see gcopy.s).
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py). Base 0x02370500.

@ Countdown timer: the game does `subs r0,r0,#1` at 0x0205E308 (patched to `b` here) and goes on
@ at 0x0205E30C with the flags of the result.
countdown:
    ldr   r1, 1f
    ldr   r1, [r1]
    tst   r1, #(F-1)
    subseq r0, r0, #1           @ only when G % F == 0
    addsne r0, r0, #0           @ other steps: same flags as a subs that left r0 unchanged
    b     0x0205E30C
    .org  0x1C
1:  .word GCOPY

    .org  0x40
@ Enemy wait between attacks (obj+0x80): `subgt r0,r0,#1` at 0x0208BADC (patched to `b` here),
@ followed by its store at 0x0208BAE0, back at 0x0208BAE4.  Address 0x02370540.
enemy_wait:
    cmp   r0, #0
    ble   2f
    ldr   r1, 3f
    ldr   r1, [r1]
    tst   r1, #(F-1)
    subeq r0, r0, #1
    streq r0, [r6, #0x80]
2:  b     0x0208BAE4
3:  .word GCOPY
