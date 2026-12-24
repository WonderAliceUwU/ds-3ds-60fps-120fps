# mid.py STATE STEPS SEED [KEYS]: every picture against the middle of its neighbours: 2D scrolls, sprites, polygons (1/16 px)
from exact import *
import collections
def snapshot(m):
    a=np.zeros(43,'i4'); L.wm_regs2d(m.p,a.ctypes.data); b=np.zeros((2048,5),'i4'); n=L.wm_polys(m.p,b.ctypes.data,2048)
    return a.copy(),m.oam.copy(),b[:n].copy()
def sprites(o):
    r=[]
    for e in (0,1):
        w=o[e*1024:(e+1)*1024].view('<u2').reshape(128,4)
        for i in range(128):
            a0,a1,a2=int(w[i][0]),int(w[i][1]),int(w[i][2])
            if (a0>>8&3)==2: continue
            x=a1&511; x-=512 if x>=400 else 0; y=a0&255; y-=256 if y>=192 else 0
            r.append((e,a2,a0>>8,a1>>9&~7&0x7f if not a0&256 else a1>>14,x,y))
    return r
def match(A,B,C_):
    """A,C_ = neighbours, B = middle: lists of (key,x,y); returns errors and unmatched"""
    dA=collections.defaultdict(list);dC=collections.defaultdict(list)
    for q in A:dA[q[0]].append(q[1:])
    for q in C_:dC[q[0]].append(q[1:])
    er=[];un=0;c=collections.Counter(); nB=collections.Counter(q[0] for q in B)
    for q in B:
        i=c[q[0]]; c[q[0]]+=1
        if len(dA[q[0]])==len(dC[q[0]])==nB[q[0]] and len(dA[q[0]])>i and len(dC[q[0]])>i:
            a=dA[q[0]][i];z=dC[q[0]][i]
            er.append((q[1]-(a[0]+z[0])/2,q[2]-(a[1]+z[1])/2,z[0]-a[0],z[1]-a[1],q[1],q[2],q[0]))
        else: un+=1
    return er,un
if __name__=="__main__":
    st,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); keys=script(seed,n) if len(sys.argv)<5 else [k(sys.argv[4])]*n
    m=M(2,4,state=st,codes=CO); m.f(keys[0],n=8); H=[]
    for i in range(2*n):
        m.f(keys[i//2]); H.append(snapshot(m)+(m.r(0x23c4408),))
    # phase: the pictures whose scroll is half: decide by which parity gives smaller error
    P_=[[( (int(p[0]),int(p[1]),int(p[2])),p[3]/16,p[4]/16) for p in h[2]] for h in H]
    S_=[[((s[0],s[1],s[2],s[3]),s[4],s[5]) for s in sprites(h[1])] for h in H]
    for par in (0,1):
        for nm,X in (("polys",P_),("sprites",S_)):
            E=[];un=tot=0;still=0
            for i in range(1+par,2*n-1,2):
                e,u=match(X[i-1],X[i],X[i+1]); un+=u; tot+=len(X[i]); E+=[(i,)+q for q in e if abs(q[2])<48 and abs(q[3])<48]
            mv=[q for q in E if abs(q[3])+abs(q[4])>0]
            ab=np.array([max(abs(q[1]),abs(q[2])) for q in mv]) if mv else np.zeros(1)
            print("parity",par,nm,"total",tot,"unmatched",un,"moving",len(mv),"err mean %.2f p50 %.2f p95 %.2f p99 %.2f max %.1f"%(ab.mean(),*np.percentile(ab,[50,95,99]),ab.max()), "still but moved",sum(1 for q in E if q[3]==q[4]==0 and (q[1] or q[2])))
        R=np.array([h[0] for h in H]); bad=0;mvd=0
        for i in range(1+par,2*n-1,2):
            for c in list(range(5,13))+list(range(22,30)):
                a,b,z=int(R[i-1][c]),int(R[i][c]),int(R[i+1][c]); w=lambda v:(v+256)%512-256
                d=w(z-a); mvd+=d!=0; bad+=abs(w(b-a)-d/2)>0.6 and abs(d)<48
        print("parity",par,"scrolls moving",mvd,"not half way",bad)
    print("by texture, parity 1 (half): tex, polygons, |motion| p50, err p50, signed err x,y p50")
    X=P_; g=collections.defaultdict(list)
    for i in range(2,2*n-1,2):
        e,u=match(X[i-1],X[i],X[i+1]); g_=[ (q[6],q) for q in e if abs(q[2])<48*16]
        for k_,q in g_: g[k_[0],k_[1]].append(q)
    for k_,v in sorted(g.items(),key=lambda x:-len(x[1]))[:28]:
        v=np.array([q[:6] for q in v]); mo=np.abs(v[:,2:4]).max(1); w=v[mo>0] if (mo>0).any() else v
        print(hex(k_[0]&0xffffffff),k_[1],len(v),"mot %.1f err %.1f p95 %.1f signed %.1f %.1f at %.0f,%.0f"%(np.median(np.abs(w[:,2:4]).max(1)),np.median(np.abs(w[:,:2]).max(1)),np.percentile(np.abs(w[:,:2]).max(1),95),np.median(w[:,0]),np.median(w[:,1]),np.median(v[:,4])/16,np.median(v[:,5])/16))
