# play.py STATE STEPS SEED [menu] [R]: a bot by steps, original or 120: flashes (a pixel that jumps and comes back at once), still pictures, scenes, sheet
from exact import *
def touches(seed,n,menu):
    random.seed(seed+999); o=[]; t=None; dl=20
    sp=[(140,40),(140,80),(140,120),(140,160),(24,184),(232,184),(128,184),(128,96),(200,100),(60,100),(40,40)]
    for i in range(n):
        dl-=1
        if dl<=0:
            if t is None: t=random.choice(sp); dl=random.randint(4,8)
            else: t=None; dl=random.randint(20,70) if menu else random.randint(60,260)
        o.append(t)
    return o
def go(st,n,seed,menu,R,cb):
    m=M(R,1 if R==1 else 4,state=st,codes=CO if R==2 else None); ks=script(seed,n)
    if menu:
        random.seed(seed+5); ks=[0]*n
        i=30
        while i<n-10:
            if random.random()<.35: 
                b=k(random.choice(["A","B","UP","DOWN","LEFT","RIGHT","START","A"]))
                for j in range(5): ks[i+j]=b
            i+=random.randint(15,50)
    ts=touches(seed,n,menu); 
    for i in range(n):
        for r in range(R): m.f(ks[i],ts[i]); cb(i,r,m)
    return m
if __name__=="__main__":
    st,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); menu="menu" in sys.argv; R=2 if "120" in sys.argv else 1
    H=[];fl=[];shots=[];sc=[];ch=[0,0]
    lu=lambda a:((a>>16&255)*2+(a>>8&255)*5+(a&255)).astype('i4')>>3
    def cb(i,r,m):
        a=np.stack([lu(x) for x in m.scr()]).reshape(2,12,16,16,16).mean((2,4)); H.append(a)
        if len(H)>5: H.pop(0)
        if len(H)>=3:
            x,y,z=H[-3:]
            for s in(0,1): ch[s]+=(y[s]!=z[s]).any()
            f=((np.abs(y-x)>22)&(np.abs(y-z)>22)&(np.abs(x-z)<11)).sum((1,2))
            for s in(0,1):
                if f[s]>0: fl.append((i,r,s,int(f[s])))
        if i%max(1,n//24)==0 and r==0: shots.append(m.scr())
        v=m.r(m.r(m.r(0x2001004)+0x100)) if m.r(m.r(0x2001004)+0x100)>>24==2 else 0
        if not sc or sc[-1][1]!=v: sc.append((i,v))
    m=go(st,n,seed,menu,R,cb)
    print(st,seed,"R",R,"flashes",len(fl),[(a,b,c,d) for a,b,c,d in fl[:16]],"changed",ch,"of",n*R,"scenes",[(a,hex(b)) for a,b in sc][:20])
    sheet(shots,f"{S}/o/play_{st}_{seed}_{R}.png",12)
