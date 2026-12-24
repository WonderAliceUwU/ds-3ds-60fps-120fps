from ab import *
c=S+"/%s_all.txt"%G; KEY["RST"]=0x30C
for st in ("field","menu"):
    m=M(2,4,st,c); m.f(n=60); mem_on(0x04FFFA80,0x04FFFA84,1); m.f(n=4); a=[(hex(int(e['pc'])),int(e['value']) if 'value' in e.dtype.names else e) for e in m.events()][:3]
    L.wm_evclr(); m.f("RST",n=4); e=m.events(); print(G,st,"before",a,"| reset",[(hex(int(x['pc'])),[int(x[k]) for k in x.dtype.names if k not in('pc','lr')][:4]) for x in e][-4:]); mem_off()
