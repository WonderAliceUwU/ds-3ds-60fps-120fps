@ Sonic Chronicles (USA): video player, wait for the card before reading the size of the next packet (ARM code).
@ The game's own bug: 0x020C7B80 reads the size at the end of the packet that is still loading, and only then
@ (0x020C7BA8) waits for the load. With the DS's ARM9 the load is nearly always over by then; with a faster one
@ the size is rubbish, the next read runs over the heap and the game hangs (first tutorial video, ARM9 x2 or more).
@ hook 0x020C7B44: ldr r0,[r5,#0xf8] -> bl WAIT.   r5 = player, [r5] = its file, +0x14 of the file's table = wait
WAIT:
    push {r4, lr}
    ldr r0, [r5]
    ldr r1, [r0]
    ldr r1, [r1, #0x14]
    blx r1
    ldr r0, [r5, #0xf8]
    pop {r4, pc}
