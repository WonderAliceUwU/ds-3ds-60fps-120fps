exec(open("sra/exact.py").read().split('if __name__')[0])
for z,sd,a,b in(("f26",2,60,90),("f23",1,120,136),("f25",1,615,630),("f06",1,500,512)):
  for c in(None,GD+"codes.txt"):
    if c: a,b=a,b+12
    m=SM(z,0 if c else 1,4,c); r=random.Random(sd); q=None; o=[]
    for i in range(b):
        if i%48==0: key=r.choice(["A","B","UP","DOWN","LEFT","RIGHT","START",0]); 
        m.f(key if i%48<10 else 0); s=m.scr()
        if i>=a:
            rg=np.zeros(35,"<i4"); L.wm_regs2d(m.p,rg.ctypes.data)
            o.append((rg[5:9].tolist(),rg[9:13].tolist(),rg[22:26].tolist(),rg[26:30].tolist(),0 if q is None else [int((s[e]!=q[e]).sum()) for e in(0,1)]))
        q=s
    print(z,"codes" if c else "orig"); print("   ",*[("x%s y%s | x%s y%s %s"%x).replace(" ","") for x in o[:14]],sep="  ")
