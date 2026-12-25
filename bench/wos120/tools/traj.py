from enter import *
"""traj.py state ver seed T : every shot, position at whole steps from its launch (absolute), and speed"""
st,v,sd,T=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]); m,P,g,g0,F=start(st,v,sd); w=m.ram.view('<u4'); t=0; A={}; n=0
while t<T:
    b=m.r(g)
    while m.r(g)==b: m.f(key('still',t,sd)); m.w(P+0x84,0x7000)
    t=(m.r(g)-g0)/F
    for j in np.nonzero(w[0x200000//4:0x300000//4]==0x212d8e4)[0]:
        a=0x2200000+4*int(j); age=m.r(a+0x1a0)
        if not m.r(a+4): continue
        x,y,vx,vy=[s32(m.r(a+o))/4096 for o in (0x60,0x64,0x194,0x198)]
        if age==1 or a not in A and age<=F: A[a]=(n,t); n+=1; print(v,'shot',A[a][0],'at',t)
        if a in A and age%F==0 and age//F<=16: print(v,A[a][0],f"{age//F} {x:.2f} {y:.2f} v {vx*F:.2f} {vy*F:.2f}")
