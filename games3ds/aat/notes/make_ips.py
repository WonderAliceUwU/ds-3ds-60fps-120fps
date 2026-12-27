"""Build the exefs/code.ips of the Ace Attorney Trilogy (USA) 120 fps patch.

    .venv/bin/python games3ds/aat/notes/make_ips.py OUT.ips [--code out/aat/code.bin]

Same engine as Apollo Justice (games3ds/aa4), an older build, and the same idea. The game takes one fixed step per refresh and counts steps
everywhere, so its logic stays at 60 a second. The main loop (0x101738) did: input, tasks (the logic), animation, build the pictures,
show them. The patch replaces the last three by FRAME, which shows two pictures for each step: half way between the last step and this
one, and then the step itself. If the game asks for more refreshes per step (interval, 0x2DF1F0), it gets two pictures per refresh of 60 Hz. A step
that arrives late gets fewer.

Everything 2D is a quad of a pool (+0 serial number, never reused; +4 flags, 0x20 = hidden; +8 texture; +0xC four vertices
of x y z r g b a u v; +0x9C matrix 3x4; +0xDC priority; +0xE0 colour; +0xE4 opacity), listed in the scenes of 0x4CE360. FRAME keeps
a copy of all of them from step to step, puts the average in the quads, draws, and puts the real values back. The same
with the cameras (0x475C9C), the 3D models (0x4C9000) and the two full-screen fades (0x4770D4).
What is not averaged: things born in this step, jumps (a big move must go on from the last one), a change of drawing.

There is no single free piece of code as big as the patch, so it goes in three (SECTIONS), linked together.
"""
import argparse
import os
import struct
import subprocess
import tempfile

BIN = os.environ.get("ARM_NONE_EABI", "/opt/homebrew/bin/arm-none-eabi-")
CODE_BASE = 0x100000
# free places (notes/deadcode.py: neither ARM nor Thumb code reaches them)
SECTIONS = {
    ".main": (0x253594, 0x254000),   # end of the last page of .text
    ".models": (0x1CA1B8, 0x1CA554),  # half of a memmove that nothing calls
    ".cams": (0x21D70C, 0x21D8CC),   # a constructor that nothing calls
}

SRC = """
.equ VARP, 0x555ff4   @ the last 12 bytes of the last page of .bss: only the address of the variables fits there
.equ SCENES, 0x4ce360
.equ LCD, 0x549ae0
.equ PRES, 0x2df1f0
.equ CAMS, 0x475c9c
.equ FADES, 0x4770d4
.equ SAVING, 0x2df250
.equ vA, 0        @ copy of the last step
.equ vB, 4        @ copy of this step
.equ vNA, 8
.equ vNB, 12
.equ vCAM, 16     @ cameras: last, this (0x60 bytes each, 8 of each)
.equ vTICK, 20
.equ vVB, 24
.equ vFADE, 32    @ last fades (32 bytes), this one's (32 bytes)
.equ vT, 96       @ how far between the last step and this one the picture is: T, and U = 1 - T
.equ vU, 100
.equ vK, 28       @ the same in quarters
.equ vDUE, 124    @ refresh in which the last step had to be shown
.equ vMA, 104     @ models: copy of the last step, of this one, and the end of each
.equ vMB, 108
.equ vMAE, 112
.equ vMBE, 116
.equ vSLOW, 136   @ 1 = 60 Hz display
.equ vCHG, 140    @ measures in a row that say the other thing
.equ vHINT, 0x120  @ record of A after the last one found: the next quad is most often that one
.equ vSMAX, 0x124  @ highest serial of the last step, and of this one
.equ vSNOW, 0x128
.equ vCLK, 0x90
.equ MODELS, 0x4c9004
.equ CAP, 512       @ quads copied in each step
.equ VSIZE, 0x200

.section .main, "ax"
frame:
  push {r3-r11, lr}
  vpush {d8-d15}
  bl 0x108d3c
  bl 0x108bd8
  ldr r4, =PRES
  ldr r6, =VARP
  ldr r5, [r6]
  cmp r5, #0
  bne have
  bl alloc
  movs r5, r0
  str r5, [r6]
have:
  cmp r5, #0
  blne clocks_before
  ldrsb r0, [r4, #1]
  bl 0x108a04
  cmp r5, #0
  blne clocks_after
  ldrsb r0, [r4, #1]
  bl 0x109d18
  cmp r5, #0
  beq plain
ready:
  @ how long does a refresh last? 60 Hz display: one picture per step, as the original
  svc 0x28
  ldr r1, =LCD
  ldr r2, [r1, #0x154]
  ldr r3, [r5, #vTICK]
  ldr r1, [r5, #vVB]
  str r0, [r5, #vTICK]
  str r2, [r5, #vVB]
  sub r0, r0, r3
  subs r6, r2, r1
  moveq r6, #1
  ldr r1, =3360000
  mul r1, r6, r1
  cmp r0, r1
  mov r0, #0
  movhi r0, #1
  @ one late step is not another display: change after four measures in a row
  ldr r1, [r5, #vSLOW]
  ldr r3, [r5, #vCHG]
  cmp r0, r1
  addne r3, r3, #1
  moveq r3, #0
  cmp r3, #4
  movhs r1, r0
  movhs r3, #0
  str r1, [r5, #vSLOW]
  str r3, [r5, #vCHG]
  cmp r1, #0
  beq fast
  mov r0, #0
  bl capture
plain:
  bl overlays
  bl 0x1cba4c
  vpop {d8-d15}
  pop {r3-r11, pc}
fast:
  @ r6 pictures per step, r8 refresh in which the last step had to be shown, r9 number of this picture, r11 interval of the game
  ldrb r11, [r4]
  add r6, r11, #1
  lsl r6, r6, #1
  ldr r1, [r4, #0xc]    @ refresh of the last picture
  ldr r8, [r5, #vDUE]
  sub r0, r1, r8
  cmp r0, #2            @ a step shown one or two refreshes late is made up for; more (a load) is not, as in the original
  movhi r8, r1
  sub r9, r2, r8
  add r9, r9, #1
  cmp r9, #1
  movlt r9, #1
  mov r7, #1
  cmp r9, r6
  movlt r7, #2
  mov r0, r7
  bl capture
  ldr r0, =SAVING
  ldr r10, [r0, #0x20]
between:
  cmp r9, r6
  bge real
  vmov s0, r9
  vmov s1, r6
  vcvt.f32.s32 s0, s0
  vcvt.f32.s32 s1, s1
  vdiv.f32 s0, s0, s1
  vldr s2, one
  vldr s3, four
  vsub.f32 s2, s2, s0
  vmul.f32 s3, s3, s0
  vcvt.s32.f32 s3, s3
  vstr s0, [r5, #vT]
  vstr s2, [r5, #vU]
  vstr s3, [r5, #vK]
  bl clocks_mix
  bl 0x108bd8            @ animated materials (textures that slide) and bones at that time
  bl mix_all
  bl 0x108d3c
  bl overlays
  add r0, r8, r9
  bl show
  ldr r0, =SAVING
  str r10, [r0, #0x20]
  mov r7, #3
  ldr r0, =LCD
  ldr r0, [r0, #0x154]
  sub r0, r0, r8
  add r0, r0, #1
  add r9, r9, #1
  cmp r9, r0
  movlt r9, r0
  b between
real:
  cmp r7, #3
  bne untouched
  mov r2, #8
  bl clocks_set         @ the time this step's models and cameras were made with
  bl 0x108bd8
  bl restore
  bl 0x108d3c
  mov r2, #12
  bl clocks_set
untouched:
  bl overlays
  add r0, r8, r6
  str r0, [r5, #vDUE]
  bl show
  vpop {d8-d15}
  pop {r3-r11, pc}
one: .float 1.0
four: .float 4.0

@ show the picture in refresh r0, or in the next one if that is gone
show:
  push {r4, lr}
  ldr r1, [r4, #0xc]
  sub r0, r0, r1
  subs r0, r0, #1
  movmi r0, #0
  strb r0, [r4]
  bl 0x1cba4c
  strb r11, [r4]
  pop {r4, pc}

@ clocks of the animations (list 0x54AF50, time in +0x3C): 0x10881C (models) and 0x1089FC (cameras) read them before they go on.
@ of each one: which, time in the last step, in this one, after it
clocks_before:
  add r0, r5, #vCLK
  ldr r1, =0x54af54
  ldr r2, [r1]
  mov r3, #8
clock:
  cmp r2, r1
  moveq r2, #0
  streq r2, [r0]
  bxeq lr
  ldr r12, [r0]
  str r2, [r0]
  vldr s0, [r2, #0x3c]
  cmp r12, r2
  vldreq s1, [r0, #8]
  vmovne.f32 s1, s0
  vstr s1, [r0, #4]
  vstr s0, [r0, #8]
  ldr r2, [r2]
  add r0, r0, #16
  subs r3, r3, #1
  bne clock
  str r3, [r0]
  bx lr
clocks_mix:
  add r0, r5, #vCLK
  vldr s0, [r5, #vT]
  vldr s4, four
clock_m:
  ldr r1, [r0]
  cmp r1, #0
  bxeq lr
  vldr s1, [r0, #4]
  vldr s2, [r0, #8]
  vsub.f32 s3, s2, s1
  vabs.f32 s5, s3
  vcmpe.f32 s5, s4      @ it went round, or was set: no way between the two
  vmrs apsr_nzcv, fpscr
  vmlale.f32 s1, s3, s0
  vmovgt.f32 s1, s2
  vstr s1, [r1, #0x3c]
  add r0, r0, #16
  b clock_m

overlays:
  push {r4, lr}
  bl 0x10a050
  bl 0x10ad9c
  bl 0x103e54
  pop {r4, pc}

alloc:                  @ r0 = the variables, or 0: then the copies of quads (last step, this one), cameras and models
  push {r4, lr}
  sub sp, sp, #8
  mov r0, #0
  str r0, [sp]
  str r0, [sp, #4]
  ldr r0, =VSIZE + CAP * 0x200 + 0x600 + 0x8000
  mov r1, #4
  mov r2, #0x20
  mov r3, #1
  bl 0x1cb470
  add sp, sp, #8
  cmp r0, #0
  popeq {r4, pc}
  mov r1, #0
  add r2, r0, #VSIZE
clr:
  str r1, [r2, #-4]!
  cmp r2, r0
  bne clr
  add r2, r0, #VSIZE
  add r3, r2, #0x600
clr2:
  str r1, [r2], #4
  cmp r2, r3
  bne clr2
  sub r3, r3, #0x600
  str r3, [r0, #vCAM]
  str r2, [r0, #vMA]
  str r2, [r0, #vMAE]
  add r2, r2, #0x4000
  str r2, [r0, #vMB]
  str r2, [r0, #vMBE]
  add r2, r2, #0x4000
  str r2, [r0, #vA]
  add r2, r2, #CAP * 0x100
  str r2, [r0, #vB]
  pop {r4, pc}

@ copy every visible quad into B; with r0 = 2 also find each one in A and decide whether it is averaged (+0xC of the record)
@ r4 end of scenes, r5 vars, r6 scene pointer, r7 mode, r8 quad list, r9 its end, r10 = next of A, r11 = next of B, sp+0 end of A, sp+4 end of B, sp+8 scene number
capture:
  push {r4-r11, lr}
  sub sp, sp, #16
  mov r7, r0
  ldr r0, [r5, #vA]
  ldr r1, [r5, #vB]
  str r1, [r5, #vA]
  str r0, [r5, #vB]
  mov r11, r0
  add r0, r0, #CAP * 0x100
  str r0, [sp, #4]
  ldr r0, [r5, #vNB]
  str r0, [r5, #vNA]
  add r0, r1, r0, lsl #8
  str r0, [sp]
  mov r10, r1
  str r1, [r5, #vHINT]
  ldr r0, [r5, #vSNOW]
  str r0, [r5, #vSMAX]
  mov r0, #0
  str r0, [r5, #vSNOW]
  str r0, [sp, #8]
  ldr r0, =SCENES
  ldr r6, [r0, #4]
  ldr r4, [r0, #8]
scene:
  cmp r6, r4
  beq scenes_done
  ldr r0, [r6]
  ldrb r1, [r0, #4]
  tst r1, #1
  beq next_scene
  add r0, r0, #0x5600
  ldr r8, [r0, #4]
  ldr r9, [r0, #8]
quad:
  cmp r8, r9
  beq next_scene
  ldr r0, [r8], #4
  ldrb r1, [r0, #4]
  tst r1, #0x20
  bne quad
  ldr r1, [sp, #4]
  cmp r11, r1
  beq scenes_done
  @ r0 quad. record: quad, serial, scene | used << 31, record of A | vertices too, last move x, y, 0, 0, quad + 0xC ...
  ldr r2, [r0]
  ldr r3, [sp, #8]
  ldr r1, [r5, #vSNOW]
  cmp r2, r1
  strhi r2, [r5, #vSNOW]
  mov r1, #0
  stm r11, {r0, r2, r3}
  str r1, [r11, #0xc]
  str r1, [r11, #0x10]
  str r1, [r11, #0x14]
  add r1, r0, #8
  add r12, r11, #0x20
  vldmia r1!, {s0-s27}
  vstmia r12!, {s0-s27}
  vldmia r1, {s0-s27}
  vstmia r12, {s0-s27}
  cmp r7, #2
  bne copied
  @ the same quad in A: both are in order of scene and serial
seek:
  ldr r1, [sp]
  cmp r10, r1
  beq reborn
  ldr r1, [r10, #8]
  bic r1, r1, #0x80000000
  cmp r1, r3
  blo seek_on
  bhi reborn
  ldr r1, [r10, #4]
  cmp r1, r2
  beq same
  bhi reborn
seek_on:
  add r10, r10, #0x100
  b seek
same:
  mov r1, r10
  b found
reborn:
  @ the lists are not always in order: look for it in all of A, and go on from there (a serial above all of A's is new)
  ldr r12, [r5, #vSMAX]
  cmp r2, r12
  bhi remade
  ldr r1, [r5, #vA]
anywhere:
  ldr r12, [sp]
  cmp r1, r12
  beq remade
  ldr r12, [r1, #4]
  cmp r12, r2
  ldreq r12, [r1, #8]
  biceq r12, r12, #0x80000000
  cmpeq r12, r3
  moveq r10, r1
  beq found
  add r1, r1, #0x100
  b anywhere
remade:
  @ made again in every step: one of A, of the same scene, texture and priority, that is gone. First the same drawing of the sheet
  @ (a letter of a text that slides), then any
  mvn r1, #0            @ passes: -1 only the one after the last found, 0 the same drawing, 1 any
  str r1, [sp, #12]
  ldr r1, [r5, #vHINT]
  b gone
remade_pass:
  ldr r1, [r5, #vA]
gone:
  ldr r12, [sp]
  cmp r1, r12
  beq pass_done
  ldr r12, [r1, #8]
  cmp r12, r3           @ also false if used
  bne gone_on
  ldr r12, [r1, #0x20]
  ldr r2, [r11, #0x20]
  cmp r12, r2
  bne gone_on
  ldr r12, [r1, #0xf4]
  ldr r2, [r11, #0xf4]
  cmp r12, r2
  bne gone_on
  ldr r12, [sp, #12]
  cmp r12, #1
  beq any_drawing
  ldr r12, [r1, #0x40]
  ldr r2, [r11, #0x40]
  cmp r12, r2
  ldreq r12, [r1, #0x44]
  ldreq r2, [r11, #0x44]
  cmpeq r12, r2
  bne gone_on
any_drawing:
  ldr r12, [r1]
  ldr r2, [r1, #4]
  ldr r12, [r12]
  cmp r12, r2
  bne found
gone_on:
  ldr r12, [sp, #12]
  cmp r12, #0
  addge r1, r1, #0x100
  bge gone
pass_done:
  ldr r12, [sp, #12]
  add r12, r12, #1
  str r12, [sp, #12]
  cmp r12, #2
  bne remade_pass
  b copied
found:
  add r2, r1, #0x100
  str r2, [r5, #vHINT]
  ldr r2, [r1, #8]
  orr r2, r2, #0x80000000
  str r2, [r1, #8]
  mov r2, r11
  bl judge
copied:
  add r11, r11, #0x100
  b quad
next_scene:
  add r6, r6, #4
  ldr r0, [sp, #8]
  add r0, r0, #1
  str r0, [sp, #8]
  b scene
scenes_done:
  ldr r0, [r5, #vB]
  sub r0, r11, r0
  lsr r0, r0, #8
  str r0, [r5, #vNB]
  bl cameras
  bl models
  bl fades
  add sp, sp, #16
  pop {r4-r11, pc}

@ r0 quad, r1 last step's record, r2 this step's. Free: r3, r12, s0-s31, lr after saving
judge:
  push {r4-r8, lr}
  add r4, r1, #0x20     @ texture, 0x24 vertices, 0xb4 matrix, 0xf4 priority, 0xf8 colour, 0xfc opacity
  add r5, r2, #0x20
  @ from clear to solid in one step, or back, is a cut: half of it would be a dark picture between two scenes
  vldr s4, cut
  vldr s0, [r1, #0xfc]
  vldr s1, [r2, #0xfc]
  vldr s2, [r1, #0x3c]  @ and the opacity of the first vertex
  vldr s3, [r2, #0x3c]
  vsub.f32 s0, s0, s1
  vsub.f32 s2, s2, s3
  vabs.f32 s0, s0
  vabs.f32 s2, s2
  vcmpe.f32 s0, s4
  vmrs apsr_nzcv, fpscr
  bgt jump
  vcmpe.f32 s2, s4
  vmrs apsr_nzcv, fpscr
  bgt jump
  vldr s0, [r1, #0x30]  @ and its red: a background that is black behind a blind, and lit when the blind is gone
  vldr s1, [r2, #0x30]
  vsub.f32 s0, s0, s1
  vabs.f32 s0, s0
  vcmpe.f32 s0, s4
  vmrs apsr_nzcv, fpscr
  bgt jump
  ldrb r3, [r1, #0xfb]
  ldrb r12, [r2, #0xfb]
  subs r3, r3, r12
  rsbmi r3, r3, #0
  cmp r3, #153
  bgt jump
  @ the drawing: same texture and nearly the same place in it (four vertices)
  mov r8, #0            @ r8 = 1: vertices are averaged
  ldr r3, [r4]
  ldr r12, [r5]
  cmp r3, r12
  bne no_verts
  vldr s4, uvmax
  vldr s6, near_px
  add r6, r1, #0x40
  add r7, r2, #0x40
  ldm r6, {r3, r12}
  ldr lr, [r7]
  cmp r3, lr
  ldreq lr, [r7, #4]
  cmpeq r12, lr
  vldreq s4, quarter    @ the same corner: a panel that opens shows more and more of its drawing
  mov r3, #4
uv:
  vldmia r6, {s0, s1}
  vldmia r7, {s2, s3}
  vsub.f32 s0, s0, s2
  vsub.f32 s1, s1, s3
  vabs.f32 s0, s0
  vabs.f32 s1, s1
  vcmpe.f32 s0, s4
  vmrs apsr_nzcv, fpscr
  bgt no_verts
  vcmpe.f32 s1, s4
  vmrs apsr_nzcv, fpscr
  bgt no_verts
  bl piece
  bgt no_verts
  add r6, r6, #0x24
  add r7, r7, #0x24
  subs r3, r3, #1
  bne uv
  mov r8, #1
no_verts:
  @ how far has it gone? place of the matrix, and of the first vertex if vertices count
  vldr s0, [r2, #0xc0]
  vldr s1, [r2, #0xd0]
  vldr s2, [r1, #0xc0]
  vldr s3, [r1, #0xd0]
  vsub.f32 s0, s0, s2
  vsub.f32 s1, s1, s3
  cmp r8, #0
  beq measured
  vldr s2, [r2, #0x24]
  vldr s3, [r2, #0x28]
  vldr s4, [r1, #0x24]
  vldr s5, [r1, #0x28]
  vsub.f32 s2, s2, s4
  vsub.f32 s3, s3, s5
  vadd.f32 s0, s0, s2
  vadd.f32 s1, s1, s3
measured:
  vldr s2, [r1, #0x10]
  vldr s3, [r1, #0x14]
  @ remember the move; while it stands still half of the last one is kept: some things move every second step
  vldr s5, half
  vcmp.f32 s0, #0
  vmrs apsr_nzcv, fpscr
  vmov.f32 s4, s0
  vmuleq.f32 s4, s2, s5
  vstr s4, [r2, #0x10]
  vcmp.f32 s1, #0
  vmrs apsr_nzcv, fpscr
  vmov.f32 s4, s1
  vmuleq.f32 s4, s3, s5
  vstr s4, [r2, #0x14]
  vldr s4, near_px
  vldr s5, quarter
  vabs.f32 s6, s0
  vcmpe.f32 s6, s4
  vmrs apsr_nzcv, fpscr
  ble x_ok
  vmul.f32 s7, s0, s2   @ a big move: the last one in the same sense, and at least a quarter of it
  vmul.f32 s8, s0, s0
  vmul.f32 s8, s8, s5
  vcmpe.f32 s7, s8
  vmrs apsr_nzcv, fpscr
  blt jump
x_ok:
  vabs.f32 s6, s1
  vcmpe.f32 s6, s4
  vmrs apsr_nzcv, fpscr
  ble y_ok
  vmul.f32 s7, s1, s3
  vmul.f32 s8, s1, s1
  vmul.f32 s8, s8, s5
  vcmpe.f32 s7, s8
  vmrs apsr_nzcv, fpscr
  blt jump
y_ok:
  @ turned or changed size too much for an average of matrices?
  add r6, r1, #0xb4
  add r7, r2, #0xb4
  mov r3, #3
turn:
  vldmia r6!, {s0, s1, s2, s3}
  vldmia r7!, {s4, s5, s6, s7}
  vsub.f32 s0, s0, s4
  vsub.f32 s1, s1, s5
  vldr s8, turnmax
  vabs.f32 s0, s0
  vabs.f32 s1, s1
  vcmpe.f32 s0, s8
  vmrs apsr_nzcv, fpscr
  bgt jump
  vcmpe.f32 s1, s8
  vmrs apsr_nzcv, fpscr
  bgt jump
  subs r3, r3, #1
  bne turn
  orr r1, r1, r8
  str r1, [r2, #0xc]
jump:
  pop {r4-r8, pc}

@ every picture in between: r0 quad, r1 record of A, r2 of B, r8 = 1 vertices too, s31 T, s30 U
apply:
  @ matrix: rows x and y whole; row z as it is (it only orders)
  add r6, r1, #0xb4
  add r7, r2, #0xb4
  add r12, r0, #0x9c
  vldmia r6, {s0-s7}
  vldmia r7, {s8-s15}
  MIX8
  vstmia r12, {s0-s7}
  cmp r8, #0
  beq colour
  add r6, r1, #0x24
  add r7, r2, #0x24
  add r12, r0, #0xc
  mov r3, #4
vert:
  vldmia r6!, {s0-s8}
  vldmia r7!, {s16-s24}
  @ colour by weight of its opacity: what is transparent leaves any colour (black), and half of it would show
  vmov.f32 s9, s30
  vmov.f32 s10, s31
  vcmp.f32 s6, s22
  vmrs apsr_nzcv, fpscr
  beq even
  vmul.f32 s9, s6, s30
  vmul.f32 s10, s22, s31
  vadd.f32 s11, s9, s10
  vdiv.f32 s9, s9, s11
  vdiv.f32 s10, s10, s11
even:
  vmul.f32 s3, s3, s9
  vmul.f32 s4, s4, s9
  vmul.f32 s5, s5, s9
  vmla.f32 s3, s19, s10
  vmla.f32 s4, s20, s10
  vmla.f32 s5, s21, s10
  vmul.f32 s0, s0, s30
  vmul.f32 s1, s1, s30
  vmul.f32 s6, s6, s30
  vmul.f32 s7, s7, s30
  vmul.f32 s8, s8, s30
  vmla.f32 s0, s16, s31
  vmla.f32 s1, s17, s31
  vmla.f32 s6, s22, s31
  vmla.f32 s7, s23, s31
  vmla.f32 s8, s24, s31
  vmov.f32 s2, s18
  vstmia r12!, {s0-s8}
  subs r3, r3, #1
  bne vert
colour:
  ldr r3, [r1, #0xf8]
  ldr r12, [r2, #0xf8]
  cmp r3, r12
  beq plain_colour
  ldr r6, [r5, #vK]
  uhadd8 r7, r3, r12
  cmp r6, #2
  uhadd8lt r7, r7, r3
  uhadd8gt r7, r7, r12
  str r7, [r0, #0xe0]
plain_colour:
  vldr s0, [r1, #0xfc]
  vldr s1, [r2, #0xfc]
  vmul.f32 s0, s0, s30
  vmla.f32 s0, s1, s31
  vstr s0, [r0, #0xe4]
  bx lr

mix_all:
  push {r4-r11, lr}
  vldr s30, [r5, #vU]
  vldr s31, [r5, #vT]
  ldr r4, [r5, #vB]
  ldr r9, [r5, #vNB]
mix_quad:
  subs r9, r9, #1
  blt mix_rest
  ldr r1, [r4, #0xc]
  cmp r1, #0
  beq mix_next
  and r8, r1, #1
  bic r1, r1, #1
  ldr r0, [r4]
  mov r2, r4
  bl apply
mix_next:
  add r4, r4, #0x100
  b mix_quad
mix_rest:
  bl mix_cameras
  bl mix_models
  bl mix_fades
  pop {r4-r11, pc}

quarter: .float 0.25
cut: .float 0.6
half: .float 0.5
near_px: .float 8.0
uvmax: .float 0.015625
turnmax: .float 0.35

restore:
  push {r4-r8, lr}
  ldr r0, [r5, #vB]
  ldr r1, [r5, #vNB]
back:
  subs r1, r1, #1
  blt back_cams
  ldr r2, [r0]
  add r3, r0, #0x24
  add r2, r2, #0xc
  vldmia r3!, {s0-s27}
  vstmia r2!, {s0-s27}
  vldmia r3, {s0-s26}
  vstmia r2, {s0-s26}
  add r0, r0, #0x100
  b back
back_cams:
  ldr r4, =CAMS
  ldr r6, [r4, #4]!
  ldr r8, [r5, #vCAM]
  mov r7, #0
back_cam:
  cmp r6, r4
  cmpne r7, #8
  beq back_fades
  ldr r0, [r8, #0x5c]
  cmp r0, #0
  beq back_next
  mov r0, #0
  str r0, [r8, #0x5c]
  add r1, r8, #0x300
  add r2, r6, #0x14
  vldmia r1, {s0-s21}
  vstmia r2, {s0-s21}
  ldr r1, [r6, #0xc]
  orr r1, r1, #3
  str r1, [r6, #0xc]
back_next:
  ldr r6, [r6]
  add r8, r8, #0x60
  add r7, r7, #1
  b back_cam
back_fades:
  bl back_models
  add r0, r5, #vFADE + 32
  ldr r1, =FADES
  vldmia r0, {s8-s15}
  vstmia r1, {s8-s15}
  pop {r4-r8, pc}

.section .models, "ax"
@ 3D models (list 0x4C9000; +0x20 serial, +0x48 number of bones, +0x4C their matrices, +0x88 its own matrix, +0xB8 the view), all 3x4.
@ copy: serial, entry, bones, matrices of the bones, then its own, the view and those of the bones
models:
  push {r4-r11, lr}
  ldr r0, [r5, #vMA]
  ldr r1, [r5, #vMB]
  str r1, [r5, #vMA]
  str r0, [r5, #vMB]
  ldr r2, [r5, #vMBE]
  str r2, [r5, #vMAE]
  mov r11, r0
  add r9, r0, #0x4000
  ldr r4, =MODELS
  ldr r6, [r4]
model:
  cmp r6, r4
  beq models_done
  ldr r8, [r6, #0x48]
  cmp r8, #64
  movhi r8, #0
  ldr r10, [r6, #0x4c]
  add r0, r8, r8, lsl #1
  add r0, r11, r0, lsl #4
  add r0, r0, #0x70
  cmp r0, r9
  bhi models_done
  ldr r1, [r6, #0x20]
  stm r11, {r1, r6, r8, r10}
  add r0, r6, #0x88
  add r1, r11, #0x10
  mov r2, #2
  bl copy_matrices
  mov r0, r10
  mov r2, r8
  bl copy_matrices
model_next:
  add r0, r8, r8, lsl #1
  add r11, r11, r0, lsl #4
  add r11, r11, #0x70
  ldr r6, [r6]
  b model
models_done:
  str r11, [r5, #vMBE]
  pop {r4-r11, pc}
mix_models:
  push {r4-r11, lr}
  ldr r11, [r5, #vMB]
mix_model:
  ldr r0, [r5, #vMBE]
  cmp r11, r0
  pophs {r4-r11, pc}
  ldr r6, [r11, #4]
  ldr r8, [r11, #8]
  ldr r10, [r11, #0xc]
  @ the same one in the last step
  ldr r12, [r5, #vMA]
  ldr lr, [r5, #vMAE]
model_seek:
  cmp r12, lr
  bhs mix_model_next
  ldm r12, {r0, r1, r2, r3}
  add r2, r2, r2, lsl #1
  add r2, r12, r2, lsl #4
  cmp r1, r6
  ldreq r1, [r6, #0x20]
  cmpeq r0, r1
  ldreq r0, [r12, #8]
  cmpeq r0, r8
  cmpeq r3, r10
  beq model_found
  add r12, r2, #0x70
  b model_seek
model_found:
  @ too far for an average of matrices? sum of differences against sum of values, of the nine numbers that turn; and the place
  add r0, r12, #0x10
  add r1, r11, #0x10
  add r2, r8, #2
  vldr s28, m_turn
  vldr s29, m_far
far:
  vldmia r0!, {s0-s11}
  vldmia r1!, {s12-s23}
  mov r3, #0
  vmov s24, r3
  vmov s25, r3
  FAR
  vmul.f32 s25, s25, s28
  vcmpe.f32 s24, s25
  vmrs apsr_nzcv, fpscr
  bgt mix_model_next
  vcmpe.f32 s26, s29
  vmrs apsr_nzcv, fpscr
  bgt mix_model_next
  subs r2, r2, #1
  bne far
  add r0, r12, #0x10
  add r1, r11, #0x10
  add r2, r6, #0x88
  mov r3, #2
  bl average_matrices
  mov r2, r10
  mov r3, r8
  bl average_matrices
mix_model_next:
  add r0, r8, r8, lsl #1
  add r11, r11, r0, lsl #4
  add r11, r11, #0x70
  b mix_model
m_turn: .float 0.3
m_far: .float 5.0

@ gt = this corner shows another place of the drawing and is over 8 px (s6) away: a character's face that changes, made of pieces of 12 px.
@ (a panel that opens moves its corner 6 or 7 px a step.) Mixed, the piece would leave a hole for one picture.
piece:                  @ r6, r7 u v of the corner in the two records; s0, s1 how much they differ
  vadd.f32 s0, s0, s1
  vcmp.f32 s0, #0
  vmrs apsr_nzcv, fpscr
  bxeq lr
  vldr d0, [r6, #-0x1c]
  vldr d1, [r7, #-0x1c]
  vsub.f32 s0, s0, s2
  vsub.f32 s1, s1, s3
  vabs.f32 s0, s0
  vabs.f32 s1, s1
  vadd.f32 s0, s0, s1
  vcmpe.f32 s0, s6
  vmrs apsr_nzcv, fpscr
  bx lr

copy_matrices:          @ r0 from, r1 to, r2 how many (r0 and r1 advance)
  cmp r2, #0
  bxeq lr
  vldmia r0!, {s0-s11}
  vstmia r1!, {s0-s11}
  subs r2, r2, #1
  b copy_matrices

average_matrices:       @ r0, r1 the two copies, r2 to, r3 how many
  cmp r3, #0
  bxeq lr
  vldmia r0!, {s0-s11}
  vldmia r1!, {s12-s23}
  AVERAGE
  vstmia r2!, {s0-s11}
  subs r3, r3, #1
  b average_matrices

clocks_after:
  add r0, r5, #vCLK
clock_a:
  ldr r1, [r0], #16
  cmp r1, #0
  bxeq lr
  ldr r2, [r1, #0x3c]
  str r2, [r0, #-4]
  b clock_a
clocks_set:             @ r2 = 8 this step's, 12 the one after it
  add r0, r5, #vCLK
clock_s:
  ldr r1, [r0]
  cmp r1, #0
  bxeq lr
  ldr r3, [r0, r2]
  str r3, [r1, #0x3c]
  add r0, r0, #16
  b clock_s

back_models:
  push {r4-r6, lr}
  ldr r4, [r5, #vMB]
  ldr r6, [r5, #vMBE]
back_model:
  cmp r4, r6
  pophs {r4-r6, pc}
  ldr r1, [r4, #4]
  add r1, r1, #0x88
  add r0, r4, #0x10
  mov r2, #2
  bl copy_matrices
  ldr r1, [r4, #0xc]
  ldr r2, [r4, #8]
  bl copy_matrices
  mov r4, r0
  b back_model


.section .cams, "ax"
@ cameras: +0xC .. +0x64 of each; the game computes its matrices again when bits 0 and 1 of +4 are set
@ copies: +0 last step, +0x300 this one, 0x60 each (+0x58 which camera)
cameras:
  push {r4-r8, lr}
  ldr r4, =CAMS
  ldr r6, [r4, #4]!
  ldr r8, [r5, #vCAM]
  mov r7, #8
cam:
  add r1, r8, #0x300
  vldmia r1, {s0-s22}
  vstmia r8, {s0-s22}
  mov r0, #0
  cmp r6, r4
  beq cam_none
  add r2, r6, #0x14     @ camera +0xC (the camera is at +8)
  vldmia r2, {s0-s21}
  vstmia r1, {s0-s21}
  mov r0, r6
  ldr r6, [r6]
cam_none:
  str r0, [r1, #0x58]
  add r8, r8, #0x60
  subs r7, r7, #1
  bne cam
  pop {r4-r8, pc}

mix_cameras:
  push {r4-r8, lr}
  ldr r8, [r5, #vCAM]
  vldr s29, near2
  mov r7, #8
mix_cam:
  add r1, r8, #0x300
  ldr r6, [r1, #0x58]
  ldr r0, [r8, #0x58]
  cmp r6, #0
  cmpne r6, r0
  bne mix_cam_next
  mov r0, #0
  mov r4, #0            @ is there any change?
cam_near:
  add r2, r8, r0
  add r3, r1, r0
  vldr s0, [r2]
  vldr s1, [r3]
  vsub.f32 s2, s0, s1
  vcmp.f32 s2, #0
  vmrs apsr_nzcv, fpscr
  movne r4, #1
  vabs.f32 s2, s2
  vcmpe.f32 s2, s29
  vmrs apsr_nzcv, fpscr
  bgt mix_cam_next
  add r0, r0, #4
  cmp r0, #0x58
  bne cam_near
  cmp r4, #0
  beq mix_cam_next
  mov r0, #0
  add r4, r6, #0x14
cam_mix:
  add r2, r8, r0
  add r3, r1, r0
  vldr s0, [r2]
  vldr s1, [r3]
  vmul.f32 s0, s0, s30
  vmla.f32 s0, s1, s31
  add r2, r4, r0
  vstr s0, [r2]
  add r0, r0, #4
  cmp r0, #0x58
  bne cam_mix
  mov r0, #1
  str r0, [r8, #0x5c]
  ldr r0, [r6, #0xc]
  orr r0, r0, #3
  str r0, [r6, #0xc]
mix_cam_next:
  add r8, r8, #0x60
  subs r7, r7, #1
  bne mix_cam
  pop {r4-r8, pc}
near2: .float 24.0

fades:
  add r0, r5, #vFADE + 32
  vldmia r0, {s0-s7}
  add r1, r5, #vFADE
  vstmia r1, {s0-s7}
  ldr r1, =FADES
  vldmia r1, {s8-s15}
  vstmia r0, {s8-s15}
  bx lr
mix_fades:
  add r0, r5, #vFADE
  ldr r1, =FADES
  vldmia r0, {s0-s15}
  @ the colour of the more opaque of the two: a fade that ends leaves the colour of the next one, and half of it would show
  vcmpe.f32 s3, s11
  vmrs apsr_nzcv, fpscr
  vmovgt.f32 s8, s0
  vmovgt.f32 s9, s1
  vmovgt.f32 s10, s2
  vcmpe.f32 s7, s15
  vmrs apsr_nzcv, fpscr
  vmovgt.f32 s12, s4
  vmovgt.f32 s13, s5
  vmovgt.f32 s14, s6
  vmul.f32 s11, s11, s31
  vmul.f32 s15, s15, s31
  vmla.f32 s11, s3, s30
  vmla.f32 s15, s7, s30
  vstmia r1, {s8-s15}
  bx lr


"""


FAR = "\n".join(f"  vsub.f32 s{i}, s{i}, s{i + 12}\n  vabs.f32 s{i}, s{i}\n  vabs.f32 s{i + 12}, s{i + 12}\n  vadd.f32 s24, s24, s{i}\n"
                f"  vadd.f32 s25, s25, s{i + 12}" for i in (0, 1, 2, 4, 5, 6, 8, 9, 10))
FAR += "\n" + "\n".join(f"  vsub.f32 s{i}, s{i}, s{i + 12}\n  vabs.f32 s{i}, s{i}" for i in (3, 7, 11))
FAR += "\n  vadd.f32 s26, s3, s7\n  vadd.f32 s26, s26, s11"
AVERAGE = "\n".join(f"  vmul.f32 s{i}, s{i}, s30\n  vmla.f32 s{i}, s{i + 12}, s31" for i in range(12))
MIX8 = "\n".join(f"  vmul.f32 s{i}, s{i}, s30\n  vmla.f32 s{i}, s{i + 8}, s31" for i in range(8))


def build(src, sections):
    """{section: bytes}, linked at their places"""
    with tempfile.TemporaryDirectory() as d:
        p = lambda n: os.path.join(d, n)
        with open(p("p.s"), "w") as f:
            f.write(".syntax unified\n.arch armv6k\n.fpu vfpv2\n.arm\n.global _start\n_start:\n" + src)
        cmds = [["as", "-o", p("p.o"), p("p.s")],
                ["ld", "-e", "0", "-o", p("p.elf"), p("p.o")] + [f"--section-start={n}={a:#x}" for n, a in sections.items()]]
        cmds += [["objcopy", "-O", "binary", "-j", n, p("p.elf"), p("o" + n)] for n in sections]
        for c in cmds:
            r = subprocess.run([BIN + c[0]] + c[1:], capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(r.stderr)
        return {n: open(p("o" + n), "rb").read() for n in sections}, symbols(p("p.elf"))


def symbols(elf):
    out = subprocess.run([BIN + "nm", elf], capture_output=True, text=True).stdout.split("\n")
    return {x.split()[2]: int(x.split()[0], 16) for x in out if len(x.split()) == 3}


def patches():
    src = SRC.replace("  FAR\n", FAR + "\n").replace("  AVERAGE\n", AVERAGE + "\n").replace("  MIX8\n", MIX8 + "\n")
    src = "\n".join(x.split("@")[0] if "section" not in x else x for x in src.split("\n"))
    code, sym = build(src, {n: a for n, (a, _) in SECTIONS.items()})
    ps = []
    print({n: f"{len(code[n])} of {end - a}" for n, (a, end) in SECTIONS.items()})
    for n, (a, end) in SECTIONS.items():
        assert a + len(code[n]) <= end, f"{n} too long: {len(code[n])} of {end - a}"
        ps.append((a, None, code[n]))
    bl = lambda a, t: struct.pack("<I", 0xEB000000 | (t - a - 8 >> 2) & 0xFFFFFF)
    nop = struct.pack("<I", 0xE1A00000)
    return ps + [(0x101778, bl(0x101778, 0x104A08), bl(0x101778, sym["frame"])),
                 (0x101784, bl(0x101784, 0x103E54), nop),
                 (0x101790, bl(0x101790, 0x1CBA4C), nop)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--code", help="decompressed code.bin: check the original bytes first")
    a = ap.parse_args()
    ps = patches()
    if a.code:
        code = open(a.code, "rb").read()
        for ad, old, _ in ps:
            assert old is None or code[ad - CODE_BASE:ad - CODE_BASE + len(old)] == old, hex(ad)
        print("original bytes OK")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "wb") as f:
        f.write(b"PATCH" + b"".join((ad - CODE_BASE).to_bytes(3, "big") + struct.pack(">H", len(d)) + d for ad, _, d in ps) + b"EOF")
    print(a.out, [(hex(x), len(d)) for x, _, d in ps])
