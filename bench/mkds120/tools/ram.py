# RAM at every step, buttons by step: A against B (version = orig|old|new, ARM9 speed)
import sys,ctypes;sys.path.insert(0,'tools')
import wm; from wm import *
import numpy as np
S='<temp>/'
def run(st,ver,x,secs):
    codes={'orig':None,'old':S+'old.txt','new':True}[ver]
    m=M('mkds120',1 if ver=='orig' else 2,x,st,codes); snaps=[];n=[0]
    K=['A','A+RIGHT','A+R+RIGHT','A+R+LEFT','A+LEFT','A+L']
    ka=lambda i: wm.keys(K[(i//37)%6] if i>200 else 'A')
    def hook(pc,regs):
        snaps.append(m.ram.view('<u4').copy() if FULL else pick(m)); L.wm_keys(m.p,ka(n[0]),-1,-1); n[0]+=1
    cb=CALLBACK(hook); exec_on(0x0203A0DC); L.wm_cb(ctypes.cast(cb,ctypes.c_void_p))
    r=1 if ver=='orig' else 2
    for _ in range(int(secs*60*r)): m.f(ka(max(n[0]-1,0))); wm.events()
    hooks_off(); return snaps
def pick(m):
    w=m.ram.view('<u4'); k=(int(w[0x17ACF8//4])-0x2000000)//4; c=(int(w[0x17AA4C//4])-0x2000000)//4; s=(int(w[0x1755FC//4])-0x2000000)//4
    K=w[k:k+8*0x5A8//4].copy().reshape(8,-1); K[:,:0x11]=0; K[:,0x144//4:0x150//4]=0; K[:,0x384//4]=0
    return np.r_[K.ravel(),w[c:c+0xA8//4],w[s:s+0x4A0//4]].copy()
st,a,xa,b,xb,secs=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),float(sys.argv[6]); FULL=len(sys.argv)>7
A=run(st,a,xa,secs);B=run(st,b,xb,secs); N=min(len(A),len(B)); bad=[i for i in range(N) if (A[i]!=B[i]).any()]
mask=np.zeros(len(A[0]),int)
for i in bad: mask+=A[i]!=B[i]
print(st,a,xa,b,xb,'steps',len(A),len(B),'unequal',len(bad),bad[:4],end=' ')
w=np.nonzero(mask)[0]
if FULL:
    r=[]
    for x in w:
        x=int(x)*4+0x2000000
        if r and x-r[-1][1]<=0x400: r[-1][1]=x
        else: r.append([x,x])
    print([f'{p:X}-{q:X}' for p,q in r if not 0x21CA000<=p<0x21DB000][:40])
else: print([(hex(int(x)*4),int(mask[x])) for x in w[:8]])
