from rooms import *
st,v,T=sys.argv[1],sys.argv[2],float(sys.argv[3]); F={'o':1,'60':2,'120':4}[v]; m=M(0 if F==4 else 1,4,st,None if F==1 else R+('wos/codes.txt' if F==2 else 'wos120/codes.txt')); P=m.r(0x02145C5C); g=P+0x18; g0=m.r(g); w=m.ram.view('<u4'); t=0; A={}
sm=0x2200000+4*int(np.nonzero(w[0x200000//4:0x300000//4]==0x21352a4)[0][0])
def out(a):
    q=A.pop(a); f=lambda z:f"({z[1]:.1f},{z[2]:.1f})"; k_=min(4*F//F,len(q)-1); n=max(1,min(len(q)-1,3*F)); print(v,f"shot {a:x} from {q[0][0]:g} {f(q[0])} per step ({(q[n][1]-q[0][1])/(n/F):.2f},{(q[n][2]-q[0][2])/(n/F):.2f}) last {q[-1][0]:g} {f(q[-1])}")
hx=[]
while t<T:
    b=m.r(g)
    while m.r(g)==b: m.f(0)
    if s32(m.r(P+0x84))!=0x7000: hx.append((t,s32(m.r(P+0x84))-0x7000))
    m.w(P+0x84,0x7000); t=(m.r(g)-g0)/F
    for j in np.nonzero(w[0x200000//4:0x300000//4]==0x212d8e4)[0]:
        a=0x2200000+4*int(j); on=m.r(a+4)!=0; p=(t,s32(m.r(a+0x60))/4096,s32(m.r(a+0x64))/4096)
        if on:
            if a in A and (abs(p[1]-A[a][-1][1])>8 or abs(p[2]-A[a][-1][2])>8): out(a)
            A.setdefault(a,[]).append(p)
        elif a in A: out(a)
H=m.r(sm+0x44); print(v,'hits',hx[:12],'hero',s32(m.r(m.r(H+0x30)+0x44))/4096,s32(m.r(m.r(H+0x30)+0x48))/4096)
