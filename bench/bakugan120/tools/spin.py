import sys
A=sys.argv[:]; sys.argv=['x',A[1],A[2],A[3]]
from cmp import *
import collections
AR=[0]*256
for o,n in {0x10:1,0x12:1,0x13:1,0x14:1,0x16:16,0x17:12,0x18:16,0x19:12,0x1a:9,0x1b:3,0x1c:3,0x20:1,0x21:1,0x22:1,0x23:2,0x24:1,0x25:1,0x26:1,0x27:1,0x28:1,0x29:1,0x2a:1,0x2b:1,0x30:1,0x31:1,0x32:1,0x33:1,0x34:32,0x40:1,0x50:1,0x60:1,0x70:3,0x71:2,0x72:1}.items():AR[o]=n
W=0xC00
def parse(m,p):
    o=p-0x2000000; n=m.r(p); w=m.ram[o+W:o+W+4*n].copy().view('<i4'); nm=m.r(p+4); mk=[(m.r(p+16+8*i),m.r(p+20+8*i)) for i in range(nm)]; out=[]
    for j,(k_,s) in enumerate(mk):
        e=mk[j+1][1] if j+1<nm else n; i=s; ops=[]
        while i<e:
            op=int(w[i])&0xffffffff;i+=1
            if op==0xFE: ops.append((0xFE,w[i:i+2]));i+=2;continue
            while op:
                c=op&255;ops.append((c,w[i:i+AR[c]]));i+=AR[c];op>>=8
        out.append((k_,ops))
    return out
if __name__=="__main__":
    N=int(A[3]); m=M(2,4,A[1],CODES); step=[0]; T=collections.defaultdict(list); last=None
    @C.CFUNCTYPE(None,C.c_uint32,P)
    def cb(pc,r):
        global last
        step[0]+=1
        if step[0]>4 and fld(m,'CUR'):
            s=parse(m,fld(m,'CUR'))
            if last and [a for a,_ in last]==[a for a,_ in s]:
                for (k_,x),(_,y) in zip(last,s):
                    if [c for c,_ in x]!=[c for c,_ in y]: T[hex(k_),'ops'].append((999,step[0])); continue
                    for q,((c,a),(_,b)) in enumerate(zip(x,y)):
                        if c in(0x17,0x19,0x1a):
                            u=np.array(a,float)/4096;v=np.array(b,float)/4096; u=u[:9].reshape(3,3);v=v[:9].reshape(3,3)
                            nu=np.linalg.norm(u,axis=1);nv=np.linalg.norm(v,axis=1)
                            if min(nu.min(),nv.min())<.01: continue
                            cs=np.clip((u*v).sum(1)/nu/nv,-1,1); T[hex(k_),q,hex(c)].append((float(np.degrees(np.arccos(cs)).max()),step[0]))
            last=s
    exec_off(); exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P))
    while step[0]<N: k_,t=inp(step[0]); m.f(k_,t)
    for k_,v in sorted(T.items(),key=lambda x:-max(q[0] for q in x[1]))[:14]:
        a=np.array([q[0] for q in v]); print(k_,len(v),'max %.0f at step %d'%max(v),'p50 %.1f p90 %.1f'%(np.median(a),np.percentile(a,90)),'over 60: %d'%(a>60).sum())
