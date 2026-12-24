import sys; from wm import *; from collections import Counter
c=Counter()
for st in sys.argv[1:]:
    m=M(1,2,st); m.f(0,n=4); 
    m.events(); mem_on(0x04000400,0x04000600,1)
    m.f("RIGHT",n=2)
    ev=m.events(); mem_off(); c=Counter((hex(e['pc']),hex(e['lr'])) for e in ev if e['addr']<0x4000440)
    d=Counter((hex(e['pc']),hex(e['lr']),hex(e['addr'])) for e in ev if e['addr']>=0x4000440)
    print(st); 
    for q,n in sorted(c.items()): print("  F",q,n)
    for q,n in sorted(d.items()): print("  R",q,n)
