from rooms import *
st,v,T,tb,dy=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]); F={'o':1,'60':2,'120':4}[v]; m=M(0 if F==4 else 1,4,st,None if F==1 else R+('wos/codes.txt' if F==2 else 'wos120/codes.txt')); P=m.r(0x02145C5C); g=P+0x18; g0=m.r(g); w=m.ram.view('<u4'); t=0; A={}
while t<T:
    b=m.r(g)
    while m.r(g)==b: m.f(0)
    m.w(P+0x84,0x7000); t=(m.r(g)-g0)/F
    if t<tb: continue
    for j in np.nonzero(w[0x200000//4:0x300000//4]==0x212d8e4)[0]:
        a=0x2200000+4*int(j)
        if m.r(a+4): A.setdefault(a,[]).append((t,s32(m.r(a+0x60))/4096,s32(m.r(a+0x64))/4096))
for a,q in A.items(): print(v,hex(a),*[f"{x[0]:g}:({x[1]:.1f},{x[2]:.1f})" for x in q if x[0]==int(x[0])][:30])
