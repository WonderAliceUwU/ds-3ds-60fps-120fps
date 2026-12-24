# bot.py STATE SECS SEED OUT : random walk to the right, saves states every 10 s
from wm import *
import sys,random
st,secs,seed,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
random.seed(seed); m=M(1,1,state=st); ims=[]; i=0; kk=0; left=0; btn=0;bl=0; d="RIGHT"
for i in range(secs*60):
    if left<=0:
        d=random.choices(["RIGHT","LEFT",""],[8,1,1])[0]; left=random.randint(20,120)
    if bl<=0:
        btn=random.choices(["","A","B","Y","X","R"],[3,3,3,4,1,1])[0]; bl=random.randint(4,24)
    left-=1; bl-=1
    ks=k(d)|(k(btn) if btn and bl>2 else 0)
    t=None
    if i%600 in(590,591,592,593): t=(118,170)
    m.f(ks,t)
    if i%120==119: ims.append(m.scr())
    if i%600==599: m.save(f"{out}{i//600}")
sheet(ims,f"{S}/o/{out}.png",10)
