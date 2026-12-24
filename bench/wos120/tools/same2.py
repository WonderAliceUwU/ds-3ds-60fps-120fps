"""same2.py state script n : every picture of the original also in the 120 run, in order? delay in 1/120 s; new pictures each; at 120 Hz"""
from lib import *
import sys
def run(mode,st,sc,n):
    m=M(1 if mode=='o' else 0,4,None if st=='-' else st,None if mode=='o' else C_); P=[]; hz=0; t0=m.t
    for i,(q,t) in enumerate(seq(sc,n)):
        t1=m.t+1/59.82610
        while m.t<t1-1e-4:
            m.f(q,t); hz+=m.now==2; P.append(((m.t-t0)*119.652,m.scr()))
    return P,hz,m
def cmp_(st,sc,n):
    o,_,_=run('o',st,sc,n); c,hz,m=run('c',st,sc,n); h=lambda a:hash(a.tobytes()); R=[]
    for e in(0,1):
        ho=[h(p[1][e]) for p in o]; hc=[h(p[1][e]) for p in c]; miss=[]; d=collections.Counter(); w=0; j=0
        for i in range(2,len(ho)-6):
            if ho[i]==ho[i-1]: continue
            w+=1; f=[x for x in range(j,len(hc)) if abs(c[x][0]-o[i][0])<=16 and hc[x]==ho[i]]
            if f: x=f[0]; j=x; d[round(c[x][0]-o[i][0]+1)]+=1
            else: miss.append(i)
        R.append(f"   {'upper' if e==0 else 'lower'}: original pictures {w}, missing {len(miss)} {miss[:10]}, delay (1/120 s) {dict(sorted(d.items()))}, new pictures: original {sum(a!=b for a,b in zip(ho,ho[1:]))}, 120: {sum(a!=b for a,b in zip(hc,hc[1:]))}")
    print(st,sc[:70],n,'at 120 Hz',hz,'of',len(c)); print('\n'.join(R),flush=True)
    return o,c,m
if __name__=='__main__': cmp_(sys.argv[1],sys.argv[2],int(sys.argv[3]))
