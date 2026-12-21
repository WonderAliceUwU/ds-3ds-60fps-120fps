@ Spider-Man 3: the game clock 0x02137224 counts original steps (30 a second) at every rate.
@ Patch site: 0x0204D54C (was `add r2, r2, #1`).
@ It is +1 per step in the world update 0x0204D52C and "now" for the timestamp windows of 70+ functions,
@ e.g. the wall double-tap Up jump (0x02071980: tap time [player+0x2E4] + window [0x020CC640] (7) >= now).
@ Those windows are plain step counts, so at 60 they were half as long in real time. The few that are
@ scaled by the interval go through div_clock (interval.s).
@ r2 = clock value, r1 = its address and r0 = next call argument (kept), uses r3.
clock_step:
    getph r3
    cmp   r3, #0
    addeq r2, r2, #1
    bx    lr
    .ltorg
