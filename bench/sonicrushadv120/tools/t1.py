# first check: does it run, how many pictures, is main RAM the same as the original after each step
exec(open("sra/st.py").read())
CO=os.environ.get("CODES","<repo>/games/sonicrushadv120/codes.txt")
for st in sys.argv[1:]:
    m=SM(st,refresh=0,arm9=int(os.environ.get("A9","4")),codes=CO); q=None; n=d=0; t0=m.t; r=[]; c0=m.r(0x213d1bc); v0=m.r(0x27ffc3c)
    for i in range(360):
        m.f("RIGHT" if i<240 else "RIGHT+A" if i%40<20 else "RIGHT"); s=m.scr()
        if i>=120:
            n+=1; d+=bool((s!=q).any()); r.append(("A" if (s[0]!=q[0]).any() else "-")+("B" if (s[1]!=q[1]).any() else "-"))
        q=s
    print(st,"rate",m.now,"new pictures %d/%d"%(d,n),"steps",m.r(0x213d1bc)-c0,"vb",m.r(0x27ffc3c)-v0,"t %.2f"%(m.t-t0),"HZ/REC/VALID/MIX",[m.r(0x23B2000+4*j) for j in(1,2,6,7)],"PEAK",m.r(0x23b2000+4*24),"ground",m.r(0x23b2000+4*27),flush=True)
    m.shot("sra/t1_%s.png"%st)
