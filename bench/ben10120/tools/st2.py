# st2.py STATE PC: stack when PC runs, original, 3 times
from wm import *
import sys
m=M(1,1); m.load(sys.argv[1]); m.f(0,n=30)
@C.CFUNCTYPE(None,U,C.POINTER(U))
def cb(pc,r): print("l",L.wm_r16(m.p,0x4000006),[hex(r[i]) for i in range(8)],"lr",hex(r[14]),m.st(r[13],70)[:14])
for a in sys.argv[2:]: exec_on(int(a,16))
L.wm_cb(cb); m.f(0,n=4)
