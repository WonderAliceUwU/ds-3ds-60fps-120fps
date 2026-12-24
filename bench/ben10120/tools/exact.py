# exact.py STATE STEPS SEED: the same buttons by step in the original (x1, x4) and at 120; RAM compared at the start of each step
from wm import *
import sys,random,collections
CO=S+"/../../../games/ben10120/codes.txt"
def script(seed,n):
    random.seed(seed); o=[]; d="";b="";dl=bl=0
    for i in range(n):
        if dl<=0: d=random.choices(["RIGHT","LEFT","","DOWN","UP"],[8,3,1,1,1])[0]; dl=random.randint(10,90)
        if bl<=0: b=random.choices(["","A","B","Y","X","R","L"],[4,3,4,4,2,1,1])[0]; bl=random.randint(6,24)
        dl-=1;bl-=1; o.append(k(d)|(k(b) if b and bl>3 else 0))
    return o
def run(st,keys,R,A,codes,snap,touch=None):
    m=M(R,A,state=st,codes=codes); cnt=[0]
    @C.CFUNCTYPE(None,U,C.POINTER(U))
    def cb(pc,r):
        snap(cnt[0],m); cnt[0]+=1
    exec_on(0x0204027c); L.wm_cb(cb)
    fr=0
    for n,q in enumerate(keys):
        c=cnt[0]; j=0
        while cnt[0]==c and j<600: m.f(q,touch(n) if touch else None); j+=1; fr+=1
    L.wm_exec_off(); return m,fr
if __name__=="__main__":
    st,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); keys=script(seed,n)
    ref=[];ref4=[]
    LIM=0x3c2000//4
    run(st,keys,1,1,None,lambda i,m:ref.append(m.ram.view('<u4')[:LIM].copy()))
    noise=np.zeros(LIM,bool)
    def cmp4(i,m):
        if i<len(ref): noise.__ior__(m.ram.view('<u4')[:LIM]!=ref[i])
    run(st,keys,1,4,None,cmp4)
    print("noise words",int(noise.sum()))
    D=[];first={}
    def cmpp(i,m):
        if i>=len(ref): return
        d=np.nonzero((m.ram.view('<u4')[:LIM]!=ref[i])&~noise)[0]; D.append(len(d))
        for a in d[:4000]: first.setdefault(int(a)*4+0x2000000,[]).append(i)
    m,fr=run(st,keys,2,4,CO,cmpp)
    print("steps",len(ref),"frames at 120",fr,"differ per step",D[::max(1,n//24)])
    g=collections.OrderedDict()
    for a in sorted(first): g.setdefault(a&~0xff,[]).append((a,first[a][0],len(first[a])))
    print(len(first),"words")
    for b,v in sorted(g.items(),key=lambda x:-sum(y[2] for y in x[1]))[:45]: print(hex(b),len(v),[(hex(a),f,c) for a,f,c in v[:4]])
