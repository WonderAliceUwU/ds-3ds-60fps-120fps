exec(open("sra/exact.py").read().split('if __name__')[0])
for c in(None,GD+"codes.txt"):
    m=SM("f26",0 if c else 1,4,c); r=random.Random(2); n=76 if c else 60
    for i in range(n+5):
        if i%48==0: key=r.choice(["A","B","UP","DOWN","LEFT","RIGHT","START",0]); 
        if i==n: mem_on(0x400001c,0x4000020,1); mem_on(0x213d2ce-2,0x213d2d0,1); mem_on(D+0x10c,D+0x110,1); L.wm_evclr()
        m.f(key if i%48<10 else 0)
        if i>=n: print("codes" if c else "orig",i,*["%s<%s l%d %s=%s"%(hex(e["pc"]),hex(e["lr"]),e["line"],hex(e["addr"]),hex(e["val"])) for e in m.events()],sep="\n    ")
    mem_off()
