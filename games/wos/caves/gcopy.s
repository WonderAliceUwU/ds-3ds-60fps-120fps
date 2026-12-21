@ Spider-Man: Web of Shadows (USA): fixed copy of the global step counter G. Base 0x02370A20.
@ G is a field of a heap object (+0x18 of the object at [0x02145C5C]). It is at 0x02296248 when the
@ game was loaded once after boot, and at 0x02296208 after quitting to the main menu and loading
@ again: every cave that read the fixed address then saw G stalled, and the game ran at 30 steps a
@ second with the divided speeds (slow motion). The step that increments G now also stores it at
@ GCOPY (0x0237069C, see notes/build_codes.py), which all the caves read.
@ Site 0x020D2F74 (str r0,[r4,#0x18], last instruction before the epilogue, r1 is free).
g_copy:
    str   r0, [r4, #0x18]
    ldr   r1, 1f
    str   r0, [r1]
    bx    lr
1:  .word GCOPY
