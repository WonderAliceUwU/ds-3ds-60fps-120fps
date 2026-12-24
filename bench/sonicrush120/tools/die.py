"""die.py codes arm9 state [flip]: play, run out of the act's time twice (its clock is moved to 9:58), go on.
flip: the ARM9's speed also changes at random moments between x1, x2, x4 and automatic"""
from wm import *
from scan import rk
import sys,random
c=sys.argv[1];a=int(sys.argv[2]);z=sys.argv[3];flip=len(sys.argv)>4;D=DATA_OF(c);m=M(0,a,state=z,codes=c);r=random.Random(5);R2=random.Random(9)
now=None;log=[];ims=[]
def seg(name,sec,keys=None,quiet=0):
    global now
    t0=m.t;f=hz=st=hf=run_=mx=pic=0;last=m.r(D+32);p=m.scr();key=0
    while m.t<t0+sec:
        if f%80==0:
            key=rk(r,0) if keys is None else keys
            if flip:L.wm_cfg(0,R2.choice([0,0,2,4,1]))
        m.f(key);f+=1;hz+=m.now==2;q=m.scr();pic+=(q!=p).any();p=q
        if m.now!=now:log.append((round(m.t,2),m.now));now=m.now
        sv=m.r(D+32)
        if m.now==2 and m.r(D+8) and sv!=last:ok=m.r(0x027FFC3C)<=sv-1;st+=1;hf+=ok;last=sv;run_=0 if ok else run_+1;mx=max(mx,run_)
    ims.append(m.scr());print(f"  {name:12s} 120Hz {100*hz/f:5.1f}% half {100*hf/max(st,1):5.1f}% gap {mx} pictures/s {pic/sec:.0f} clock {m.r(0x022C4580)}")
print(c.split("/")[-1],z,"arm9",a or "auto","flip" if flip else "")
seg("play",8)
for i in range(2):
    m.w(0x022C4580,35990);seg("time over",6,0);seg("restart",8,0);seg("play",8)
print("  changes",log);sheet(ims,f"die_{z}.png",7)
