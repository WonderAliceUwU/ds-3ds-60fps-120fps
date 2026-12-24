exec(open("sra/st.py").read())
import collections
for st in sys.argv[1:]:
    m=SM(st); m.f(0,n=40); L.wm_evclr(); mem_on(0x04000400,0x04000600,1); m.f("RIGHT",n=6); mem_off(); ev=m.events(); c=collections.Counter()
    for e in ev:
        p,l=int(e["pc"]),int(e["lr"])
        if p==0x20d3794 or (p==0x20e7830 and l==0x20d379c) or 0x20e1900<=p<0x20e1b40: continue
        c[(hex(p),hex(l),hex(int(e["addr"])))]+=1
    print(st,len(ev)//6,"other",c.most_common(8),flush=True)
