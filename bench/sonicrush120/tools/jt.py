"""jt.py state arm9: host CPU per emulated second in the JIT, original / old codes / new codes"""
from wm import *
from scan import rk
import sys,random,time
for c,ref in ((None,1),("old_codes.txt",0),("repo/games/sonicrush120/codes.txt",0)):
    m=M(ref,int(sys.argv[2]),state=sys.argv[1],codes=c); r=random.Random(7); i=0
    while m.t<3: m.f("RIGHT")
    t=time.process_time(); t0=m.t
    while m.t<13:
        if i%40==0:key=rk(r,0)
        m.f(key); i+=1
    print(sys.argv[1:],c and c[:9],"host ms per second %.0f"%(1e3*(time.process_time()-t)/(m.t-t0)))
