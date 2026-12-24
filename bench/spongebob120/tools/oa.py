import sys; a=sys.argv; at=int(a[3]); eng=int(a[4]); sys.argv=a[:3]+[str(at+3)]; src=open("mk.py").read().split("sm=lambda")[0]; exec(src)
m=M(2,4,st,C); f0=m.f; ims=[]; on=[0]
def show():
    o=m.oam.view("<u2").reshape(2,128,4)[eng]; L=[]
    for i,q in enumerate(o):
        if (q[0]&0x300)==0x200: continue
        L.append((i,int(q[1]&511),int(q[0]&255),int(q[0]>>8),int(q[1]>>9),hex(q[2])))
    return L
last=[]
def f(*x):
    f0(*x)
    if on[0]:
        n=show(); print("tick",m.r(0x23C4004),[y for y in n if y not in last][:14],"GONE",[y for y in last if y not in n and y[0] not in [z[0] for z in n]][:8]); last[:]=n; ims.append(m.scr())
m.f=f
for s,pp,ro in run(m,K,1):
    if s==at+2: break
    on[0]=s>=at-1
sheet(ims,"o/oa.png",8)
