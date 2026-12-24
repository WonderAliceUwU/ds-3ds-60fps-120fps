from rec import *
import sys
m=M(1,2,sys.argv[1],"heap.txt"); m.f("LEFT",n=6)
exec_on(0x1fff1dc); m.f("LEFT",n=2)
CB2=CB
out=[]
def cb(pc,r):
    out.append((r[1],r[2],m.st(r[13],40)[:12]))
c=CB(cb); L.wm_cb(C.cast(c,P)); m.f("LEFT",n=2); L.wm_cb(None)
last=None
for a,n,s in out:
    k=' '.join(x[2:] for x in s if int(x,16)<0x2110000)
    if not 0x23bcd80<=a<0x23bcd80+0xC000 or 1: print(hex(a),n,k)
