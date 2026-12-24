"""used.py : what is drawn directly (counts of the four lists) and biggest scene list, during a script"""
from state import *
for a in sys.argv[1:]:
    s,_,sc=a.partition(":"); m=M(2,4,s,C_); mx=np.zeros(4,int); big=[0]
    def cb(*x):
        o=m.r(0x020ff568)
        if o: mx[:]=np.maximum(mx,[m.r(o+4*i) for i in (5,8,11,14)])
        big[0]=max(big[0],m.r(D+4*F.index('CURN')))
    f=C.CFUNCTYPE(None,C.c_uint32)(cb); exec_on(0x020564A0); L.wm_cb(f)
    for ks,t in seq(s,sc): m.f(ks,t,2)
    L.wm_cb(None); exec_off(); print(s,'lists +14 +20 +2C +38',mx.tolist(),'biggest record',hex(big[0]),'of 0x6000')
