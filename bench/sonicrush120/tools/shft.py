from cmp import *
z,cut,at=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); out={}
K=mask(); K[0x7D000//4:0x7F800//4]=False; K[0x83000//4:0x87CB0//4]=False
for v in ("o","n"):
    r=random.Random(int(os.environ.get("SEED","11")));keys=[]
    for i in range(at+12):
        if i%20==0:key=rk(r,0)
        k2=key
        if i%150==75: j=r.choice(["START","START","SELECT","L","X","A",""])
        if i%150 in range(75,79) or i%150 in range(110,114) and j=="START": k2=k(j)
        keys.append(k2 if i<cut else 0)
    m=M(*{"o":(1,2),"n":(0,4)}[v],state=z,codes=C if v=="n" else None)
    exec_on(AT);L.wm_cb(C_.cast(snap,C_.c_void_p));HIT[1]=np.frombuffer(m.ram,"<u4");S_=[]
    for i in range(at+12):
        n=step(m,keys[i]); 
        if i>=at: S_.append(SN.copy())
    out[v]=S_
for off in range(-5,6): 
    d=(out["o"][5+off]!=out["n"][5])&K; print(off,int(d.sum()),[hex(0x2000000+4*int(x)) for x in np.nonzero(d)[0][:6]])
