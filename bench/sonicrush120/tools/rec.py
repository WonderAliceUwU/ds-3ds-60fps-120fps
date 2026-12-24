"""rec.py: after a very slow step, how many pictures in between are lost, and how long until the late start is back"""
from wm import *
import re
D=0x023B2600; F=re.search(r'FIELDS = """(.*?)"""',open("repo/games/sonicrush120/notes/build_codes.py").read(),re.S)[1].split()
for z,a in (("z11",2),("z11",4),("z61",2),("z61",4),("z53",4)):
    m=M(0,a,state=z,codes="repo/games/sonicrush120/codes.txt"); m.f(k("RIGHT"),n=600); P=D+4*F.index("PEAK"); p0=m.r(P)
    m.w(P,264+100); t=m.t; back=None; miss=0; last=None
    while m.t<t+20:
        m.f(k("RIGHT")); sv=m.r(D+32)
        if sv!=last: miss+=m.r(0x027FFC3C)>sv-1; last=sv
        if back is None and m.r(P)<=p0+8: back=m.t-t
    print(z,"x%d"%a,"lines normally",p0,"steps without picture in between in 20 s:",miss,"late start back after",back and round(back,1),"s")
