import sys;sys.path.insert(0,'tools')
from ds import Emu
import collections
e=Emu('roms/Ultimate Spiderman.nds');R=e.read
e.load_state('games/usm/states/1.dst'); e.run(10,[(0,99,'RIGHT')])
i=0x2293578; m=R(i+0xcc); n=R(m+0x38); lst=m+R(m+0x3c)
print(hex(m),n,[hex(R(m+4*j)) for j in range(0x18)])
for b in (0,5):
    p=m+R(lst+4*b); print(b,hex(p),[hex(R(p+4*j)) for j in range(6)])
C=collections.Counter()
def w(mm):
    r=mm.regs(); C[e.frame,hex(r['r15']),hex(r['r14'])]+=1
p=m+R(lst+4*5); t=p+R(p+4); print(hex(t))
e.on_write(t,w); e.on_write(R(i+0xd4),w)
vals=[]
for f in range(12):
    e.run(1,[(0,99,'RIGHT')]); vals.append(([R(t+4*j,'s32') for j in range(12)]))
for v in vals: print(v)
for k,v in C.items(): print(k,v)
print([hex(R(R(i+0xd4)+4*j)) for j in range(12)])
