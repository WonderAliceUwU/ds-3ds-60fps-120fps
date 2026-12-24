import sys;sys.path.insert(0,'tools')
from ds import Emu
import collections
e=Emu('roms/Ultimate Spiderman.nds');R=e.read
e.load_state('games/usm/states/1.dst'); e.run(10,[(0,99,'RIGHT')])
i=0x2293578
C=collections.Counter()
def w(m):
    r=m.regs(); C[hex(r['r15']),hex(r['r14'])]+=1
for a in (R(R(i)+4)+0x28*5+4,R(R(i+0x14)+4)+0x28*5+4): e.on_write(a,w)
for f in range(12):
    e.run(1,[(0,99,'RIGHT')])
    print(f,R(i+0x88),[hex(R(i+j)) for j in (0,0x14,0xa4,0xa8,0xb0,0xd4)],[R(R(R(i+s*0x14)+4)+0x28*5+4,'s32') for s in (0,1)],R(i+0x4c,'s32'),R(i+0x7c,'s32'),dict(C)); C.clear()
