exec(open("sra/st.py").read())
for z in sys.argv[1:]:
    m=SM(z); m.f(0,n=200); q=None
    for j in range(8):
        L.wm_evclr(); mem_on(0x4000000,0x4000070,1); mem_on(0x4001000,0x4001070,1); mem_on(0x4000240,0x400024a,1); mem_on(0x4000304,0x4000306,1); m.f("RIGHT"); ev=m.events(); mem_off(); s=m.scr()
        d=(0,0) if q is None else tuple(int((s[i]!=q[i]).sum()) for i in(0,1)); q=s
        print(z,j,"tog",m.r(0x2143840),m.r(0x2143844),"changed px",d,"DISPCNT",hex(m.r(0x4000000)),hex(m.r(0x4001000)),"cap",[hex(e["val"]) for e in ev if 0x4000064<=e["addr"]<0x4000068],"vramcnt",[(hex(e["addr"])[-3:],hex(e["val"])) for e in ev if 0x4000240<=e["addr"]<0x400024a],"polys",m.r(0x4000604)&0xfff)
