import sys;sys.path.insert(0,'tools')
from ds import Emu
import struct
e=Emu('roms/Ultimate Spiderman.nds');R=e.read
e.load_state('games/usm/states/1.dst')
i=0x2293578
for f in range(4):
    e.run(1,[(0,9,'RIGHT')]); idx=R(i+0x88);
    for s in (0,1):
        p=R(i+s*0x14); q=R(p+4)
        print(f,idx,s,[R(p+4*j) for j in(0,2,4)],end=' ')
        for k in (0,1,5,20): print([R(q+0x28*k+4*j,'s32') for j in range(10)],[R(R(p+0xc)+16*k+4*j,'s32') for j in range(4)],end=' ')
        print([R(R(p+0x14)+16*5+4*j,'s32') for j in range(4)])
