"""layers.py state warm keys n: in a scrolling room, does what stands still in the world move with the background in every
picture? World place = sprite's place on the screen + scroll of the layer, both as drawn, for original and 120."""
from half import *
s,warm,key,n=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
def shift(a,b,box):
    y0,y1,x0,x1=box; best=None
    for d in range(-8,9):
        if x0+d<0 or x1+d>256: continue
        e=(a[y0:y1,x0:x1]!=b[y0:y1,x0+d:x1+d]).mean()
        if best is None or e<best[0]: best=(e,d)
    return best[1]
for R,c in((1,None),(2,C_)):
    m=M(R,4,s,c); m.f(0,None,2*R)
    for ks,t in seq(s,warm): m.f(ks,t,R)
    pr=None;bgs=[];sp={}
    for i in range(n*R):
        m.f(key); a=m.scr()[1]; o=m.oam.view('<u2').reshape(-1,4)[128:]
        if pr is not None: bgs.append(shift(pr,a,(4,60,16,170)))
        for j,x in enumerate(o):
            if (x[0]&0x300)!=0x200: sp.setdefault(int(x[2]),{})[i]=int(x[1]&511)
        pr=a
    pos=np.concatenate([[0],np.cumsum(bgs)]); print('R',R,'background steps',np.bincount(np.abs(bgs)),'way',pos[-1])
    for t_,d in sp.items():
        if len(d)<n*R*0.8: continue
        w=np.array([d[i]-pos[i] for i in d]); x=np.array(list(d.values()))
        print('   sprite',t_&1023,'on screen',x[0],x[-1],'against the background',w.min()-w[0],w.max()-w[0],'changes',int((np.diff(w)!=0).sum()))
