"""halves.py state seed seconds: in the JIT, by ARM9 speed: share of time asked at 120, and of steps with their picture in between"""
from wm import *
from scan import rk
import sys,random
D=0x023B2600
z,seed,sec=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); o=[]
for a in (1,2,4):
    m=M(0,a,state=z,codes="repo/games/sonicrush120/codes.txt"); r=random.Random(seed); i=0; hz=st=hf=0; run_=0;mx=0; last=None
    while m.t<sec:
        if i%40==0:key=rk(r,0)
        m.f(key); i+=1; hz+=m.now==2; vb=m.r(0x027FFC3C); sv=m.r(D+32)
        if m.now==2 and m.r(D+8) and sv!=last:   # a step has been presented since the last frame
            st+=1; ok=vb<=sv-1; hf+=ok; run_=0 if ok else run_+1; mx=max(mx,run_); last=sv
    o.append(f"x{a}: 120 Hz {100*hz//i}% half {100*hf/max(st,1):.1f}% longest without {mx}")
print(z,"  ".join(o))
