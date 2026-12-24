"""long.py state seed seconds [arm9]: random keys with pauses; is the game alive, images/s, steps on time"""
from wm import *
from scan import rk
import sys,random
C="repo/games/sonicrush120/codes.txt"; D=0x023B1800
z,seed,sec=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);a=int(sys.argv[4]) if len(sys.argv)>4 else 4
m=M(0,a,state=z,codes=C); r=random.Random(seed); i=0; ch=np.zeros(2); at120=0; p=m.scr(); still=0;worst=0; clk=0; sv=0; bad=0; lastsv=-1
while m.t<sec:
    if i%40==0:
        key=rk(r,0)
        if r.random()<.06:key=k(r.choice(["START","SELECT","L","A","A","START"]))
    m.f(key); i+=1
    if m.now==2:
        at120+=1; q=m.scr(); d=(q!=p).any((1,2)); ch+=d; p=q
        s=m.r(D+32); still=0 if s!=lastsv else still+1; lastsv=s; worst=max(worst,still) if m.r(D+8) else worst
    else: still=0
print(z,"seed",seed,"x%d"%a,"at 120 Hz %d%%"%(100*at120/i),"images/s",(ch/at120*119.65).round(),"longest frames without a step",worst,"overflow",m.r(D+44))
if len(sys.argv)>5:m.shot(f"long_{z}.png")
