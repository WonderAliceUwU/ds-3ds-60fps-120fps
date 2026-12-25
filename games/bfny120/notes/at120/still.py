"""still.py seed secs states... : groups of polygons (by texture) that move only every other picture."""
from cmpa import *
from collections import Counter,defaultdict
from bench120 import machine
import argparse
seed,secs=int(sys.argv[1]),float(sys.argv[2])
for st in sys.argv[3:]:
    m=M('bfny120',2,4,st,os.environ.get('CODES','games/bfny120/codes.txt'))
    P=[];pics=[]
    for k,t in chance(seed,int(secs*60)):
        for _ in range(2):
            m.f(k&~8,None); g=defaultdict(list)
            for x in m.polygons(): g[tuple(int(v) for v in x[:3])].append(x[3:])
            P.append({c:(len(v),np.mean(v,0)) for c,v in g.items()}); 
    c=Counter();n=Counter();ex={}
    for j in range(2,len(P)-1):
        A,B,Z=P[j-1],P[j],P[j+1]
        for q in A:
            if q in B and q in Z and A[q][0]==B[q][0]==Z[q][0]:
                d=np.abs(Z[q][1]-A[q][1]).max(); 
                if not .4<d<24: continue
                x,y=np.abs(B[q][1]-A[q][1]).max(),np.abs(Z[q][1]-B[q][1]).max(); n[q]+=1
                if min(x,y)<.1*d: c[q]+=1; ex.setdefault(q,[]).append((j,round(float(x),1),round(float(y),1),[int(v) for v in B[q][1][:2]]))
    tot=sum(n.values()); bad=sum(c.values())
    print(st,'mode',m.r(0x023D9004),f'moves {tot}, one-sided {bad} ({100*bad/max(tot,1):.1f} %)',flush=True)
    for q,v in c.most_common(5):
        if v>6 and v>.25*n[q]: print('   ',['%X'%x for x in q],v,'of',n[q],ex[q][len(ex[q])//2:len(ex[q])//2+3])
