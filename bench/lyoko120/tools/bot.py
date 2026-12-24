"""bot.py seed seconds arm9 state... : the same random keys and touches on the original (60) and with the codes (120):
steps per second, pictures, one-refresh flashes, slow seconds, and whether the objects agree at the end"""
from run1 import *
import random,ctypes as C
sm=lambda a:np.stack([((a&0xF8F8F8)>>s&255).reshape(-1,48,4,64,4).mean((2,4)) for s in(16,8,0)],-1)
def play(R,A,s,c,seed,sec):
    rnd=random.Random(seed); m=M(R,A,s,c); m.f(0,None,R*2); N=[0]; f=C.CFUNCTYPE(None,C.c_uint32)(lambda *a:N.__setitem__(0,N[0]+1)); exec_on(0x0202ECA4); L.wm_cb(f)
    q=[];fl=[];new=np.zeros(2,int);slow=[];ims=[];k_=0;t=None;left=0;ls=0;pc=0
    for i in range(sec*60):
        if left==0:
            c_=rnd.random(); left=rnd.choice((4,8,20,40)); t=None; k_=0
            if c_<.55: k_='+'.join(rnd.sample(['UP','UP','LEFT','RIGHT','DOWN','A','B','X','Y'],rnd.choice((1,2))))
            elif c_<.65: t=(rnd.randrange(8,248),rnd.randrange(8,184)); left=4
            elif c_<.70: k_='START'; left=4
        left-=1
        for _ in range(R):
            m.f(k_,t); a=m.scr(); pc+=1; q.append((sm(a),a))
            if len(q)>1: new+=(a!=q[-2][1]).any((1,2))
            if len(q)>3: q.pop(0)
            if len(q)==3:
                for z in(0,1):
                    x,y,w=[v[0][z] for v in q]; xz=np.abs(x-w).mean(); e=min(np.abs(y-x).mean(),np.abs(y-w).mean())
                    if e>2 and e>1.6*xz: fl.append((round(i/60,2),z,round(float(e),1),round(float(xz),1))); ims+=[v[1] for v in q] if len(ims)<36 else []
        if i%60==59:
            if N[0]-ls<57: slow.append((i//60,N[0]-ls))
            ls=N[0]
    L.wm_cb(None); exec_off(); m.events(); o={}
    for s_,e,ty in els(m): o[(e,ty)]=words(m,e+(0x38 if ty==0 else 0),12).tolist()
    print(s,'orig' if not c else 'codes','x%d'%A,'refresh',m.now,'steps',N[0],'of',sec*60,'pictures',pc,'new',new.tolist(),'flashes',len(fl),fl[:6],'slow s',slow[:8],flush=True)
    if ims and c: sheet(ims,f'o/bot_{s}_{A}.png',9)
    return N[0],o
if __name__=="__main__":
    seed,sec,A=map(int,sys.argv[1:4])
    for s in sys.argv[4:]:
        n,a=play(1,A,s,None,seed,sec); n2,b=play(2,A,s,C_,seed,sec)
        print('   objects',len(a),len(b),'same at the end',sum(b.get(k_)==v for k_,v in a.items()),flush=True)
