exec(open("sra/st.py").read())
import collections
T=collections.Counter()
for st in sys.argv[1:]:
    m=SM(st); m.f("RIGHT",n=100); L.wm_evclr(); exec_on(0x2081d34,0x2080b5c,0x208067c,0x20815d0)
    for i in range(12): m.f("RIGHT+A" if i%2 else "LEFT",n=12)
    exec_off()
    for e in m.events():
        p,l=int(e["pc"])&~1,int(e["lr"])
        if 0x20815d0<=l<0x2082700 or 0x2035700<l<0x2036500 or (p==0x20815d0 and l==0x20720c8): continue
        T[(st if 0 else "",hex(p),hex(l))]+=1
print(T.most_common(40))
