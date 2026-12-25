@ Pokemon SoulSilver (US), 60 fps: more overlay 1 patches for ovpatch (caves/overlay.s links here, same
@ entry format: address, original word, patched word, 1 = only while the gate flag is set).
@ Assemble:  tools/asm.py asm 023DFC80 -f games/soulsilver120/caves/fxtable.s
@ Emote field effect ("!", "?" over a character, ov1 update 0x02200614, data r4 = effect + 0x30): a bounce
@ (y +0x1C += velocity +0x28, velocity -= 0x2000 per step, from 0x6000, ends when y is exactly 0: 7
@ steps), then a wait of 30 steps (+4). The field effect task runs every step at 120, so: velocity 0x1B00,
@ decrement 0x200 (y is 0 again after 28 steps, nearly the same peak), wait 120.
fxtable:
    .word 0x022005C4, 0x200660E0, 0x201B60E0, 1   @ movs r0,#6 -> #0x1B (initial velocity)
    .word 0x022005C8, 0x62A00300, 0x62A00200, 1   @ lsls r0,r0,#12 -> #8
    .word 0x02200668, 0x2002D005, 0x2002D005, 1   @ movs r0,#2 (velocity decrement)
    .word 0x0220066C, 0x03006AA1, 0x02006AA1, 1   @ lsls r0,r0,#12 -> #8
    .word 0x02200688, 0xDB06281E, 0xDB062878, 1   @ cmp r0,#30 -> #120 (wait)
    .word 0x021E6020, 0xF0001C28, FIELD_LO, 0     @ drawing of the map, bl 0x021E6220 at 0x021E6022: blx field_draw
    .word 0x021E6024, 0xBD38F8FD, FIELD_HI, 0     @ (caves/fieldscene.c), two words around the unaligned site
    .word 0, 0, 0, 0
