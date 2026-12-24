# pt.py STATE...: particle systems drawn: behaviours (vtable, update, draw), count, stride guess, first particles in 3 steps
from exact import *
from collections import Counter
seen={}
for st,seed in (("n2",1),("b1_0",2),("b1_3",2),("b1_6",3),("b2_5",3),("b2_8",4),("map",1),("title",1)):
    m=M(1,1,state=st); ks=script(seed,300)
    @C.CFUNCTYPE(None,U,C.POINTER(U))
    def cb(pc,r):
        o=r[0]; w=[m.r(o+4*i) for i in range(12)]
        ls=[(m.r(w[2]+8*i)) for i in range(min(w[3],12))]
        key=(tuple(hex(m.r(x)) for x in ([w[0]] if w[0] else []) ),tuple((hex(m.r(x)),hex(m.r(m.r(x)+8)),hex(m.r(m.r(x)+12))) for x in ls))
        e=seen.setdefault(key,[0,0,st,[hex(x) for x in w],None]); e[0]+=1; e[1]=max(e[1],w[6])
        if w[6] and e[4] is None: e[4]=[hex(m.r(w[5]+4*i)) for i in range(24)]; e[3]=[hex(x) for x in w]; e[2]=st
    exec_on(0x01ffe834); L.wm_cb(cb)
    for q in ks: m.f(q)
    exec_off()
for k_,e in seen.items(): print("sys",k_[0],"n",e[0],"max",e[1],e[2],e[3]); [print("   beh",*x) for x in k_[1]]; print("   first",e[4])
