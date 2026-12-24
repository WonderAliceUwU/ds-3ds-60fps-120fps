# halves lost, by ARM9 speed; and the same real pictures as the original at that speed? python lost.py arm9 state...
exec(open("sra/st.py").read()); import random
CO="<repo>/games/sonicrushadv120/codes.txt"
a=int(sys.argv[1]); D=0x23b2000; tot=lost=0; per=[]
for st in sys.argv[2:]:
    m=SM(st,0,a,CO); r=random.Random(7); q=None; n=d=0; c0=m.r(0x213d1bc); v0=m.r(0x27ffc3c)
    for i in range(600):
        if i%30==0: key=r.choice(["RIGHT","RIGHT","RIGHT+A","RIGHT+X","RIGHT+B","LEFT","A","DOWN",""])
        m.f(key); s=m.scr()
        if i>10: n+=1; d+=bool((s!=q).any())
        q=s
    st_=m.r(0x213d1bc)-c0; vb=m.r(0x27ffc3c)-v0
    per.append((st,d*100//n,st_*200//vb))
print("x%d"%a,"pictures different % / steps on time %",*("%s %d/%d"%p for p in per),flush=True)
