# taps.py STATE KEY|x,y LEN: N taps of LEN ms at random moments; how many times the game sees it go down (its own input object, by step)
from exact import *
st,a,ln=sys.argv[1],sys.argv[2],float(sys.argv[3]); T_=tuple(int(x) for x in a.split(",")) if "," in a else None; q=0 if T_ else k(a)
for R,A,co in((1,1,None),(2,4,CO)):
    random.seed(7); m=M(R,A,state=st,codes=co); m.f(0,n=20); H=[0,0]; prev=[0]; 
    def down(): return (m.r(0x021D1B94)) 
    n=30; seen=[0]; fl=set(); TB=1
    # raw samples of a step: KEYINPUT as read, touch flag as read
    @C.CFUNCTYPE(None,U,C.POINTER(U))
    def cb(pc,r):
        o=r[5]; f=m.r(o+0x54)&0xff; fl.add(f)
        if q: seen[0]+=bool(m.rh(o+0x3a)&q)
        else:
            v=bool(f&TB); seen[0]+=v and not prev[0]; prev[0]=v
    exec_on(0x200dbb4); L.wm_cb(cb)
    fr=max(1,round(ln/1000*60*R))
    for i in range(n):
        m.f(q,T_,n=fr); m.f(0,n=random.randint(6,17)*R//1+random.randint(0,R-1))
    exec_off(); print(st,a,ln,"ms R",R,"taps",n,"seen",seen[0],"flags",[hex(x) for x in sorted(fl)])
