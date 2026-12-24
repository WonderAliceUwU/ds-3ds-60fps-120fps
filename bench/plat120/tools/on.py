"""old codes against new ones, picture by picture, and both against the original where they differ"""
from det import *
J=[("badges8",open("tour.keys").read().strip(),32)]+[(st,rk(st,sd,20),20) for st,sd in (("party",1),("party",2),("bag",1),("card",2),("dex",1),("opt",1),("badges8",1),("twinleaf",2))]
best=None
for st,ks,secs in J:
    r=[]
    for cf,c in (((2,4),"/be8.txt"),((2,4),"/c.txt"),((1,4),None)):
        g=keyfn(ks); m=M(*cf,st,S+c if c else None); q=[]
        while m.t<secs: m.f(*g(m.t)); q.append((m.t,m.scr()))
        r.append(q)
    a,b,o=r; ot=np.array([x[0] for x in o]); out=[]
    for i in range(len(a)):
        d=int((a[i][1]!=b[i][1]).sum())
        if d:
            near=[o[j][1] for j in np.nonzero((ot>a[i][0]-.12)&(ot<a[i][0]+.12))[0]]
            out.append((round(a[i][0],2),d,min(int((a[i][1]!=x).sum()) for x in near),min(int((b[i][1]!=x).sum()) for x in near)))
            if best is None or d>best[0]: best=(d,st,a[i][1],b[i][1],min(near,key=lambda x:int((x!=b[i][1]).sum())))
    print(st,"pictures old!=new",len(out),"(t, pixels, old-original, new-original)",out[:4],out[-2:],"| old farther",sum(x[2]>x[3] for x in out),"new farther",sum(x[3]>x[2] for x in out),flush=True)
if best: print(best[:2]); sheet(list(best[2:]),"o/on.png",3)
