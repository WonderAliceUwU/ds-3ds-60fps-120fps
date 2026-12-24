# skip.py: different 3D pictures a step, and how far the kart's body jumps, by ARM9 clock
from geom import *
def go(j):
    c,v=j; name,tag=(c.split("+")+[""])[:2]; tag="_"+tag if tag else ""
    r=geom("sk"+c,state(name if name in list(MODES)+["ghost","replay"] else "gp "+name),f"{S}keys_{name}{tag}.txt",v,5,30)
    new=[1]+[int(not np.array_equal(a[2],b[2])) for a,b in zip(r,r[1:])]; 
    dt=np.diff(np.array([x[0] for x,n in zip(r,new) if n])); n=len(set(x[1] for x in r))
    return f"{c:18}{v:7} pictures a second {sum(new)/(r[-1][0]-r[0][0]):.1f}, steps {n/(r[-1][0]-r[0][0]):.2f}/s, gaps of 2 refreshes or more {int((dt>.012).sum())}"
for x in each(go,[(c,v) for c in sys.argv[1:] for v in("120","120 x2","120 x1")],2): print(x)
