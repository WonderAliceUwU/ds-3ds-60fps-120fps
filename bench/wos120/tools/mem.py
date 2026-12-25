"""mem.py state seed n : does anything but our own code write in the block (0x02112000-0x021193B4)? and is the stack of the block intact"""
from lib import *
import sys,random
R=random.Random(int(sys.argv[2])); m=M(0,4,sys.argv[1],C_); m.f(0,None,4); mem_on(int(sys.argv[4],16),int(sys.argv[5],16),1); bad=collections.Counter(); own=0
K=['A','B','X','Y','LEFT','RIGHT','UP','DOWN','L','R','START']; q=0;t=None; code=bytes(m.ram[0x112000:0x113800].tobytes())
for i in range(int(sys.argv[3])):
    if i%8==0: q=k(R.choice(K)) if R.random()<.7 else 0; t=(R.randrange(10,246),R.randrange(10,186)) if R.random()<.3 else None
    m.f(q,t)
    for x in m.events():
        if 0x02112000<=x['pc']<0x02113800: own+=1
        else: bad[(hex(x['pc']),hex(x['addr']))]+=1
print(sys.argv[1],'own writes',own,'others',bad.most_common(5),'code intact',bytes(m.ram[0x112000:0x113800].tobytes())==code)
