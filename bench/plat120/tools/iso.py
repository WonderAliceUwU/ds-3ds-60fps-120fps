"""iso.py state seeds...: with and without `whose`: any visible difference?"""
from det import *
st=sys.argv[1]
for sd in map(int,sys.argv[2:]):
    ks=rk(st,sd,24); r=[]
    for c in ("/nowho.txt","/new.txt"):
        g=keyfn(ks); m=M(2,4,st,S+c); q=[]
        while m.t<24: m.f(*g(m.t)); q.append(m.scr())
        r.append(q)
    d=[(round(i/120,2),int((a[0]!=b[0]).sum()),int((a[1]!=b[1]).sum())) for i,(a,b) in enumerate(zip(*r)) if (a!=b).any()]
    print(st,sd,"pictures that differ",len(d),d[:3],d[-1:],flush=True)
    if d:
        k=max(range(len(r[0])),key=lambda i:int((r[0][i]!=r[1][i]).sum())); sheet([r[0][k],r[1][k]],"o/iso_%s%d.png"%(st,sd),2)
