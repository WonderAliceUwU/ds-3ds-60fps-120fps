exec(open("sra/st.py").read())
CO="<repo>/games/sonicrushadv120/codes.txt"
for nm,rf,c,st in(("power-on, codes",0,CO,None),("power-on, no codes",0,None,None),("original",1,None,None),("map, codes",0,CO,"map"),("boss 3, codes",0,CO,"z03")):
    m=SM(st,rf,4,c); m.f(0,n=300); a=m.r(0x213d1bc); b=m.r(0x27ffc3c); t=m.t; rate=set(); q=None; d=0
    for i in range(240): m.f(0); rate.add(m.now); s=m.scr(); d+=q is not None and bool((s!=q).any()); q=s
    print(nm,"rate",rate,"steps/s %.1f vblanks/s %.1f"%((m.r(0x213d1bc)-a)/(m.t-t),(m.r(0x27ffc3c)-b)/(m.t-t)),"reg",m.r(0x4FFFA80),"HZ",m.r(0x23b2004))
