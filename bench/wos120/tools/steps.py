"""steps.py state script n [codes]: brightness, each layer, palettes and sprites: every value of the original also at 120, in order and on time"""
from lib import *
import sys
def run(o,st,sc,n):
    m=M(1 if o else 0,4,None if st=='-' else st,None if o else C_); V=collections.defaultdict(list); t0=m.t; br=[0,0]
    for a in (0x0400006C,0x0400106C): mem_on(a,a+2,1)
    for q,t in seq(sc,n):
        t1=m.t+1/59.82610
        while m.t<t1-1e-4:
            m.f(q,t); T=(m.t-t0)*119.652
            for x in m.events(): br[int(x['addr'])>>12&1]=int(x['val'])&31
            d=regs2d(m); r={'bright up':br[0],'bright low':br[1],'pal up':hash(m.pal[:0x400].tobytes()),'pal low':hash(m.pal[0x400:].tobytes()),'oam':hash(m.oam.tobytes())}
            for e in(0,1):
                for l in range(4): r[f'layer {e}{l}']=(int(d[17*e+5+l]),int(d[17*e+9+l]))
            for k_,v in r.items():
                if not V[k_] or V[k_][-1][1]!=v: V[k_].append((T,v))
    mem_off(); return V,m
def comp(st,sc,n):
    o,_=run(1,st,sc,n); c,m=run(0,st,sc,n); print(st,sc[:80],n)
    for k_ in o:
        if len(o[k_])<3: continue
        j=0; miss=[]; D=[]
        for T,v in o[k_][1:]:
            if T>n*2-12: break
            f=[x for x in range(j,len(c[k_])) if c[k_][x][1]==v and abs(c[k_][x][0]-T)<=24]
            if f: j=f[0]; D.append(c[k_][j][0]-T)
            else: miss.append((round(T),v))
        print('   %-10s original %4d values, at 120 %4d, missing %d %s delay (1/120 s) median %.0f, %.0f to %.0f'%(k_,len(o[k_]),len(c[k_]),len(miss),miss[:3] if k_ not in('pal up','pal low','oam') else [x for x,_ in miss[:6]],np.median(D) if D else 0,min(D or [0]),max(D or [0])))
if __name__=='__main__': comp(sys.argv[1],sys.argv[2],int(sys.argv[3]))
