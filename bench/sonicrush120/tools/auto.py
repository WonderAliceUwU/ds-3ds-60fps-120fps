"""auto.py codes state seed seconds: ARM9 on automatic (x2 at 60, x4 at 120) against fixed x4: share at 120, half pictures, rate changes"""
from wm import *
from scan import rk
import sys,random
D=0
c,z,seed,sec=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]); o=[]; D=DATA_OF(c)
for a in (0,4):
    m=M(0,a,state=z,codes=c); r=random.Random(seed); i=hz=st=hf=run_=mx=0; last=None; ch=[]; now=None; gap=0;mg=0
    while m.t<sec:
        if i%40==0:key=rk(r,0)
        m.f(key); i+=1; hz+=m.now==2
        if m.now!=now: ch.append((round(m.t,2),m.now)); now=m.now
        vb=m.r(0x027FFC3C); sv=m.r(D+32)
        if m.now==2 and m.r(D+8) and sv!=last: st+=1; ok=vb<=sv-1; hf+=ok; run_=0 if ok else run_+1; mx=max(mx,run_); last=sv
    o.append(f"{'auto' if a==0 else 'x4'}: 120Hz {100*hz/i:.1f}% half {100*hf/max(st,1):.1f}% gap {mx} changes {len(ch)} {ch[:5]}")
print(z," | ".join(o))
