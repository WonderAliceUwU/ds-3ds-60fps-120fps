# force each scene number from the map; keep a state; scf.py n...
exec(open("sra/st.py").read())
for x in sys.argv[1:]:
    i=int(x); m=SM("map",1,2); m.t=0
    def press(key,t):
        e=m.t+.1
        while m.t<e: m.f(key)
        e=m.t+t
        while m.t<e: m.f(0)
    m.w(0x205cd50,0xE3A00000|i); press("A",3); press("START",1.5); 
    for _ in range(3): press("A",1)
    c=m.r(0x213d1bc); v=m.r(0x27ffc3c); q=None; d=[0,0]
    for j in range(60):
        m.f(0); s=m.scr()
        if q is not None:
            for e in(0,1): d[e]+=bool((s[e]!=q[e]).any())
        q=s
    print("%2d"%i,"steps",m.r(0x213d1bc)-c,"of",m.r(0x27ffc3c)-v,"moves",d,"flags",m.r(0x213d1a0),"wait",m.r(0x213d1b8),"ov",hex(m.r(0x2152960)),hex(m.r(0x2152968)),"disp",hex(m.r(0x4000000)),hex(m.r(0x4001000)),"pow",hex(m.rh(0x4000304)),"polys",m.r(0x4000604)&0xfff,flush=True)
    m.shot("sra/f%02d.png"%i); ssave(m,"f%02d"%i)
