"""long runs with random keys: same end as the original?"""
from lk import *
import random
def run(st,cf,seed,secs,co):
    m=M(*cf,st,S+"/c.txt" if co else None); r=random.Random(seed); keys=[]; t=.3
    while t<secs: keys.append(f"{t:.2f}:{r.choice(['A','A','A','B','UP','DOWN','LEFT','RIGHT','X'])}:.1"); t+=r.choice([.3,.5,.8])
    g=keyfn(" ".join(keys))
    while m.t<secs: m.f(*g(m.t))
    m.f(n=30*m.cfg[0]); return m
lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}
for st,secs in (("bm0",30),("bag",12),("party",12)):
    for seed in range(int(sys.argv[1]),int(sys.argv[2])):
        a=run(st,(1,4),seed,secs,0); sa=a.scr(); ra=a.ram[:0x3C0000].copy(); b=run(st,(2,4),seed,secs,1)
        H=slice(0x21D000,0x300000); d=int((ra[H]!=b.ram[H]).sum()); print(st,seed,"pixels different at the end",int((sa!=b.scr()).sum()),"heap bytes different",d,"late",b.r(lab["D"]+48),"mode",b.r(lab["D"]),flush=True)
