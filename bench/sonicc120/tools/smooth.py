"""smooth.py state codes secs taps : for both screens at 120: back-steps (picture n+2 nearer to n than n+1 is), evenness of the change, against the original's"""
import sys; from play import *
a=sys.argv; ev=eval(a[4]) if len(a)>4 else []
def go(cfg,codes):
    m=M(*cfg,a[1],codes); o=[]
    def cb(m,t):
        s=m.scr(); o.append(np.stack([s>>16&255,s>>8&255,s&255],-1).astype('i2')[:,::2,::2])
    run(m,ev,float(a[3]),cb); return o
for nm,o in (('orig',go((1,1),None)),('120',go((0,4),a[2]))):
    for s in (0,1):
        P=[o[0][s]]
        for q in o[1:]:
            if (q[s]!=P[-1]).any(): P.append(q[s])
        if len(P)<5: print(a[1],nm,'top' if s==0 else 'bottom','pictures',len(P)); continue
        d=lambda x,y: float(np.abs(x-y).mean()); D1=np.array([d(P[i],P[i+1]) for i in range(len(P)-1)]); D2=np.array([d(P[i],P[i+2]) for i in range(len(P)-2)])
        back=float((D2<np.minimum(D1[:-1],D1[1:])*.8).mean()); al=float(np.median(np.abs(D1[1:]-D1[:-1])/(D1[1:]+D1[:-1]+1e-6)))
        print(a[1],nm,'top' if s==0 else 'bottom','pictures',len(P),'back-steps %.1f%%'%(100*back),'step med %.3f p99 %.3f max %.3f'%(np.median(D1),np.percentile(D1,99),D1.max()),'alternation %.2f'%al)
