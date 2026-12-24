from tour import *
import collections
m=M(1,4,"field"); c=collections.Counter()
T=(0x02005234,0x02005236,0x02005237,0x0200523A,0x0200523B)
def cb(pc,r):
    st=[m.sp(r[13]+4*i) for i in range(160)]
    w='tasks' if any(x in st for x in(0x02005237,0x0200523B)) else 'logic'
    c[(w,hex(pc),hex(r[0]) if pc!=0x204e824 else '',hex(r[14]))]+=1
cbf=C.CFUNCTYPE(None,U,C.POINTER(U))(cb)
for a in (0x0207d534,0x0204e824,0x02040618): exec_on(a)
L.wm_cb(cbf)
for n in ("card","party"):
    m.load(SC[n][0])
    for k_,t,s in SC[n][1]: m.f(k_,t,s)
[print(k,v) for k,v in c.most_common(24)]
