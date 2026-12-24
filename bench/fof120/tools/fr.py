import sys; from wm import * 
m=M(0,4,sys.argv[1],sys.argv[2]); ks=eval(sys.argv[3]); a,b=map(float,sys.argv[4:6]); p=m.scr() 
while m.t<b: 
    k=0 
    for t,(key,d) in ks.items(): 
        if t<=m.t<t+d: k=key 
    m.f(k) 
    q=m.scr(); ch=[int((q[i]!=p[i]).any()) for i in (0,1)]; p=q 
    if m.t>=a: 
        g=0x2131c94; o=[m.r(g+0x25d4+4*i) for i in (0,1)] 
        lev=[m.r(x+0x12c4) if x else -1 for x in o]; by=[m.rb(x+0x1c) if hasattr(m,'rb') else m.r(x+0x1c)&255 for x in o] 
        D=0x20e3800; oa=np.frombuffer(bytes(m.oam),'<u2')[512:].reshape(128,4); v=[(int(e[1])&511,int(e[0])&255) for e in oa[:4] if (e[0]>>8)&3!=2] 
        print('%.3f'%m.t,'now',m.now,'tick',m.r(D+0x14),'acc',m.r(D+0x1c),'dt',m.r(D+4),'lev',[hex(x) for x in lev],by,'B',v,ch) 
