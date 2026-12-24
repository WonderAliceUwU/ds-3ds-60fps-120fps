"""endm.py state secs [A] : hunts the nearest enemy with its health at 1, the player's always full; prints what happens; pictures every so often"""
from cmpa import *
import dz,wm,random
if __name__=='__main__': st,secs=sys.argv[1],float(sys.argv[2])
A=len(sys.argv)>3 and sys.argv[3]
codes='games/bfny120/codes.txt' if A else None
HIT={0x0205D6BC,0x02047C70,0x02056D74}
def hpaddr(m,x):
    """where an enemy keeps its health: 0x1A0, or in a table of the bosses (020056D8)"""
    v=m.r(x)
    if m.r(v+0xB8)==0x0204A534: return x+0x480
    if m.r(v+0xB8) not in HIT: return None
    e=m.r(x+0x20)
    if not e: return x+0x1A0
    return 0x0215FDB8 if 0<m.r(0x0215FDB8)<9999 else None
def sg(v): return v-(1<<32) if v>>31 else v
def run(st,secs,codes,log=True,pics=None,seed=1):
    m=M('bfny120',2 if codes else 1,4,st,codes); n=2 if codes else 1; R=random.Random(seed); last=None; out=[]
    k=0; mis=m.r(0x021614F4)
    for i in range(int(secs*60)):
        if i%4==0:
            r=m.ram.view('<u4'); o,w=objs(r); h=next((x for x in o if w(w(x)+0x68)==0x02035A54),0); E=[]
            for x in o:
                if x==h or not w(x): continue
                g=hpaddr(m,x)
                if g and 0<sg(w(g))<5000: E.append((abs(sg(w(x+0x4c))-sg(w(h+0x4c)))+abs(sg(w(x+0x50))-sg(w(h+0x50))),x,g))
            if h: m.w(0x02161324,300); m.w(h+0x210,300)
            E.sort()
            for d,x,g in E[:6]: m.w(g,1)
            s=(m.r(0x021614F4),m.r(0x021614F8),len(E),bool(h),m.r(0x023D9004) if codes else 0)
            if s!=last and log: print('%.1f s'%(i/60),'mission %d part %d enemies %d hero %d mode %d'%(s[0],s[1],s[2],s[3],s[4]),[('%08X'%w(x),d) for d,x,g in E[:3]],flush=True)
            last=s; k=0
            if h and E:
                d,x,g=E[0]; k|=KEY['RIGHT'] if sg(w(x+0x4c))>sg(w(h+0x4c)) else KEY['LEFT']
                if sg(w(x+0x50))<sg(w(h+0x50))-3000 and (i//40)%2: k|=KEY['B']
                if i//8%2: k|=KEY[R.choice('YYXA')]
            else:
                k|=KEY['RIGHT'] if (i//600)%3<2 else KEY['LEFT']
                if i//10%2: k|=KEY['A']
                if i//30%3==0: k|=KEY['B']
        m.f(k,None,n=n)
        if pics is not None and i%pics==0: out.append(m.screens())
    return m,out
if __name__=='__main__':
    m,p=run(st,secs,codes,pics=max(60,int(secs*60/24)))
    wm.sheet(p,f'out/bfny120/end_{st}.png',8,1)
