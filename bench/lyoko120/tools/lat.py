"""lat.py state key warm : ms from pressing (at any moment of a refresh) to the start of the first picture that shows it"""
from wm import *
import sys
C_=S+"/repo/games/lyoko120/codes.txt"
def go(st,key,warm,R,A,codes):
    base=M(R,A,st,codes); base.f(0,None,warm*R); p=S+f"/o/_lat{os.getpid()}.mln"; base.save(p); base.save(p)
    ref=M(R,A,p,codes); a=[]
    for i in range(10*R): ref.f(); a.append(ref.scr())
    out=[]
    for at in range(R):
        for ln in (0,66,132,197,250):
            m=M(R,A,p,codes); m.f(0,None,at) if at else None
            for i in range(at,10*R):
                if i==at: L.wm_keyat(ln,k(key)); m.f(0)
                else: m.f(key)
                if (m.scr()!=a[i]).any(): out.append((i+1-at-ln/263)*1000/59.826/R); break
            else: out.append(None)
    os.remove(p); return out
st,key,warm=sys.argv[1],sys.argv[2],int(sys.argv[3])
for n,R,A,c in(('original x1',1,1,None),('original x4',1,4,None),('codes x4',2,4,C_),('codes x2',2,2,C_)):
    o=go(st,key,warm,R,A,c); v=[x for x in o if x is not None]
    print(st,key,n,'mean %.1f'%np.mean(v) if v else 'none','min %.1f max %.1f'%(min(v),max(v)) if v else '',len(v),'of',len(o))
