from wm import *
import sys
from collections import Counter
for st,ks in (("town",["RIGHT","UP","A+UP","LEFT","B","DOWN","R","L"]),("room",["RIGHT","UP","A+UP","LEFT"]),("t1",["_"]),("lang",["RIGHT","_"])):
    m=M(1,2,st,"heap.txt"); m.f(0,n=4); q=m.r(0x2173574)
    exec_on(0x20b6078,0x20b60b0,0x20be4b8); c=Counter(); n=0; D=Counter()
    for kk in ks:
        for i in range(60):
            m.f("" if kk=="_" else kk)
            s=Counter()
            for e in m.events():
                if e['pc']==0x20be4b8: 
                    a=m.r(q+0xbc+int(e['r0'])); D[(hex(m.r(q+0xc0+int(e['r0']))),m.r(q+0xc4+int(e['r0'])))]+=1
                else: s[hex(e['pc'])]+=1
            if s: c[tuple(sorted(s.items()))]+=1
    print(st,'tex/pal uploads:',dict(c)); print('   queue:',D.most_common(14)); exec_off()
