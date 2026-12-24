"""same.py state script n : is every picture of the original also in the 120 run, in order, and when (difference in 1/120 s)"""
from lib import *
import sys
def run(mode,st,sc,n):
    m=M(1 if mode=='o' else 0,4,None if st=='-' else st,None if mode=='o' else C_); m.f(0,None,2 if mode=='o' else 4); P=[]
    for i,(q,t) in enumerate(seq(sc,n)):
        t1=m.t+1/59.82610; 
        while m.t<t1-1e-4:
            m.f(q,t); P.append(((i,0) if m.now==1 else (i,len(P)%2),m.scr()))
    return P
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); o=run('o',st,sc,n); c=run('c',st,sc,n)
h=lambda a:hash(a.tobytes()); 
for e in(0,1):
    ho=[h(p[1][e]) for p in o]; hc=[h(p[1][e]) for p in c]; it=[p[0][0] for p in c]; j=0; miss=[]; d=collections.Counter(); w_=0
    for i in range(2,n-6):
        if i and ho[i]==ho[i-1]: continue
        w_+=1; f=[x for x in range(len(hc)) if abs(it[x]-i)<=12 and hc[x]==ho[i] and x>=j]
        if f: j=f[0]; d[it[f[0]]-i]+=1
        else: miss.append(i)
    print(st,sc[:44],'screen',e,'original pictures',w_,'missing',len(miss),miss[:8],'delay in steps',dict(d))
