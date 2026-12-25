import re,sys,struct,os
S=os.environ['S']; sys.path.insert(0,S); sys.argv=['x',sys.argv[1],'0']
import jn
d=jn.d; N=0;bad=0; J=[]; SC=[]; steps={}
for m in re.finditer(b'J\0AC',d):
    r=m.start()
    try: nf,o=jn.res(r)
    except Exception as e: bad+=1; continue
    N+=1
    for n,(t,T) in o.items():
        for k,v in T.items():
            if v[0] is None: continue
            v,st=v; steps[st]=steps.get(st,0)+1
            j=max([abs(a-b) for a,b in zip(v,v[1:])]+[0]); w=abs(v[-1]-v[0])
            (SC if k[0]=='s' else J).append((j,w,hex(r),nf,n,k,st))
print(N,'ok',bad,'bad; tracks by step',steps)
from collections import Counter
b=[1,5,10,20,40,60,80,100,120,150,200,250,300,400,600,1000,1e9]
print('translation jump in one frame:',sorted(Counter(next(x for x in b if j[0]<=x) for j in J).items()))
print('translation last->first:',sorted(Counter(next(x for x in b if j[1]<=x) for j in J).items()))
b=[.05,.1,.2,.3,.5,.8,1,1.5,3,1e9]
print('scale jump',sorted(Counter(next(x for x in b if j[0]<=x) for j in SC).items()))
print([x for x in sorted(J) if 40<x[0]<330][:200:4])
H={}
for m in re.finditer(b'J\0AC',d):
    try: nf,o=jn.res(m.start())
    except Exception: continue
    for n,(t,T) in o.items():
        for k,v in T.items():
            if v[0] is None or k[0]!='t': continue
            v,st=v; D=[abs(a-b) for a,b in zip(v,v[1:])]
            for i,x in enumerate(D):
                if x<5: continue
                nb=max(D[max(0,i-1):i]+D[i+1:i+2]+[0]); b=next(q for q in(8,12,16,24,32,48,64,96,128,192,256,1e9) if x<=q)
                a=H.setdefault(b,[0,0]); a[0 if nb<x*.25 else 1]+=1
print('size of one-frame move: [alone, part of a movement]'); [print(k,H[k]) for k in sorted(H)]
