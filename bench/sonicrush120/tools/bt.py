from wm import *
import sys
C="repo/games/sonicrush120/codes.txt"; D=0x023B1800
a=int(sys.argv[1]); m=M(0,a,codes=C); out=[];log=[]
def play(sc,shot=1.0):
    for sec,key in sc:
        t=m.t+sec
        while m.t<t:
            m.f(key)
            if not log or log[-1][1]!=m.now: log.append((round(m.t,2),m.now,m.r(D+4)))
            if int(m.t/shot)!=int((m.t-1/70)/shot) and (not out or m.t-out[-1][0]>.6): out.append((m.t,m.scr()))
B=[(8,""),(.1,"START"),(1.9,""),(.1,"START"),(1.9,"")]+[(.1,"A"),(1.9,"")]*4+[(.1,"A"),(3,"")]
play(B,2); n0=len(out)
play([(.1,"LEFT"),(1.5,""),(.1,"A"),(1,""),(.1,"LEFT"),(.4,""),(.1,"A"),(14,""),(3,"RIGHT"),(.1,"START"),(1.5,""),(.1,"DOWN"),(.3,""),(.1,"A"),(1,""),(.1,"A"),(8,"")],2)
play([(.1,"A"),(8,"")],2)
play([(.3,"L+R+START+SELECT"),(9,""),(.1,"START"),(2,"")],2)
print("x%d"%a,"rate changes",log); sheet([x[1] for x in out],f"bt{a}.png",14)
