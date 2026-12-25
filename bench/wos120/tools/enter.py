from hard import *
"""enter.py state ver seed set T0 T1 type|addr: position and speed of the enemies in the first steps"""
def start(st,v,seed,cf=None):
    F={'o':1,'60':2,'120':4}[v]; m=M(0 if F==4 else 1,4 if F>1 else 2,'q_'+st,cf or (None if F==1 else R+('wos/codes.txt' if F==2 else 'wos120/codes.txt'))); P=m.r(0x02145C5C); g=P+0x18; dice(m,seed)
    if F>1:
        for a,vt in mach(m):
            m.w(a+8,m.r(a+8)*F); H=m.r(a+0x44)
            for o in (0x18,0x1c): m.w(H+o,int(s32(m.r(H+o))/F)&0xffffffff)
    return m,P,g,m.r(g),F
if __name__=='__main__':
    st,v,seed,s,t0,t1,which=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],float(sys.argv[5]),float(sys.argv[6]),sys.argv[7]; F={'o':1,'60':2,'120':4}[v]
    m,P,g,g0,F=start(st,v,seed); t=0; mem=None; W=collections.Counter()
    while t<t1:
        b=m.r(g)
        while m.r(g)==b: m.f(key(s,t,seed)); m.w(P+0x84,0x7000)
        t=(m.r(g)-g0)/F
        for a,vt in mach(m):
            if vt==0x21352a4 or hex(m.r(a+0x48))!=which and hex(a)!=which: continue
            H=m.r(a+0x44); x,y=pos(m,a)
            if t>=t0 and (m.r(g)-g0)%max(1,int(F*float(sys.argv[8]) if len(sys.argv)>8 else 1))==0: print(v,f"{t:g} {a:x} st {m.r(a+0x14)} c {m.r(a+8)/F:g} x {x:.2f} y {y:.2f} vx {s32(m.r(H+0x18))*F} vy {s32(m.r(H+0x1c))*F} anim {m.r(m.r(H+0x30)+0x254)} dir {m.r(a+0x18)},{m.r(a+0x1c)},{m.r(a+0x20)}")
            if len(sys.argv)>9 and mem is None and m.r(a+0x14)==int(sys.argv[9]): mem=m.r(H+0x30)+0x44; mem_on(mem,mem+7)
        for e in m.events():
            if int(e['kind'])>=16: W[hex(int(e['pc'])),hex(int(e['lr']))]+=1
    if W: print(W.most_common(8))
