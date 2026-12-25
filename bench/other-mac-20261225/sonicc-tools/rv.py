import re,sys,struct,os,numpy as np
S=os.environ['S']; sys.path.insert(0,S); f=sys.argv[1]; sys.argv=['x',f,'0']; import jn; d=jn.d
from collections import Counter
C=Counter();W=Counter();big={2:Counter(),4:Counter()};ex=[]
def rot(r,o3,o5,i):
    if i&0x8000:
        s,a,b=struct.unpack_from('<Hhh',d,r+o3+(i&0x7fff)*6); a/=4096;b/=4096; k=s&15; m=np.zeros((3,3)); R,Cc=divmod(k,3)
        if k>8: return None
        c=-b if s&0x20 else b; e=-a if s&0x40 else a; q=[x for x in range(3) if x!=R]; p=[x for x in range(3) if x!=Cc]
        m[R,Cc]=-1 if s&0x10 else 1; m[q[0],p[0]]=a;m[q[0],p[1]]=b;m[q[1],p[0]]=c;m[q[1],p[1]]=e; return m[0],m[1]
    v=struct.unpack_from('<5h',d,r+o5+i*10); l=0;c=[]
    for x in(v[4],*v[:4]): l=(l<<3|(x&7))&0xffff; c.append((x>>3)/4096*1)
    l&=0x1fff; l=l-0x2000 if l&0x1000 else l
    return np.array(c[1:4]),np.array([c[4],c[0],l/4096])
for m in re.finditer(b'J\0AC',d):
    r=m.start()
    try: nf,o=jn.res(r); o3,o5=struct.unpack_from('<II',d,r+12)
    except Exception: continue
    for n,(t,T) in o.items():
        for k,v in T.items():
            if k=='rot':
                i,of=v[1],v[2]; st=[1,2,4,4][i>>30]; li=(i>>16)&0x1fff; P=[]
                try:
                    for q in (range(nf) if st==1 else range(li//st)): P.append(rot(r,o3,o5,struct.unpack_from('<H',d,r+of+2*q)[0]))
                except struct.error: C['bad']+=1; continue
                if any(p is None for p in P): C['bad']+=1; continue
                for q,(a,b) in enumerate(zip(P,P[1:])):
                    c=min(a[0]@b[0],a[1]@b[1]); C[(st,round(np.floor(c*4)/4,2))]+=1
                    if c<-.5: ex.append((round(float(c),2),hex(r),nf,n,q))
            elif k[0]=='t' and v[1]>1:
                x=v[0][::v[1]]
                for a,b in zip(x,x[1:]): big[v[1]][min(int(abs(a-b)//16)*16,160)]+=1
print('rotation: row dot between neighbour samples',sorted(C.items(),key=str)); print(len(ex),len({e[1] for e in ex}),sorted(ex)[:12]); print('step tracks: size of move between samples',{k:sorted(v.items()) for k,v in big.items()})
