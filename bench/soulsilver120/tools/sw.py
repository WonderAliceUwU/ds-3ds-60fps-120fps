from lk import *
for st,ks,secs in (("party","1:30,20:.1 2:205,38:.1 4:RIGHT:.1 5:RIGHT:.1",7),("dex","0.5:128,170:.1 2:DOWN:1 4:A:.1",7),("gear","1:24,182:.1",4),("bm0","0.5:215,170:.1 2:30,60:.1",5),("bm0","0.5:40,175:.1",4),("save","",2)):
    m=M(1,4,st); g=keyfn(ks); exec_on(0x02026E50); exec_on(0x02008120); exec_on(0x0201543C); C={}; seq=[]
    while m.t<secs:
        m.f(*g(m.t))
        for e in m.events():
            k={0x02026E50:"swap",0x02008120:"sprites",0x0201543C:"particles"}.get(int(e["pc"])&~1); 
            if k: C.setdefault((k,hex(e["lr"])),[round(m.t,1),0]); C[k,hex(e["lr"])][1]+=1; seq.append(k)
    exec_off(); print(st,ks,C,seq[-6:])
