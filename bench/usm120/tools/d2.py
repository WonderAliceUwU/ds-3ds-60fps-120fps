import sys;sys.path.insert(0,'tools')
from ds import Emu
e=Emu('roms/Ultimate Spiderman.nds'); e.load_state('games/usm/states/1.dst')
import collections
C=collections.Counter()
for a in (0x213b1c0,0x213cf4c,0x2145c24,0x21b3794,0x21db0ec,0x21dd5b4,0x21ece00,0x21f92bc,0x21ff724,0x2243128,0x22934fc,0x22d9348,0x230754c,0x23ffc3c):
    def f(em,a=a):
        r=em.regs(); C[a,hex(r['r15']),hex(r['r14'])]+=1
    e.on_write(a,f)
e.run(60)
for k,v in sorted(C.items()): print(hex(k[0]),*k[1:],v)
import struct
def snap(): return struct.unpack('<%dI'%0x100000, bytes(e.mem.unsigned[0x2000000:0x2400000]))
s=[]
e.run(10,[(0,99,'RIGHT')]);
for i in range(4): s.append(snap()); e.run(8,[(0,99,'RIGHT')])
sg=lambda x:(x+2**31)%2**32-2**31
for i in range(len(s[0])):
    d=[sg((s[k+1][i]-s[k][i])%2**32) for k in range(3)]
    if d[0] and all(abs(x)>64 for x in d) and max(d)-min(d)<=abs(d[0])//8 and abs(sg(s[0][i]))<2**28: print(hex(0x2000000+4*i),sg(s[0][i]),d)
