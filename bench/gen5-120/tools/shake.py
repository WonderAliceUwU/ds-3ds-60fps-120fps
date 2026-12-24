"""Things (sprites, layers) that move alike over a step must be displaced alike in every picture between.
shake.py [-a N] scene...  : for each step, the window of pictures is (real, A, real); in the field (real, 1/4, 2/4, 3/4, real)"""
from tour import *
import collections
def pic(m):
    o=m.oam.view('<u2').reshape(-1,4); d={}; seen=collections.Counter()
    g=np.zeros(35,'<i4'); L.wm_regs2d(m.p,g.ctypes.data)
    for i in range(256):
        a,b,c=int(o[i,0]),int(o[i,1]),int(o[i,2])
        if (a&0x300)==0x200 or not g[17*(i>>7)]>>12&1 or (a&255)>=192: continue
        k_=(i>>7,'s',c&0x3ff,a>>13,b>>14); seen[k_]+=1; d[k_+(seen[k_],)]=(b&511,a&255)
    for e in(0,1):
        for l in range(4):
            if e==0 and l==0 and g[0]&8: continue
            if g[17*e]>>(8+l)&1: d[(e,'b',l,0,0,0)]=(-int(g[17*e+5+l]),-int(g[17*e+9+l]))
    return d
w=lambda v,n:(v+n//2)%n-n//2
def shake(n,arm9=4,verbose=1):
    st,seq=SC[n]; m=M(2,arm9,st,codefile() if 0 else S+"/%s_all.txt"%G); P=[]; K=[]
    for k_,t,s in seq:
        for _ in range(s):
            for h in(0,1): m.f(k_,t); P.append(pic(m))
            K.append(m.r(0x023CE008))
    mv=0; mid=0; dis=[]; jump=0; still=0
    # which parity is the real picture: the one where M_READY says so is unknown from outside, try both
    best=None
    for par in(0,1):
        mv=mid=still=0; dis=[]
        for j in range(par,len(P)-2,2):
            A,B,Z=P[j],P[j+1],P[j+2]; F=collections.defaultdict(list)
            for k_ in A:
                if k_ in B and k_ in Z:
                    n_=(512,512) if k_[1]=='b' else (512,256)
                    d=tuple(w(Z[k_][x]-A[k_][x],n_[x]) for x in(0,1)); h=tuple(w(B[k_][x]-A[k_][x],n_[x]) for x in(0,1))
                    if d==(0,0): still+=h!=(0,0); continue
                    if max(map(abs,d))==1: continue
                    mv+=1; ok=all(abs(2*h[x]-d[x])<=1 for x in(0,1)); mid+=ok
                    F[(k_[0],d)].append((h,k_))
            for f,v in F.items():
                if len({x for x,_ in v})>1: dis.append((j//2,f,collections.Counter(x for x,_ in v).most_common(3),[k_[1:3] for _,k_ in v][:4]))
        r=(mid,mv,still,dis)
        if best is None or mid-10*len(dis)>best[0]-10*len(best[3]): best=r
    print(f"{n} x{arm9}: moved 2+ px {best[1]}, half way {best[0]}, things that came and went {best[2]}, groups that disagree {len(best[3])}",best[3][:3] if verbose else '',flush=True)
if __name__=="__main__":
    a=sys.argv[1:]; x=4
    if a[0]=="-a": x=int(a[1]); a=a[2:]
    for n in a: shake(n,x)
