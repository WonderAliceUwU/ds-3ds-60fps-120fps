# logic.py STATE STEPS SEED [menu]: same buttons and touches by step; words of living objects that differ, without caches
from play import *
import bisect
st,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); menu="menu" in sys.argv
keys=script(seed,n) if not menu else [0]*n
if menu:
    random.seed(seed+5); i=30
    while i<n-10:
        if random.random()<.35:
            b=k(random.choice(["A","B","UP","DOWN","LEFT","RIGHT","START","A"]))
            for j in range(5): keys[i+j]=b
        i+=random.randint(15,50)
ts=touches(seed,n,menu); LIM=0x3c2000//4
def sig(w,rd):
    # list objects of the app: places and speed-like words of every object in the draw list
    a=rd(0x2001004); s=rd(a+0x100); return (rd(s) if s>>24==2 else 0,)
ref=[]; EV=8
def grab(i,m):
    ref.append(m.ram.view('<u4')[:LIM].copy() if i%EV==0 else None)
run(st,keys,1,1,None,grab,lambda i:ts[i])
noise=np.zeros(LIM,bool)
def c4(i,m):
    if i<len(ref) and i%EV==0: noise.__ior__(m.ram.view('<u4')[:LIM]!=ref[i])
run(st,keys,1,4,None,c4,lambda i:ts[i])
cnt=[];first={}
def cp(i,m):
    if i>=len(ref) or i%EV: return
    w=m.ram.view('<u4')[:LIM]; r=ref[i]; d=np.nonzero((w!=r)&~noise)[0]; a=d*4+0x2000000
    x=w[d]^r[d]
    ok=(a>=0x21d1e00)&(a<0x21d8800)|(a<0x21d1000)|(a>=0x223a000)&(a<0x223d400)|((x&0xffff7fff)==0)|((x&0x7fffffff)==0)
    ok|=(a>=0x2244be0)&(a<0x2269700)&((a>>12)!=0)&((a>=0x2266000)|(a<0x2245000))
    for off in (0x5c,0x60,0x64):
        b=(a-off-0x2000000)//4; g_=(b>0)&(b+26<LIM); b=np.where(g_,b,0); vt=w[b]; ok|=g_&(vt>=0x2170000)&(vt<0x21d1000)&(((w[b+26]|r[b+26])&0x8000)!=0)
    d=a[~ok]; cnt.append(len(d))
    for q in d[:3000]: first.setdefault(int(q),(i,hex(int(r[(q-0x2000000)//4])),hex(int(w[(q-0x2000000)//4]))))
m,fr=run(st,keys,2,4,CO,cp,lambda i:ts[i])
print("==",st,seed,"menu" if menu else "","frames",fr,"noise",int(noise.sum()),"words by time",cnt[::max(1,len(cnt)//20)])
o=sorted(first.items(),key=lambda t:t[1][0]); g={}
for a,v in o: g.setdefault((v[0],a>>9),[]).append((hex(a),)+v[1:])
for q,v in list(g.items())[:14]: print("  step",q[0],len(v),v[:3])
