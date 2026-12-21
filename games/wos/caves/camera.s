@ Spider-Man: Web of Shadows (USA): camera "approach target" controller 0x0207D4BC (camera
@ object: value +0x128, velocity +0xD8, target +0x90, accel A +0x9C, gain B +0xA0). Per step:
@ v += +-A, capped at d*B, plus v += d*FX_Div(min(A,B), 0x5000), value += v.
@ F = game steps per original step, SH = log2(F) (see notes/build_codes.py). Base 0x02370760.

@ Gain B is a speed per distance: B / F.  Site 0x0207D544 (ldr r0,[r7,#0xA0]).
cam_gain:
    ldr   r0, [r7, #0xA0]
    asr   r0, r0, #SH
    bx    lr

    .org  0x10
@ Spring term: the product d*k is an acceleration: / F^2 (divide the product, not the constant
@ k, which is often 1).  Site 0x0207D5FC (adds r1,r2,r1), keeps the flags for the bpl after it.
cam_spring:
    asr   r1, r1, #(2*SH)
    adds  r1, r2, r1
    bx    lr

    .org  0x20
@ Accel A / F^2, dithered with G so small values keep their average (A = 2 at F = 2 gives 0 and 1
@ alternately).  Site 0x0207D534 (ldr r0,[r2]).  Address 0x02370780.
cam_accel:
    ldr   r0, [r2]
    cmp   r0, #0
    rsblt r0, r0, #0
    ldr   r3, 1f
    ldr   r3, [r3]
    and   r3, r3, #(F*F-1)
    add   r0, r0, r3
    lsr   r0, r0, #(2*SH)
    rsblt r0, r0, #0
    bx    lr
1:  .word 0x02296248
