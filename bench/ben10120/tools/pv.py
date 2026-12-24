# which fields of a particle (21 words) change by step, and how the place relates to other fields
from exact import *
from collections import Counter,defaultdict
ex=defaultdict(int); al=0; shown=0; chg=Counter(); last={}; callers=Counter(); szs=Counter()
for st,seed in (("n2",1),("n2",5),("b1_0",2),("b1_3",2),("b1_6",3),("b2_8",4),("b2_5",6),("b1_9",7)):
    m=M(1,1,state=st); last={}
    @C.CFUNCTYPE(None,U,C.POINTER(U))
    def cb(pc,r):
        global al,shown
        o=r[0]; d,n=m.r(o+0x14),m.r(o+0x18); callers[hex(r[14])]+=1; szs[n]+=1
        if n==0 or n>400: last.pop(o,None); return
        P=np.array([[m.r(d+0x54*i+4*j) for j in range(21)] for i in range(n)],'u4').view('i4').astype('i8')
        if o in last:
            for a in last[o]:
                # same particle: birth values; match by nearest place
                q=np.abs(P[:,:2]-a[:2]).sum(1); i=int(q.argmin())
                if q[i]>0x20000: continue
                b=P[i]; al+=1
                for j in range(21): chg[j]+=a[j]!=b[j]
                dv=b[:3]-a[:3]
                for f in range(3,19):
                    if (dv[:2]!=0).any() and (np.abs(dv[:2]-b[f:f+2])<=2).all(): ex["new",f]+=1
                    if (dv[:2]!=0).any() and (np.abs(dv[:2]-a[f:f+2])<=2).all(): ex["old",f]+=1
                ex["moved"]+=(dv[:2]!=0).any()
                if shown<4 and (dv[:2]!=0).any(): shown+=1; print([hex(int(x)&0xffffffff) for x in a]);print([hex(int(x)&0xffffffff) for x in b])
        last[o]=P
    exec_on(0x01ffe834); L.wm_cb(cb)
    for q in script(seed,350): m.f(q)
    exec_off()
print(al,dict(ex),dict(chg),callers,szs)
