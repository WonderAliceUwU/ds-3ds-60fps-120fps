exec(open("sra/exact.py").read().split('if __name__')[0])
z,sd,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
m=SM(z,0,4,GD+"codes.txt"); r=random.Random(sd); im=[]; q=None
for i in range(b):
    if i%48==0: key=r.choice(["A","B","UP","DOWN","LEFT","RIGHT","START",0]); 
    m.f(key if i%48<10 else 0); s=m.scr()
    if i>=a:
        rg=np.zeros(35,"<i4"); L.wm_regs2d(m.p,rg.ctypes.data); real=m.r(0x27ffc3c)==m.r(D+4*FI('SV'))-1; im.append(s)
        for e in(0,1):
            g=rg[17*e:17*e+17]; print(i,"shown real" if real else "shown half","AB"[e],"disp",hex(int(g[0])&0xffffffff),"cnt",[hex(int(x)) for x in g[1:5]],"x",g[5:9].tolist(),"y",g[9:13].tolist(),"changed",0 if q is None else int((s[e]!=q[e]).sum()))
        print("   tabs",[(hex(m.r(0x213d214+20*t)),m.r(0x213d220+20*t),hex(m.r(0x213d224+20*t))) for t in range(4)],"lineptr",[hex(m.r(D+4*(FI('LINEPTR')+t))) for t in range(4)],"mix",m.r(D+4*FI('MIX')))
    q=s
sheet(im[:6],"sra/fl.png",6)
