"""wduel.py state script n: health of the hero, and every word near the enemies that falls in jumps when the hero hits (found with the original, followed in the others)"""
from phys import *
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
def go(v,W=None):
    F=F_(v); m=M(0 if F==4 else 1,4,st,path(v)); K=keys(sc,n) if sc!='-' else [0]*n; m.f(0); P=m.r(0x02145C5C); g=P+0x18; g0=m.r(g)
    lo,hi=0x2A0000,0x2C0000; a=m.ram[lo:hi].view('<i4'); p=a.copy(); ok=np.ones(len(p),bool); ev={}; h=s32(m.r(P+0x84)); H_=[]
    for i in range(n):
        c=0
        while (m.r(g)-(g0+(i+1)*F))&0x80000000 and c<60:
            m.f(K[i]); c+=1; t=round((m.r(g)-g0)/F,2); q=s32(m.r(P+0x84))
            if q!=h: H_.append(f'{t:g}:{q-h}'); h=q
            d=np.nonzero(a!=p)[0]
            for j in d:
                D=int(a[j])-int(p[j])
                if W is None:
                    if D>0 or D>-200 or p[j]>300000 or a[j]<-20000: ok[j]=False
                if W is None and ok[j] or W is not None and int(j) in W: ev.setdefault(int(j),[]).append(f'{t:g}:{D}')
            p=a.copy()
        if c>=60: H_.append(f'stall {i}'); break
    if W is None: ev={j:e for j,e in ev.items() if ok[j] and len(e)<20}
    return H_,ev
h,e=go('o'); W=set(sorted(e)[:8]); print(st,sc); print(' o   hero',*h)
R={v:go(v,W) for v in ('60','120')}
for v in R: print(f' {v:4}hero',*R[v][0])
for j in sorted(W):
    print('  enemy word',hex(0x022A0000+4*j)); print('    o  ',*e[j]); [print('   ',v.ljust(3),*R[v][1].get(j,[])) for v in R]
