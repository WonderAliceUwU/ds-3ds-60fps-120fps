"""codes switched on in the middle of the game, at many moments: does it go on?"""
from lk import *
lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}; D=lab["D"]
for x in (4,2,1):
    for st in ("bm0","badges8","title2","bag"):
        bad=0
        for k_ in range(14):
            m=M(2,x,st); m.f(n=5+k_*3); m.codes(S+"/d.txt"); m.f(n=90); t=m.r(D+4); m.f(n=30); bad+=not(m.r(D+4)-t in(29,30,31))
        print("ARM9 x%d"%x,st,"14 switches on, stopped:",bad,flush=True)
