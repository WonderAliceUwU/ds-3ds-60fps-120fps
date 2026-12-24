import sys
sys.argv=['x','h_t2','slow','60']
from cmp import *
LO,HI=0x028EDC0,0x0297764
o=run('heap.txt',1,2)[0]; b=run(CODES,2,4)[0]
last=None
for i in range(len(o)):
    d=np.nonzero(o[i].view('<u4')!=b[i].view('<u4'))[0]*4; inb=((d>=LO)&(d<HI)).sum(); rest=[hex(0x2000000+int(x)) for x in d if not(LO<=x<HI) and int(x) not in (0x20ab4,0x21128,0x211b8,0x21224,0x21350,0x253a4,0x2683c,0x29174)]
    if i%4==0 or i in(18,19,30,31): print(i,'in buffer',int(inb),'outside',len(rest),rest[:8])
# is the buffer's data the same, only later?
for i in (19,25): 
    x=b[i][LO:HI]; print('codes step',i,'equals original at',[j for j in range(len(o)) if (o[j][LO:HI]==x).all()])
