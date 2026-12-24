"""evs.py state secs: every message posted (kind, code, arg) with its poster, while hunting"""
import endm,sys
from cmpa import *
import dz
of=M.f; C=[0]; seen={}
def f(self,k=0,t=None,n=1):
    if not C[0]: exec_on(0x01FFD124)
    of(self,k,t,n); C[0]+=n
    for q in events():
        p=int(q['r0']); a=[self.r(p+4*i) for i in range(3)]
        x=(dz.fn(int(q['lr'])),q['r0'] if 0 else 0)
        key=(int(q['lr']),); seen[key]=seen.get(key,0)+1
        if seen[key]<3: print('   %.1f'%(C[0]/60),'post from %08X in %08X'%(q['lr'],dz.fn(int(q['lr'])) or 0),['%X'%v for v in a])
M.f=f

endm.run(sys.argv[1],float(sys.argv[2]),None)
