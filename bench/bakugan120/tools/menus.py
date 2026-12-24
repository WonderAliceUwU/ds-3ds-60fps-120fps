from wm import *
import sys,random
# menus.py seed seconds state arm9: a bot that taps and presses at random in the menus; flashes and sheet
seed,sec,st,arm=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],int(sys.argv[4]); R=random.Random(seed)
m=M(0 if arm==0 else 2,arm,st,CODES); T=0; Q=[]; fl=[]; FI=[]; ims=[]; nxt=0; s_=[0]; cur=(0,None); until=nextt=0
@C.CFUNCTYPE(None,C.c_uint32,P)
def cb(pc,r): s_[0]+=1
exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P))
sm=lambda a:np.stack([((a&0xF8F8F8)>>s&255).reshape(-1,48,4,64,4).mean((2,4)) for s in(16,8,0)],-1)
while T<sec:
    if T>=nextt:
        c=R.random(); cur=(1,None) if c<.35 else (R.choice(('LEFT','RIGHT','UP','DOWN')),None) if c<.6 else ('B',None) if c<.64 else (0,(R.choice((25,75,125,170,128,84)),R.choice((180,60,100,140,161)))); until=T+.13; nextt=T+.6
        if st=='h_city' and T<3: cur=(0,(25,180)) if T<1 else (1,None)
    m.f(*(cur if T<until else (0,None))); T+=1/60/m.now; a=m.scr(); Q.append((sm(a),a))
    if len(Q)>3: Q.pop(0)
    if len(Q)==3:
        for s in(0,1):
            x,y,z=[q[0][s] for q in Q]; xz=np.abs(x-z).mean(); e=min(np.abs(y-x).mean(),np.abs(y-z).mean())
            if e>1 and e>1.6*xz:
                fl.append((round(T,2),s,round(float(e),1),round(float(xz),1)))
                if len(FI)<36: FI+= [q[1] for q in Q]
    if T>=nxt: ims.append(a); nxt+=sec/30
print(sys.argv[1:],'steps/s %.1f'%(s_[0]/sec),'flashes',len(fl),fl[:8]); sheet(ims,f'o/me{seed}.png',10)
if FI: sheet(FI,f'o/mf{seed}.png',9)
