"""chase.py from to secs : plays the chase by look-ahead (reload when a hit shows on the HP digits)"""
import sys; from play import *
src,dst,secs=sys.argv[1:4]; m=M(1,1,src); m.f(0,None,2)
hp=lambda:m.scr()[0][2:52,34:66].copy()
A=(190,126);B=(212,164); H=[]; t=0; miss=0; ims=[]
while t<float(secs)*60:
    m.save(dst+'_c'); h=hp(); best=None
    for plan in [()]+[((o,w),) for o in range(0,56,9) for w in (A,B)]+[((o,A),(p,B)) for o in range(0,56,18) for p in range(0,56,18) if abs(o-p)>5]:
        m.load(dst+'_c'); bad=0
        for i in range(75):
            tc=None
            for o,w in plan:
                if o<=i<o+4: tc=w
            m.f(0,tc)
            if i>3 and (hp()!=h).any(): bad=1000-i; break
        if best is None or bad<best[0]: best=(bad,plan)
        if not bad: break
    m.load(dst+'_c')
    if best[0]: miss+=1
    n=30 if not best[1] else 60
    for i in range(n):
        tc=None
        for o,w in best[1]:
            if o<=i<o+4: tc=w
        m.f(0,tc)
    t+=n; H.append((t,best)); 
    if len(H)%6==0: ims.append(m.scr())
    s=m.scr()[0]
m.save(dst); print(miss,'hits unavoidable of',len(H)); sheet(ims[-30:],S+'/o/p.png',10)
from PIL import Image; q=Image.open(S+'/o/p.png'); q.resize((q.width//2,q.height//2)).save(S+'/o/p.png')
