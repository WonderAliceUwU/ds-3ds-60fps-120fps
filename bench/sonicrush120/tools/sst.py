"""sst.py codes: a state saved at one rate loaded with the emulator at the other: game steps and Hz in the 5 s after"""
from wm import *
import sys
c=sys.argv[1]; D=0x023B2600
def run(m,sec):
    t=m.t;v=m.r(0x02087CB8);n=0;hz=0;f=0;exec_on(0x02000B5C);L.wm_evclr()
    while m.t<t+sec: m.f(k("RIGHT"));f+=1;hz+=m.now==2;n+=len(m.events())
    exec_off(); return "steps/s %.0f, at 120 %.0f%%"%(n/sec,100*hz/f)
a=M(0,0,state="z11",codes=c); a.f(k("RIGHT"),n=300); a.save("tA"); 
b=M(0,0,codes=c); b.f(0,n=60); print("emulator now",b.now,"stage state saved at",a.now); b.load("tA"); print(" ",run(b,5))
# menu state saved while the menus were at 60 / a state from without codes
b=M(0,0,state="z11",codes=c); b.f(0,n=120); b.load("m_b8"); print("emulator at 120, map state without codes:",run(b,5))
b=M(0,0,state="z11",codes=c); b.f(0,n=60); b.w(D+4,1); print("codes think 60, emulator at",b.now,":",run(b,5))
# the worst case: fresh start still at 60 (first logos), a stage state saved at 120
for n in (2,5,10,20):
    b=M(0,0,codes=c); b.f(0,n=n); w=b.now; b.load("tA"); print("fresh start, emulator at",w,"after",n,"frames:",run(b,5))
