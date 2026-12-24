from cmp import *
import sys,collections
z=sys.argv[1]; N=int(sys.argv[2]); m=M(0,4,state=z,codes=C); r=random.Random(5); D_=0x023B2600
exec_on(AT);L.wm_cb(C_.cast(snap,C_.c_void_p));HIT[1]=0
ARG=[0]*16+[1,0,1,1,1,0,16,12,16,12,9,3,3,0,0,0]+[1,1,1,2,1,1,1,1,1,1,1,1,0,0,0,0]+[1,1,1,1,32]+[0]*11+[1]+[0]*15+[1]+[0]*15+[1]+[0]*15+[3,2,1]
def cmds(s):
    n=m.r(s+4);W=m.r(s);b=s+0x1400; a=np.array(m.ram[b-0x2000000:b-0x2000000+4*W].view("<i4")).tolist()
    P=[(m.r(s+16+8*i),m.r(s+20+8*i)) for i in range(n)]+[(0,W)]
    o=[]
    for (k_,p),(_,e) in zip(P,P[1:]):
        q=[];i=p
        while i<e:
            w=a[i]&0xffffffff;i+=1
            if w==0xFE: q.append((0xFE,a[i]));i+=2;continue
            for j in range(4):
                c=w>>8*j&255
                if c: g=ARG[c] if c<0x73 else 0; q.append((c,)+tuple(a[i:i+g])); i+=g
        o.append((k_,q))
    return o
J=[]; p=None
for i in range(N):
    if i%20==0:key=rk(r,0)
    h=HIT[0]
    while HIT[0]==h: m.f(key,touch=TT())
    L.wm_evclr()
    if not m.r(D_+8): p=None; continue
    try: c=cmds(m.r(D_+4*13))
    except IndexError: p=None; continue
    if p and m.r(D_+28) and [x[0] for x in c]==[x[0] for x in p]:
        for (k_,q),(_,q0) in zip(c,p):
            for x,y in zip(q,q0):
                if x[0]!=y[0]: break
                if x[0] in(0x17,0x19,0x1c,0x16): 
                    d=max(abs(u-v) for u,v in zip(x[-3:],y[-3:])); J.append((d,i,hex(k_),hex(x[0])))
    p=c
J.sort(reverse=True); a=np.array([x[0] for x in J] or [0])
print(z,len(a),"p99 %d p99.9 %d"%(np.percentile(a,99),np.percentile(a,99.9)),"top",J[:9:1])
