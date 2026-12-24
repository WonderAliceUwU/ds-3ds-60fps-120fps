"""old codes and new ones: the same pictures at the same refresh?"""
from lk import *
for st,ks,secs in (("bi0","",12),("bm0","0.5:A:.1 1.5:A:.1 2.5:A:.1",12),("bi3","",5),("title2","",6),("op0","",6),("op1","",6),("op2","",6),("op3","",6),("op4","",6),("bag","0.5:RIGHT:.1 1.5:DOWN:1",5),("card","0.5:A:.1",3),("dex","0.5:DOWN:1.5 3:A:.1",5),("opt","0.5:DOWN:.1",2),("twinleaf","0:UP:1 1.2:LEFT+B:1 2.4:DOWN+B:1.5",5),("jubilife2","0:LEFT+B:2 2.2:DOWN+B:2",5),("trainer","0.2:LEFT:2",12),("badges8","0.2:DOWN+B:1 1.5:X:.1 2.5:B:.1 3:LEFT:1",5)):
    r=[]
    for c in ("/be8.txt","/c.txt"):
        g=keyfn(ks); m=M(2,4,st,S+c); q=[]
        while m.t<secs: m.f(*g(m.t)); q.append(m.scr())
        r.append(q)
    print(st,"refreshes",len(r[0]),"that differ",sum((a!=b).any() for a,b in zip(*r)),flush=True)
