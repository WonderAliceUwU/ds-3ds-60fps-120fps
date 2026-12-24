"""pace.py state seed steps arm9: VBlanks (at 120 Hz) used by the same steps, old codes / new codes; and host seconds"""
from wm import *
from scan import rk
import sys,random,time
z,seed,N,a=sys.argv[1],*map(int,sys.argv[2:5])
def go(p):
    m=M(0 if p else 1,a,state=z,codes=p); exec_on(0x02000BAC); L.wm_evclr(); r=random.Random(seed); s=0;keys=[]
    for i in range(N+1):
        if i%20==0:key=rk(r,0)
        keys.append(key)
    t=time.process_time(); v=None
    while s<N:
        m.f(keys[s]); s+=len(m.events()); 
    v=m.r(0x027FFC3C); return v,round(time.process_time()-t,2)
a_=go("old_codes.txt"); o_=go(None); b_=go("repo/games/sonicrush120/codes.txt")
print(z,"seed",seed,"x%d"%a,N,"steps; new - old VBlanks",b_[0]-a_[0],"VBlanks: original x2",2*o_[0],"old",a_[0],"new",b_[0])
