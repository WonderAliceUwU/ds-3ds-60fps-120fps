"""stuck.py seed arm9 state i0 i1 : the clock's fields at each step (COUNT), each drawing and each wait"""
from run1 import *
import random,ctypes as C
seed,A=int(sys.argv[1]),int(sys.argv[2]); s=sys.argv[3]; i0,i1=int(sys.argv[4]),int(sys.argv[5]); rnd=random.Random(seed); m=M(2,A,s,C_); m.f(0,None,4); left=0;i=0
N={0x0205BC14:'input',0x0202ECA4:'step',0x020564A0:'RENDER',0x020564A4:'draw',0x020571E0:'done'}
def cb(pc,r):
    if i0<=i<i1: print(i,N.get(pc,hex(pc)),'line',m.rh(0x04000006),{n:int(m.r(D+4*F.index(n))) for n in('TICK','SHOWT','STEPT','HALF','GO','PEAK','USEDOK','BEGIN')})
f=C.CFUNCTYPE(None,C.c_uint32,P)(cb); exec_on(0x0205BC14,0x0202ECA4,0x020564A0,0x020564A4,0x020571E0); L.wm_cb(C.cast(f,P))
while i<i1:
    if left==0:
        c_=rnd.random(); left=rnd.choice((4,8,20,40)); t=None; k_=0
        if c_<.55: k_='+'.join(rnd.sample(['UP','UP','LEFT','RIGHT','DOWN','A','B','X','Y'],rnd.choice((1,2))))
        elif c_<.65: t=(rnd.randrange(8,248),rnd.randrange(8,184)); left=4
        elif c_<.70: k_='START'; left=4
    left-=1; m.f(k_,t,2); i+=1
