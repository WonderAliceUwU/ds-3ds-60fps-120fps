"""flat.py codes "script or seed:secs" states... : what is not 3D and moves or changes only every other picture. Sprites and layers that move,
palettes, screen brightness and blending: (changes on one picture alone after another without, of all changes)"""
from cmpa import *
from bench120 import places
from collections import Counter
F,s=sys.argv[1:3]
for st in sys.argv[3:]:
    m=M('bfny120',2,4,None if st=='boot' else st,F)
    pl=[(k,t) for k,t in chance(int(s.split(':')[0]),int(float(s.split(':')[1])*60))] if ':' in s else script(s)
    P=[];B=[];pics=[]
    for k,t in pl:
        for _ in range(2):
            m.f(k,t); P.append(places(m)); w=m.layers(); q=m.screens(); pics.append([x.tobytes() for x in q])
            B.append((m.r(0x0400006C)&31,m.r(0x0400106C)&31,m.r(0x04000050),m.r(0x04001050),m.pal[:0x400].tobytes(),m.pal[0x400:].tobytes()))
    n=Counter();bad=Counter()
    for a,b,c in zip(P,P[1:],P[2:]):
        for q in b:
            if q in a and q in c:
                d=max(abs(c[q][i]-a[q][i]) for i in (0,1))
                if 1<d<24:
                    e=str(q[0])+('layer' if q[1]=='layer' else 'sprite'); n[e]+=1; bad[e]+=min(max(abs(b[q][i]-a[q][i]) for i in (0,1)),max(abs(c[q][i]-b[q][i]) for i in (0,1)))==0
    for i,e in enumerate(('bright up','bright low','blend up','blend low','palette up','palette low')):
        v=[x[i]!=y[i] for x,y in zip(B,B[1:])]; n[e]=sum(v); bad[e]=sum(x and not y and not z for x,y,z in zip(v[1:],v,v[2:]))
    new=[sum(x[i]!=y[i] for x,y in zip(pics,pics[1:]))/(len(pics)/120) for i in (0,1)]
    print(st,'mode',m.r(0x023D9004),'pictures/s %d %d |'%tuple(new),', '.join(f'{e} {bad[e]}/{n[e]}' for e in n if n[e]),flush=True)
