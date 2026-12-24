"""fd.py state seed step: frames around a step of mk.py: which picture of the step, camera of each buffer, skips; strip"""
import sys, random; src=open("mk.py").read().split("sm=lambda")[0]
at=int(sys.argv[3]); sys.argv[3]="900"; exec(src)
def qq(p):
    q=p.r(0x2173574); n=p.r(q+0x18BC); return [(hex(p.r(q+0xBC+i*12+4)),p.r(q+0xBC+i*12+8)) for i in range(min(n,20))]
def cam(m):
    out=[]
    for b in range(2):
        w=m.ram[0x3C3658-0+b*0:][:0]
    return out
o=M(1,4,st,"heap.txt"); p=M(2,4,st,C); ims=[]
B0=0
oo=[]
for s,po,ro in run(o,K[:at+4],0):
    if s>=at-3: oo.append(po[0])
last=None
g=lambda i:K[min(max(i,0),len(K)-1)]
lim=lambda:int(p.ram[LIM:LIM+4].view("<u4")[0]); s=0;prev=lim();first=True;j=0
while s<at+3:
    p.f(*g(s-1 if first else s)); l=lim(); a=p.scr(); first=l!=prev
    if s>=at-3:
        q=p.ram[D:D+72].view("<u4"); c=[p.ram[B0+16+4+x*47228 if 0 else 0:][:4] for x in (0,)]; B0=0
        print("step",s,"frame",j,"tick",q[1],"cur",q[4],"valid",q[5],"cost",q[8],"used",q[9],"skipped",q[13],"shown",q[14],"start",q[3],"lim",l,"per",int(p.ram[0x171164]),"cnt",p.r(p.r(0x2170F14)+0x14),"q",qq(p),"px from last",int((a[0]!=last[0]).sum()) if last is not None else "")
        ims.append(a)
    last=a; j+=1
    if first: s+=1; prev=l; j=0
sheet(ims,"o/fd.png",8); sheet(oo,"o/fdo.png",8)
sm=lambda a:np.stack([(a>>s&255).reshape(2,48,4,64,4).mean((2,4)) for s in(16,8,0)],-1)
S=[sm(a)[0] for a in ims]
print("d1",[round(float(np.abs(a-b).mean()),1) for a,b in zip(S,S[1:])]); print("d2",[round(float(np.abs(a-b).mean()),1) for a,b in zip(S,S[2:])])
SO=[sm(a)[0] for a in oo]; print("orig d1",[round(float(np.abs(a-b).mean()),1) for a,b in zip(SO,SO[1:])],"d2",[round(float(np.abs(a-b).mean()),1) for a,b in zip(SO,SO[2:])])
