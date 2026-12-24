"""go2.py from to|- "script" every out.png : like go.py but with the patch at 120 (counts are 1/60 s)"""
import sys; from wm import *
a,b,sc=sys.argv[1:4]; ev=int(sys.argv[4]); C="repo/games/spongebob120/codes.txt"; m=M(2,4,None if a=="-" else a,C); ims=[]; n=0
for it in sc.split():
    it,_,c=it.partition("*"); c=int(c or 1); t=None;ks=0
    if it.startswith("t:"): t=tuple(map(int,it[2:].split(",")))
    elif it!="_": ks=k(it)
    for _ in range(c):
        m.f(ks,t,2 if m.now==2 else 1); n+=1
        if n%ev==0: ims.append(m.scr())
if b!="-": m.save(b)
print(n,m.now,[int(x) for x in m.ram[0x3C4000:0x3C4048].view("<u4")]); sheet(ims,sys.argv[5],8)
