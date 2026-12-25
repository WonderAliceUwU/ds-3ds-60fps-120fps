"""events: a state saved in the original just before its busiest second in an event, then 4 s with A: rates, evenness, end, flashes"""
from go import *; import re
i0,n=int(sys.argv[1]),int(sys.argv[2]); T_=[("odd place",2,5.9),("surf",1,2.4),("climb",2,6.9),("sand",2,8.7),("ledge",1,6.1),("slides",1,8.7),("fog",1,8.7),("odd5",2,8.1),("water gym",1,5.9),("door",1,3.4),("house",1,2.9),("canalave",2,7.1),("r206",1,6.4),("surf",2,7.7),("trainer",0,1.9)]
txt=open("evs.all").read().splitlines()
def flashes(R):
    G=[(r[3][0]>>8&255).astype("i2") for r in R]; n=0
    for i in range(1,len(G)-1):
        a=(abs(G[i]-G[i-1])>24).sum(); b=(abs(G[i]-G[i+1])>24).sum()
        if min(a,b)>150 and (abs(G[i-1]-G[i+1])>24).sum()<min(a,b)*.4: n+=1
    return n
for j,(st,seed,at) in enumerate(T_):
    if j%n!=i0: continue
    ks="0.2:LEFT:2" if st=="trainer" else [l.split("|")[1].strip() for l in txt if l.startswith(f"{st} {seed} in")][0]; g=keyfn(ks)
    m=M(1,4,st); m.f(n=4); t0=m.t
    while m.t-t0<at: m.f(*g(m.t-t0))
    nm=f"ev_{st}_{seed}".replace(" ","-"); m.save(nm); r=[]; k2="0.6:A:.1 1.6:A:.1 2.6:A:.1"
    for cf,c in (((1,4),None),((2,4),S+"/c0.txt"),((2,4),CODES)):
        R,PG,m=run(cf,nm,k2,4,c); w=15*cf[0]; d=[int((a[3][0]!=b[3][0]).any()) for a,b in zip(R,R[1:])]
        r.append((sum(d),4*max(sum(d[q:q+w]) for q in range(len(d)-w)),uneven(PG,3-cf[0]),R[-1][1][:3],R[-1][3],flashes(R),m.r(lab["D"]+48) if c else 0,np.mean([x[4] for x in R])))
    print(nm,"different",[x[0] for x in r],"busiest",[x[1] for x in r],"uneven",[x[2] for x in r],"same place",r[0][3]==r[2][3],"last picture px",int((r[0][4]!=r[2][4]).sum()),"flashes",[x[5] for x in r],"late",r[2][6],"in event %.0f%%"%(100*r[0][7]),flush=True)
