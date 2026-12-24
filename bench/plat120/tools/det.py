"""where a menu touches the sprites by itself (THEIRS set by the new codes), and what the old codes show there"""
from lk import *; import random
lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}; T=lab["THEIRS"]
def rk(st,seed,secs):
    r=random.Random(seed*131+sum(map(ord,st))); t=.3; k=[]
    while t<secs-1:
        k.append("%.2f:%s:.1"%(t,r.choice(["A","A","A","B","B","X","UP","DOWN","LEFT","RIGHT","SELECT"]))); t+=r.choice([.4,.7,1.1])
    return " ".join(k)
if __name__=="__main__":
    J=[("badges8",open("tour.keys").read().strip(),30)]+[(st,rk(st,sd,20),20) for st in ("party","bag","card","dex","opt","summ","badges8","twinleaf","bm0") for sd in (1,2)]
    for st,ks,secs in J:
        g=keyfn(ks); m=M(2,4,st,S+"/c.txt"); w=[]; last=0
        while m.t<secs:
            m.f(*g(m.t)); v=m.r(T)&0xffff
            if v and not last: w.append((round(m.t,2),"up" if v==1 else "low" if v==256 else "both"))
            last=v
        print(st,ks[:40],len(w),w[:12],flush=True)
