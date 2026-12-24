exec(open("sra/st.py").read())
import numpy as np
m=SM("map"); m.t=0
def press(key,t):
    e=m.t+.1
    while m.t<e: m.f(key)
    e=m.t+t
    while m.t<e: m.f(0)
mem_on(0x2139400,0x2139500,1)
press("A",3); press("START",1.5)
for i in range(5): press("START",1)
ev=m.events(); mem_off(); seen={}
for e in ev:
    k_=(int(e["pc"]),int(e["addr"])); seen[k_]=(int(e["val"]),int(e["lr"]))
for k_,v in sorted(seen.items(),key=lambda q:q[0][1]): print(hex(k_[1]),"pc",hex(k_[0]),"val",hex(v[0]),"lr",hex(v[1]))
print([hex(m.r(0x2139454+4*j)) for j in range(16)],"state",m.r(0x213947C))
