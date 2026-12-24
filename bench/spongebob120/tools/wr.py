import sys; src=open("mk.py").read().split("sm=lambda")[0]; sys.argv=["x","menu","22","84"]; exec(src)
m=M(2,4,st,C)
import types
f0=m.f
def f(*a):
    f0(*a); e=m.events()
    for x in e[:40]: print(int(m.ram[D+4:D+8].view("<u4")[0]),"line",x["line"],"pc %x lr %x addr %x val %x"%(x["pc"],x["lr"],x["addr"],x["val"]))
for s,pp,ro in run(m,K,1):
    if s==77: mem_on(0x4000020,0x4000040,3); m.f=f
    if s==83: break
