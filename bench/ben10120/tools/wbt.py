# wbt.py STATE SEED ADDR STEP REFRESH: stack of the writers of a word at a step
from exact import *
st,seed,a,sp_,R=sys.argv[1],int(sys.argv[2]),int(sys.argv[3],16),int(sys.argv[4]),int(sys.argv[5])
keys=script(seed,sp_+3); m=M(R,1 if R==1 else 4,state=st,codes=CO if R==2 else None); cnt=[0]; last=[0]
@C.CFUNCTYPE(None,U,C.POINTER(U))
def cb(pc,r):
    if pc&~1==0x204027c: cnt[0]+=1; return
    if cnt[0]==sp_+1 and r[0]and pc&~1==0x1ffe1e4 or 0:
        pass
exec_on(0x0204027c); L.wm_cb(cb); 
while cnt[0]<=sp_: m.f(keys[cnt[0]])
L.wm_exec_off()
# single out: hook exec on the writer
WR=int(sys.argv[6],16); LR=int(sys.argv[7],16)
@C.CFUNCTYPE(None,U,C.POINTER(U))
def cb2(pc,r):
    if (r[14]&~1)==LR&~1 : print("sp",hex(r[13]),"r0",hex(r[0]),"r1",hex(r[1]),m.st(r[13],60))
exec_on(WR); L.wm_cb(cb2); m.f(keys[sp_]); 
