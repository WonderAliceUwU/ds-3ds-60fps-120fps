import sys; from wm import *; from collections import Counter
# timeline of a step: events and GX writes. args state arm9
m=M(1,int(sys.argv[2]),sys.argv[1]); m.f(0,n=10)
exec_on(0x2000840,0x200084c,0x2000834,0x20b57f8,0x20b5868,0x20b5888)
mem_on(0x04000400,0x04000600,1); mem_on(0x040000B0,0x040000E0,1); mem_on(0x05000000,0x05000800,1); mem_on(0x06000000,0x07000800,1)
L=[];t=0;pv=0
for i in range(5):
    m.f("LEFT"); 
    for e in m.events(): L.append((i,e))
print(len(L)); last=None
c=Counter()
for i,e in L:
    if e['pc'] in(0x2000840,0x200084c,0x2000834,0x20b57f8,0x20b5868,0x20b5888) and e['addr']==0: print(i,e['line'],hex(e['pc']))
    else: c[(hex(e['pc']),hex(int(e['addr'])&~0x3f if e['addr']<0x5000000 else int(e['addr'])&~0xffff),int(e['kind']))]+=1
for q,n in c.most_common(45): print(q,n)
