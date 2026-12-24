from tour import *
import collections
for n in sys.argv[1:]:
    st,seq=SC[n]; m=M(1,4,st); c=collections.Counter(); mag=collections.Counter(); prev=m.pal.view('<u2').copy()
    mem_on(0x05000000,0x05000800,1); mem_on(0x0400006C,0x04000070,1); mem_on(0x0400106C,0x04001070,1); mem_on(0x04000050,0x04000056,1); mem_on(0x04001050,0x04001056,1)
    for keys,touch,steps in seq:
        for _ in range(steps):
            m.f(keys,touch); p=m.pal.view('<u2').copy()
            if (p!=prev).any():
                q=p!=prev; d=max(int(np.abs((p[q]>>s&31).astype(int)-(prev[q]>>s&31)).max()) for s in(0,5,10)); mag[min(d,16)]+=1
            prev=p
            for e in m.events():
                sv=[m.sp(e['sp']+4*i) for i in range(0)]
                c[(hex(int(e['pc'])),hex(int(e['lr'])),hex(int(e['addr'])>>9<<9),'V' if e['line']>=192 else 'd')]+=1
    mem_off(); print(n,"palette step size:",sorted(mag.items())); [print("   ",k,v) for k,v in c.most_common(14)]
