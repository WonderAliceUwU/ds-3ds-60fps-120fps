# wst.py STATE KEYS PC LR: registers and stack when PC runs with that lr
from wm import *
import sys
CO=S+"/../../../games/ben10120/codes.txt"
m=M(2,4,state=sys.argv[1],codes=CO); q=k(sys.argv[2]); m.f(q,n=61); PC,LR=(int(x,16) for x in sys.argv[3:5])
@C.CFUNCTYPE(None,U,C.POINTER(U))
def cb(pc,r):
    if (r[14]&~1)==LR&~1: print("M",m.r(0x23c4408),[hex(r[i]) for i in range(12)],m.st(r[13],40)[:14])
exec_on(PC); L.wm_cb(cb); m.f(q,n=2)
