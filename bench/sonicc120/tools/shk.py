"""shk.py codes secs : walking in 4 directions from several places; back-steps of the lower screen original / x4@60 / 120, and end positions"""
import sys; from play import *
codes,secs=sys.argv[1],float(sys.argv[2])
def go(cfg,c,st,tc):
    m=M(*cfg,st,c); o=[]
    def cb(m,t):
        s=m.scr()[1]; s=np.stack([s>>16&255,s>>8&255,s&255],-1).astype('i2')[::2,::2]
        if not o or (o[-1]!=s).any(): o.append(s)
    run(m,[(.1,tc,secs-.1)],secs,cb); d=lambda x,y: float(np.abs(x-y).mean())
    D1=np.array([d(a,b) for a,b in zip(o,o[1:])]); D2=np.array([d(a,b) for a,b in zip(o,o[2:])]); g=np.minimum(D1[:-1],D1[1:])>1
    return len(o)/secs,100*float((D2<np.minimum(D1[:-1],D1[1:])*.8)[g].mean()) if g.any() else 0,int(np.int32(m.r(0x21ae01c))),int(np.int32(m.r(0x21ae020)))
for st in sys.argv[3:]:
    for tc in ((228,96),(28,96),(128,20),(128,180)):
        r=[go(*x,st,tc) for x in (((1,1),None),((1,4),'vx.txt'),((0,4),codes))]
        print(st,tc,' | '.join('%.0f p/s back %.0f%%'%q[:2] for q in r),'end off (px) %.1f'%(np.hypot(r[2][2]-r[0][2],r[2][3]-r[0][3])/4096),'x4@60 %.1f'%(np.hypot(r[1][2]-r[0][2],r[1][3]-r[0][3])/4096))
