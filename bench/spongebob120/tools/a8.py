from wm import *
import sys
for st in ("town","t1","lang"):
    m=M(1,2,st,"heap.txt"); m.f(0,n=4); r=m.ram.view('<u4')
    os_=[int(x[5].split('obj ')[1][:7],16) for x in __import__('lst').listeners(m,0x14) if '20c2a6c' in x[5]]
    q=[x[0] for x in __import__('lst').listeners(m,0x14) if x[2]==0x20bf114][0]
    for o in os_+[q]:
        print(st,hex(o),[hex(0x2000000+4*i) for i in np.where(r==o)[0]])
        if o!=q:
            print([hex(m.r(o+4*i)) for i in range(0,10)]); 
            for b in range(4): print('  bg',b,[hex(m.r(o+0x28+0x28*b+4*i)) for i in range(10)])
    seen={}
    prev=None
    for f in range(40):
        m.f("LEFT")
        cur=tuple(tuple(m.r(o+4*i) for i in range(0,0x32)) for o in os_)
        if prev:
            for k in range(2):
                for i in range(0x32):
                    if cur[k][i]!=prev[k][i]: seen.setdefault((k,hex(i*4)),[]).append(cur[k][i])
        prev=cur
    for k_,v in seen.items(): print(' chg',k_,[hex(x) for x in v[:12]])
