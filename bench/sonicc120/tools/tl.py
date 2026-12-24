"""tl.py state codes secs "taps" [refs]: when each of the original's pictures shows in the patched run (lag in ms, per second and screen)"""
import sys; from play import *
a=sys.argv; ev=eval(a[4]) if len(a)>4 else []; secs=float(a[3])
def rec(cfg,codes):
    m=M(*cfg,None if a[1]=='-' else a[1],codes); o=[]
    def cb(m,t):
        s=m.scr(); s=((s>>2)&0x3f3f3f).astype('u4'); q=np.stack([s>>16&63,s>>8&63,s&63],-1).astype('i2')[:,::4,::4]; o.append((t,q))
    run(m,ev,secs,cb); return o
A=rec((1,1),None if a[1] not in('-',) else 'vx.txt'); B=rec((0,4),a[2]); Bt=np.array([t for t,_ in B]); Bq=np.stack([q for _,q in B])
for scr in (0,1):
    L_=[]; last=None; cur=0.0
    for t,q in A:
        if last is not None and (q[scr]==last).all(): continue
        last=q[scr]; w=np.nonzero(np.abs(Bt-t-cur)<1.2)[0]
        if len(w)==0: continue
        d=np.abs(Bq[w,scr]-q[scr]).mean((1,2,3)); j=np.nonzero(d<=d.min()+.02)[0]; k=w[j[np.argmin(np.abs(Bt[w[j]]-t-cur))]]
        lag=Bt[k]-t
        if d.min()<2: cur=.8*cur+.2*lag
        L_.append((t,lag,d.min()))
    out=[]
    for s in range(int(secs)):
        z=[(l,d) for t,l,d in L_ if s<=t<s+1]
        out.append('%d:%+d(%.1f)'%(s,round(1000*np.median([l for l,_ in z])),np.median([d for _,d in z])) if z else '%d:-'%s)
    print(a[1],a[2],'top' if scr==0 else 'bottom',' '.join(out))
