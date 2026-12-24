exec(open("sra/st.py").read())
for z in sys.argv[1:]:
    for a in(1,2,4):
        m=SM(z,1,a); m.f(0,n=60); exec_on(0x207ff2c,0x207ffd8,0x20802b0,0x2080360,0x208019c); L.wm_evclr(); q=None; d=[0,0]; c=m.r(0x213d1bc)
        for j in range(60):
            m.f("RIGHT"); s=m.scr()
            if q is not None:
                for i in(0,1): d[i]+=bool((s[i]!=q[i]).any())
            q=s
        ev=m.events(); exec_off(); n=lambda p:int((ev["pc"]==p).sum())
        print(z,"arm9 x%d"%a,"steps",m.r(0x213d1bc)-c,"handler",n(0x207ff2c),"passed",n(0x207ffd8),"A/B turn",n(0x20802b0),n(0x2080360),"2nd path",n(0x208019c),"changed top/bottom",d,flush=True)
        m.shot("sra/b_%s_%d.png"%(z,a))
