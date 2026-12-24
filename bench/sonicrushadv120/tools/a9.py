exec(open("sra/st.py").read())
import collections
T=collections.Counter()
for st in sys.argv[1:]:
    m=SM(st); m.f("RIGHT",n=150); L.wm_evclr(); exec_on(0x208067c,0x2080b5c,0x207d578,0x20805f0)
    for i in range(5): m.f("RIGHT+A",n=8)
    exec_off(); cur=None; c=collections.Counter()
    for e in m.events():
        p,l=int(e["pc"])&~1,int(e["lr"])
        if p==0x207d578: c[("entry",hex(l) if l not in(0x2080a28,) and not 0x2080b5c<=l<0x2081300 else "in")]+=1
        else: c[(hex(p),hex(l),"stack" if int(e["r0"])>=0x27e0000 else "")]+=1
    T.update(c)
for k_,v in T.most_common(60): print(v,k_)
