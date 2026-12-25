@ Pokemon Platinum (US), 120 fps (F = 4 only): more overlay 5 and 25 patches for ovpatch (caves/overlay.s, linked
@ after mapprop.s's table). Built at 0x023DFC00 by notes/build_codes.py, which fills in the blx words.
@ Entries: address, original word, patched word, 1 = only while the flag is set.
    .word 0x021F51F0, 0x60601C40, BLX_FXWAIT, 0         @ effect's wait: blx fxwait (field120.s)
    .word 0x021F6348, 0x1C4069E8, BLX_MATAW_LO, 0       @ exit arrow's blink: blx mataw, two words around
    .word 0x021F634C, 0x280F61E8, BLX_MATAW_HI, 0       @ the unaligned site
    .word 0x02255634, 0x30082102, BLX_PKTICK_LO, 0      @ overlay 25, Poketch sprites' clock: blx pktick
    .word 0x02255638, 0xF6530309, BLX_PKTICK_HI, 0      @ (throttle120.s), two words around the unaligned site
    .word 0x021D13AC, FIELD_WAS, BLX_FIELD, 0           @ drawing of the map, bl 0x021D15F4: blx field_draw (fieldscene.c)
    .word 0, 0, 0, 0
