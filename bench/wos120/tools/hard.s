.arm
chance: cmp r0,#0
 movle r0,#0
 bxle lr
 cmp r0,#100
 movge r0,#1
 bxge lr
 push {r0,lr}
 bl hash
 mov r1,#101
 mul r2,r0,r1
 mov r1,r2,lsr #15
 add r1,r1,#1
 pop {r2,lr}
 cmp r1,r2
 movle r0,#1
 movgt r0,#0
 bx lr
rand: push {r0,lr}
 bl hash
 pop {r1,lr}
 add r1,r1,#1
 mul r2,r0,r1
 mov r0,r2,lsr #15
 bx lr
hash: ldr r1,[sp,#4]
 ldr r2,=0x02371200
 mov r3,r1,lsr #2
 eor r3,r3,r3,lsr #7
 and r3,r3,#63
 ldr r12,[r2,r3,lsl #2]
 add r12,r12,#1
 str r12,[r2,r3,lsl #2]
 ldr r0,[r2,#0x100]
 eor r0,r0,r1
 ldr r3,=0x9E3779B1
 mul r1,r0,r3
 mla r0,r12,r3,r1
 eor r0,r0,r0,lsr #15
 ldr r3,=0x85EBCA77
 mul r1,r0,r3
 eor r1,r1,r1,lsr #13
 ldr r3,=0xC2B2AE3D
 mul r0,r1,r3
 mov r0,r0,lsr #17
 bx lr
.pool
