# power-on to the field with the 120 codes, menus open and close, soft reset, back to the title; then 60 Hz with the codes on
from ab import *
c=S+"/%s_all.txt"%G; ok=[]
m=M(2,2,None,c); m.f(n=2600); 
for k_,n in (("START",400),("START",400),("A",300)): m.f(k_,n=12); m.f(n=n)
if G=="white2": m.f("DOWN",n=12); m.f(n=60); m.f("A",n=12); m.f(n=300); m.f("A",n=12)
m.f(n=1800); ims=[m.scr()]; m.f("X",n=12); m.f(n=150); ims.append(m.scr()); print("refresh now",m.now); m.f("B",n=12); m.f(n=150)
v=m.r(0x023CE01C); t=m.r(0x023CE018)
m.f(["L","R","START","SELECT"] if 0 else 0,n=2); m.now
L.wm_frame.restype
key=0x100|0x200|8|4
import wm
KEY["RST"]=key; m.f("RST",n=30); r=m.now; m.f(n=600); ims.append(m.scr()); print("during the reset",r,"after",m.now); m.f(n=2200); m.f("START",n=12); m.f(n=500); ims.append(m.scr())
print("caves alive: turns",m.r(0x023CE018),"A",m.r(0x023CE014),"refresh",m.now); sheet(ims,"see_%s.png"%G,8)
