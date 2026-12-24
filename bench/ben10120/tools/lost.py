# lost.py STATE SECS SEED: steps lost, original x1 / x2 / x4 and 120 x4; when, and time of a step
from exact import *
st,sec,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
for R,A,co in((1,1,None),(1,4,None),(2,2,CO),(2,4,CO)):
    m=M(R,A,state=st,codes=co); m.f(0,n=30*R); ks=script(seed,sec*60); p=m.r(0x21d85d4); l=[]; tot=0
    for i,q in enumerate(ks):
        m.f(q,n=R); c=m.r(0x21d85d4); d=c-p; p=c; tot+=d
        if d!=1: l.append((i,d))
    print(st,"R",R,"x",A,"steps",tot,"of",sec*60,l[:14])
