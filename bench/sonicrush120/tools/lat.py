"""lat.py state key [CODES file]: ms from the press to the start of the first picture that shows it, 16 phases over one step"""
from wm import *
import sys,os
z,key=sys.argv[1],sys.argv[2]; CF=os.environ.get("CODES","repo/games/sonicrush120/codes.txt"); base=os.environ.get("BASE","")
N=24;F=1000/59.8260982880808
def go(ref,a,c):
    m=M(ref,a,state=z,codes=CF if c else None)
    while m.t<14: m.f(base)
    m.f(base); m.save(f"lat_{os.getpid()}"); T=F/m.now; now=m.now; q=[]
    def run(p):   # p = ms after the start of this frame
        m.load(f"lat_{os.getpid()}"); out=[]
        for i in range(N):
            down=p is not None and i*T>p
            if p is not None and 0<=p-i*T<T: L.wm_keyat(max(1,int((p-i*T)/T*263)),k(base)|k(key))
            m.f(k(base)|(k(key) if down else 0)); out.append(m.scr())
        return out
    b=run(None)
    for i in range(16):
        p=(i+.5)*F/16+4*F; x=run(p); d=[j for j in range(N) if j>=4 and (x[j]!=b[j]).any()]
        q.append(d[0]*T-p if d else None)
    return q,now
for n,v in [x for x in (("original x1",(1,1,0)),("original x2",(1,2,0)),("original x4",(1,4,0)),("120 x1",(0,1,1)),("120 x2",(0,2,1)),("120 x4",(0,4,1))) if x[0][:3]=="120" or os.environ.get("O")]:
    q,now=go(*v); g=[x for x in q if x is not None]; print(z,key,n,"mean %.1f min %.1f max %.1f"%(np.mean(g),min(g),max(g)) if g else "none",len(g))
os.remove(f"st/lat_{os.getpid()}.mln")
