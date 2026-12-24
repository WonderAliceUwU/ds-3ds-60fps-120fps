from wm import *
import sys,zlib
# flow.py throw|bat|fight : from power-on (or a state) with display and ARM9 on automatic, as on the player's console. A line per 2 seconds
w=sys.argv[1]; m=M(0,0,None if w in('throw','bat') else w,CODES); steps=[0]; T=[0.0]; ims=[]; rows=[]; acc=dict(s=0,p=0,b=0,n=0,hz=[],ty=set(),t=0.0); prev=[0,0]
@C.CFUNCTYPE(None,C.c_uint32,P)
def cb(pc,r): steps[0]+=1
exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P)); last=[0]
def f(k_=0,t=None,sec=0.0):
    end=T[0]+sec
    while T[0]<end-1e-6:
        m.f(k_,t); d=1/(59.8261*m.now); T[0]+=d; a=m.scr(); acc['n']+=1; acc['t']+=d; acc['hz'].append(m.now)
        for j,q in enumerate('pb'):
            h=zlib.crc32(a[j].tobytes()); acc[q]+=h!=prev[j]; prev[j]=h
        acc['ty'].add(m.r(0x020C1AFC+12)&255)
        if acc['t']>=2:
            ims.append(a); rows.append('%5.1fs %s type %s steps/s %.0f pictures/s top %.0f bottom %.0f'%(T[0],'120' if min(acc['hz'])==2 else '60' if max(acc['hz'])==1 else 'mix%d%%'%(100*np.mean(np.array(acc['hz'])==2)),sorted(acc['ty']),(steps[0]-last[0])/acc['t'],acc['p']/acc['t'],acc['b']/acc['t'])); last[0]=steps[0]; acc.update(s=0,p=0,b=0,n=0,hz=[],ty=set(),t=0.0)
def key(k_,w_=1.3): f(k(k_),None,.2); f(0,None,w_)
def tap(x,y,w_=1.3): f(0,(x,y),.17); f(0,None,w_)
def swipe(w_=1.0,x=128,v=8):
    for i in range(16): f(0,(x,165-i*v),1/59.83)
    f(0,None,w_)
if w in('throw','bat'):
    f(0,None,8); key('START',1.8); key('START',2.8); key('A',2.8); key('A',4.8); tap(0x48,0x30,18); tap(125,180,1.8); key('A',3.5)
    if w=='throw': key('A',3.4); key('A',1.7); tap(84,161,2.3); key('A',10); [key('A') for _ in range(4)]; f(0,None,1); swipe(8)
    else: key('RIGHT'); key('RIGHT',1.7); key('A',3.4); key('A',2.4); tap(84,161,1.7); key('A',6); key('A',2.4); tap(84,161,1.7); key('A',12); m.save('c_bat')
else:
    n=int(sys.argv[2])
    for i in range(n):
        q=i%4
        if q==0: key('A',.8)
        elif q==1: tap(238,48,.8)
        elif q==2: key('A',.8)
        else: swipe(.7,128+(i//4*13)%31-15)
print('\n'.join(rows)); sheet(ims[-(int(sys.argv[3]) if len(sys.argv)>3 else 30):],f'o/fl_{w}.png',10)
