.thumb
@ Sonic Chronicles (USA): interpolated translation of a joint (NitroSystem, Thumb, 0x020CE9E4), rewritten in place.
@ The game hides parts of a model (the ball Sonic turns into, or his body) by moving them 366 units or more away in
@ one frame. The library would draw them half way there, and its product overflows from 128 units. Moves of more than
@ 32 units between two frames are therefore not interpolated: the part stays put and then jumps, as in the original.
@ Two pieces: 0x020CEA40 (last frame to first) and 0x020CEADC (all other frames). Assemble the whole file at
@ 0x020CEA40 and keep only the words of these two pieces.
    adds  r2, r3, #0            @ 020CEA40: r3 = last frame, r1 = first, r4 = fraction
    adds  r6, r4, #0
    movs  r5, #0
    b     tail
store:
    str   r2, [r0]              @ 020CEA48
    pop   {r4, r5, r6, r7}
    bx    lr
.org 0x9A
tail:
    subs  r1, r1, r2            @ 020CEADA (unchanged): r2 = this frame, r1 = next, r6 = fraction, r5 = track step (log2)
    asrs  r3, r1, #17           @ 020CEADC: 0 or -1 if it moves less than 32 units a frame
    asrs  r3, r5
    adds  r3, #1
    cmp   r3, #1
    bhi   store
    muls  r1, r6
    asrs  r1, r1, #12
    asrs  r1, r5
    adds  r2, r2, r1
    b     store
