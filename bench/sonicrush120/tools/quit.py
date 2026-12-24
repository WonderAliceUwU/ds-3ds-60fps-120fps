# leave a stage through the pause menu, and go in again
from wm import *
C="repo/games/sonicrush120/codes.txt"; D=0x023B1800
m=M(0,4,state="z11",codes=C); log=[];out=[]
def p(sec,key=0):
    t=m.t+sec
    while m.t<t:
        m.f(key)
        if not log or log[-1][1]!=m.now: log.append((round(m.t,2),m.now))
    out.append(m.scr())
for s,k_ in [(3,"RIGHT"),(.1,"START"),(1,0),(.1,"DOWN"),(.5,0),(.1,"A"),(1,0),(.1,"UP"),(.5,0),(.1,"A"),(4,0),(3,0),(.1,"A"),(3,0),(.1,"A"),(3,0),(.1,"A"),(8,0),(2,"RIGHT")]: p(s,k_)
print(log); sheet(out,"quit.png",10)
