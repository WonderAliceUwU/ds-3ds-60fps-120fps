from tour import *
from sym import sym
c=S+"/%s_all.txt"%G; a,z=sym(["m_calc","oc_sent"])
def cost(n,x):
    st,seq=SC[n]; m=M(2,x,st,c); m.f(n=6); exec_on(a,z); d=[]; v0=m.r(0x023CE01C); a0=m.r(0x023CE014)
    for k_,t,s in seq: m.f(k_,t,2*s)
    t0=None
    for e in m.events():
        if e['pc']==a: t0=int(e['line'])
        elif t0 is not None: d.append((int(e['line'])-t0)%263); t0=None
    exec_off(); tot=(m.r(0x023CE01C)-v0)//2
    print(f"{n} x{x}: work lines mean {np.mean(d):.1f} p99 {np.percentile(d,99):.0f} max {max(d)}; half-way pictures {m.r(0x023CE014)-a0} of {tot} steps",flush=True)
def ram(n):
    st,seq=SC[n]; m=M(1,1,st)
    for k_,t,s in seq: m.f(k_,t,s)
    print(n,"original leaves the caves' memory at zero:",not m.ram[0x3C4000:0x3E0000].any(),flush=True)
if __name__=="__main__":
    n=sys.argv[1]; cost(n,2); cost(n,4); ram(n)
