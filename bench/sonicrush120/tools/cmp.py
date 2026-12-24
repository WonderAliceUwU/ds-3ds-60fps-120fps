"""cmp.py state seed steps [arm9 of the 120 version] [arm9 of the original]: RAM after each step, original against 120"""
from wm import *
from scan import rk
import sys,random
import ctypes as C_
C="repo/games/sonicrush120/codes.txt"
SITES=set()
for l in open(C):
    q=l.split()
    if len(q)==2 and q[0][0]=="0" and int(q[0],16)<0x023B0000: SITES.add(int(q[0],16)&0x3FFFFF)
def runs(d,gap=16):
    o=[]
    for x in d:
        if o and x-o[-1][1]<=gap:o[-1][1]=x
        else:o.append([x,x])
    return o
SN=np.zeros(0x100000,"<u4"); HIT=[0,None]
AT=0x02000BAC
@C_.CFUNCTYPE(None,C_.c_uint32)
def snap(pc):
    HIT[0]+=1; SN[:]=HIT[1]
def TT():
    # T=1: stylus on a random path, a new goal every 24 steps, the same for both versions
    if not os.environ.get("T"): return None
    n=HIT[0]; q=random.Random(n//24*7919+1); a=random.Random((n//24-1)*7919+1)
    p,o=[(x.randrange(20,236),x.randrange(60,180)) for x in (q,a)]; f=min(1,(n%24)/12)
    if n//24%6==5: return None
    return (int(o[0]+(p[0]-o[0])*f),int(o[1]+(p[1]-o[1])*f))
def step(m,key,lim=400):
    n=0; h=HIT[0]
    while True:
        m.f(key,touch=TT());n+=1; L.wm_evclr()
        if HIT[0]!=h: return n
        if n>lim: raise SystemExit("STUCK pc")
def mask():
    k_=np.ones(0x400000//4,bool)
    for s in SITES:k_[s//4]=False
    k_[0x3B0000//4:0x3E0000//4]=False
    return k_
IGN=[]
if __name__=="__main__":
    z=sys.argv[1];seed=int(sys.argv[2]);N=int(sys.argv[3]);a=int(sys.argv[4]) if len(sys.argv)>4 else 4;b=int(sys.argv[5]) if len(sys.argv)>5 else 2
    r=random.Random(seed);keys=[]
    for i in range(N):
        if i%20==0:key=rk(r,0)
        k2=key
        if os.environ.get("ALL"):
            if i%150==75: j=r.choice(["START","START","SELECT","L","X","A",""])
            if i%150 in range(75,79) or i%150 in range(110,114) and j=="START": k2=k(j)
        keys.append(k2)
    import mmap
    sh=mmap.mmap(-1,0x400000); OR=np.frombuffer(sh,"<u4")
    r1,w1=os.pipe(); r2,w2=os.pipe()
    if os.fork()==0:
        o=M(1,b,state=z); exec_on(AT);L.wm_cb(C_.cast(snap,C_.c_void_p));HIT[1]=np.frombuffer(o.ram,'<u4'); L.wm_evclr()
        for i in range(N):
            step(o,keys[i]); OR[:]=SN; os.write(w1,b"x")
            if os.read(r2,1)!=b"x": break
        os._exit(0)
    m=M(int(os.environ.get("REF","0")),a,state=z,codes=None if os.environ.get("NOCODES") else C); exec_on(AT);L.wm_cb(C_.cast(snap,C_.c_void_p));HIT[1]=np.frombuffer(m.ram,'<u4'); L.wm_evclr()
    K=mask(); cnt=np.zeros(0x100000,int); fst=np.full(0x100000,-1); fr=0
    for i in range(N):
        fr+=step(m,keys[i]); os.read(r1,1)
        if m.r(0x022C5C80)==0xE92D4010:   # the ground's four maps start at another block on purpose (MAPX, MAPY)
            for q in (0x0236AAFC,0x0236AB00,0x0236AB60,0x0236AB64):
                q=m.r(q)
                if 0x02000000<=q<0x023A0000: K[(q&0x3FFFFF)//4:((q&0x3FFFFF)+0x2000)//4]=False
        d=(OR!=SN)&K
        os.write(w2,b"x")
        if os.environ.get('SHOW'):
            for x in np.nonzero(d&(fst<0))[0][:3000]: print('   ',i,hex(0x2000000+int(x)*4),f'{OR[x]:08X} {SN[x]:08X}')
        fst[d&(fst<0)]=i; cnt[d]+=1
        if d.sum()>30000: print("DIVERGED at",i,d.sum()); break
    os.write(w2,b"q"); print("frames per step",fr/(i+1),"REC",m.r(0x023B2608))
    seen={int(x):(int(fst[x]),int(cnt[x])) for x in np.nonzero(cnt)[0]}
    print(z,"steps",i+1,"differing words",len(seen))
    ks=np.array(sorted(seen)) 
    for lo,hi in runs(ks,8)[:60]:
        print(f"  {0x2000000+lo*4:08X}-{0x2000003+hi*4:08X} first {min(seen[x][0] for x in seen if lo<=x<=hi)} times {max(seen[x][1] for x in seen if lo<=x<=hi)}")
