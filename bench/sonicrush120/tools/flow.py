"""flow.py codes arm9 [sheet]: from power-on to zone 1, pause, restart, leave, enter again; ARM9 on automatic if 0.
For each stretch: Hz, steps/s, share of steps with a picture in between, different pictures/s; and all rate changes"""
from wm import *
import sys
c=sys.argv[1]; a=int(sys.argv[2]); D=DATA_OF(c); m=M(0,a,codes=c); ims=[]; ch=[]; now=None
exec_on(0x02000B5C)
def seg(name,sc):
    global now
    L.wm_evclr(); t0=m.t; f=hz=st=hf=pic=0; last=m.r(D+32); p=m.scr(); run_=mx=0
    for sec,key in sc:
        t=m.t+sec
        while m.t<t:
            m.f(key); f+=1; hz+=m.now==2; q=m.scr(); pic+=(q!=p).any(); p=q
            if m.now!=now: ch.append((round(m.t,2),m.now)); now=m.now
            sv=m.r(D+32)
            if m.now==2 and m.r(D+8) and sv!=last: ok=m.r(0x027FFC3C)<=sv-1; st+=1; hf+=ok; last=sv; run_=0 if ok else run_+1; mx=max(mx,run_)
    d=m.t-t0; ims.append(m.scr()); print(f"  {name:22s} {d:5.1f}s 120Hz {100*hz/f:5.1f}%  steps/s {len(m.events())/d:5.1f}  half {100*hf/max(st,1):5.1f}% gap {mx}  pictures/s {pic/d:5.1f}")
print(c.split('/')[-1],"arm9",a or "auto")
seg("boot, title, menus",[(8,0),(.1,"START"),(1.9,0),(.1,"START"),(1.9,0)]+[(.1,"A"),(1.9,0)]*4+[(.1,"A"),(3,0)])
seg("map to act",[(.1,"LEFT"),(1.5,0),(.1,"A"),(1,0),(.1,"LEFT"),(.4,0),(.1,"A"),(7,0)])
seg("act start",[(4,0)]); seg("run",[(1,"RIGHT"),(.3,"RIGHT+B"),(1.5,"RIGHT"),(.3,"RIGHT+B"),(3,"RIGHT"),(1,"LEFT"),(2,"RIGHT")])
seg("pause",[(.1,"START"),(2,0)]); seg("continue, run",[(.1,"A"),(.5,0),(4,"RIGHT"),(1,"LEFT")])
seg("pause, 2nd option",[(.1,"START"),(1,0),(.1,"DOWN"),(.4,0),(.1,"A"),(1,0),(.1,"UP"),(.4,0),(.1,"A"),(8,0)])
seg("after it",[(.1,"A"),(3,0),(.1,"A"),(8,0)]); seg("run again",[(5,"RIGHT")])
print("  rate changes",ch); exec_off()
if len(sys.argv)>3: sheet(ims,sys.argv[3],9)
