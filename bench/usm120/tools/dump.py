import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds'); e.load_state('games/usm/states/1.dst')
open('out/usm/itcm.bin','wb').write(bytes(e.mem.unsigned[0x1ff8000:0x2000000]))
open('out/usm/ram.bin','wb').write(bytes(e.mem.unsigned[0x2000000:0x2400000]))
open('out/usm/dtcm.bin','wb').write(bytes(e.mem.unsigned[0x23c0000:0x23c4000]))
