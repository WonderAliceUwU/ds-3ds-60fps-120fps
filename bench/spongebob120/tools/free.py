import sys; from wm import *
import glob
# main RAM words equal across states and equal to 0 / never written: list big zero runs common to all states
A=None
for st in sys.argv[1:]:
    m=M(1,2,st); m.f(0,n=5); r=m.ram.view('<u4').copy(); z=(r==0)
    A=z if A is None else A&z
    print(st,[hex(m.r(0x27ffda0+4*i)) for i in range(18)])
i=0;runs=[]
d=np.diff(np.concatenate([[0],A.astype(int),[0]])); s=np.where(d==1)[0]; e=np.where(d==-1)[0]
for a,b in zip(s,e):
    if (b-a)*4>=0x1000: print(hex(0x2000000+a*4),hex(0x2000000+b*4),hex((b-a)*4))
