# pos.py STATE KEYS [N]: every place asked (object, who, result) in one step at 120 with the camera of that moment
from wm import *
import sys
CO=S+"/../../../games/ben10120/codes.txt"
m=M(2,4,state=sys.argv[1],codes=CO); q=k(sys.argv[2]); m.f(q,n=int(sys.argv[3]) if len(sys.argv)>3 else 61)
@C.CFUNCTYPE(None,U,C.POINTER(U))
def cb(pc,r):
    mo=m.r(0x23c4408)
    if pc==0x1ffdc40: print("  M",mo,"line",L.wm_r16(m.p,0x4000006),"ask",hex(r[0]),"vt",hex(m.r(r[0])),"from",hex(r[14]),"raw",[hex(m.r(r[0]+x)) for x in(0x44,0x48)],"cam",hex(m.r(0x21d8b0c)))
    elif pc==0x207fa7c: print("  particles")
    elif pc==0x20ccb8c: print("  SCENE call")
exec_on(0x1ffdc40,0x20ccb8c,0x207fa7c); L.wm_cb(cb)
for j in range(2): m.f(q); print("---")
