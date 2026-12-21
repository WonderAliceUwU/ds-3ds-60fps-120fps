@ Spider-Man: Web of Shadows (USA): 120 fps only (F = 4). Base 0x02370880.
@ (At F = 2 the limit 200 fits the byte and the counter counts every step.)

@ Web-move state counter +0x88 is a byte: the hang before the yoyo (100 original steps) would need
@ 400. It is compared with 200 at every F, and at F = 4 it counts every other step instead:
@ r1 = r0 + 1 only when G is even.  Site 0x020CE6A4 (add r1,r0,#1), before
@ `and r0,r1,#0xFF / strb r1,[r4,#0x88] / cmp r0,#200`. No flags changed.
hang_count:
    ldr   r1, 1f
    ldr   r1, [r1]
    and   r1, r1, #1
    rsb   r1, r1, #1
    add   r1, r0, r1
    bx    lr
1:  .word 0x02296248
