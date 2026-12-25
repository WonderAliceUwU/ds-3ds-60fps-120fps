"""pow.py states... : stylus powers. Tap each quadrant, then R, then L held; original above, codes below. Energy bar = its pixels"""
from cmpa import *
import wm
F='out/bfny120/final.txt'
def bar(m):
    q=wm.rgb(m.screens()).reshape(2,192,256,3)[0][20:32,20:88].astype(int); return int((q.max(2)>150).sum())
for st in sys.argv[1:]:
    for key in ('R','L'):
        P=[]
        for A in (0,1):
            n=2 if A else 1
            for q,(x,y) in enumerate(((60,60),(190,60),(60,130),(190,130))):
                m=M('bfny120',n,4,st,F if A else None); m.f(n=60*n); a=m.r(0x02172A98); e=[bar(m)]
                m.f(0,(x,y),n=6*n); m.f(n=20*n)
                for t in (12,20,20): m.f(KEY[key],None,n=t*n); P.append(m.screens()[0]); e.append(bar(m))
                m.f(n=60*n); e.append(bar(m))
                print(st,key,'codes   ' if A else 'original','power',q,'steps',m.r(0x02172A98)-a,'mode',m.r(0x023D9004) if A else '-','energy',e,flush=True)
        r=[np.hstack([wm.rgb(p).reshape(192,256,3)[::2,::2] for p in P[i:i+12]]) for i in (0,12)]
        from PIL import Image
        Image.fromarray(np.vstack(r).astype('u1')).save(f'out/bfny120/pow_{st}_{key}.png')
