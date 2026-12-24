# who calls the scroll setter, and whether from the VBlank tasks (0x02005236/0x0200523A in the stack) or from the logic
from wm import *
import collections
m=M(1,4,"menu")
def go(t,seq):
    exec_on(0x02040618); c=collections.Counter()
    cbt=C.CFUNCTYPE(None,U,C.POINTER(U))
    def cb(pc,r):
        st=[m.sp(r[13]+4*i) for i in range(120)]
        w='tasks' if (0x02005237 in st or 0x0200523B in st) else 'logic'
        c[(w,r[0],hex(r[14]),'V' if m.rh(0x04000006)>=192 else 'd')]+=1
    f=cbt(cb); L.wm_cb(f)
    for k_ in seq: m.f(k_,n=5); m.f(n=25)
    exec_off(); print(t); [print("  ",k,v) for k,v in sorted(c.items())]
go("menu",["DOWN"]*4+["UP"]*4)
m.load("xmenu"); go("xmenu",["B","X","DOWN","A","","","","B","","",""])
m.shot("x.png")
