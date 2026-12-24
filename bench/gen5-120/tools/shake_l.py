"""shake.py state:script.. : in the pictures half way, things that move alike between the two real ones must be displaced alike.
Hardware sprites (by image) and layer scroll (registers, modulo 8 for tiled layers). Prints the mismatches"""
from half import *
import collections
def pic(m):
    o=m.oam.view('<u2').reshape(-1,4); d={}; seen=collections.Counter()
    for i in range(256):
        a,b,c=int(o[i,0]),int(o[i,1]),int(o[i,2])
        if (a&0x300)==0x200: continue
        k_=(i>>7,'s',c,a>>13,b>>14); seen[k_]+=1; d[k_+(seen[k_],)]=(b&511,a&255)
    g=np.zeros(80,'<i4'); L.wm_regs2d(m.p,g.ctypes.data)
    for e in(0,1):
        for l in range(4):
            if e==0 and l==0 and g[0]&8: continue
            if g[17*e]>>(8+l)&1: d[(e,'b',l,0,0,0)]=(-int(g[17*e+5+l]),-int(g[17*e+9+l]))
    return d
w=lambda v,n:(v+n//2)%n-n//2
for a in sys.argv[1:]:
    s,_,sc=a.partition(":"); m=M(2,4,s,C_); m.f(0,None,4); P=[];H=[]
    for ks,t in seq(s,sc):
        for _ in range(2): m.f(ks,t); P.append(pic(m)); H.append(m.r(D+4*6))
    res=[]
    for par in(0,):
        bad=[];mv=0;tot=0;off=collections.Counter()
        for j in range(3,len(P)-1):
            if not H[j] or H[j-1] or H[j+1]: continue
            A,B,Z=P[j-1],P[j],P[j+1]
            for ax,n in((0,512),(1,256)):
                G=collections.defaultdict(list)
                for k_ in B:
                    if k_ not in A or k_ not in Z: continue
                    q=8 if k_[1]=='b' else n
                    d=w(Z[k_][ax]-A[k_][ax],q); h=w(B[k_][ax]-A[k_][ax],q)
                    if k_[1]=='b' and not d: continue
                    if d and abs(d)<24: G[(k_[0],d%8 if any(x[1]=='b' for x in B if x[0]==k_[0]) and abs(d)<4 else d)].append((h,k_)); mv+=1; tot+=abs(2*h-d)>1; off[(d,h)]+=abs(2*h-d)>1
                for q,v in G.items():
                    if len({h%8 for h,_ in v})>1: bad.append((j,ax,q,collections.Counter(h for h,_ in v).most_common(3),[k_[1:4] for h,k_ in v if h!=collections.Counter(x for x,_ in v).most_common(1)[0][0]][:3]))
        res.append((len(bad),tot,mv,bad)); print('  far from the middle (way, half):',(+off).most_common(8))
    b=min(res,key=lambda r:r[1]); print(s,sc[:40],'moving things in half pictures',b[2],'not in the middle',b[1],'groups that disagree',b[0],b[3][:4])
