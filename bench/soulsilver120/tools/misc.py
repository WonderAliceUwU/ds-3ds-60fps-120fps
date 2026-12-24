from lk import *
lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}; D=lab["D"]; T=lab["T"]
def end(cf,st,ks,secs,c):
    m=M(*cf,st,c); g=keyfn(ks)
    while m.t<secs: m.f(*g(m.t))
    A=[]
    for i in range(24*cf[0]): m.f(); A.append(m.scr())
    return m,A
near=lambda A,B:min(int((a!=b).sum()) for a in A for b in B)
ks="0.5:128,80:.1 2:60,55:.1"; hp=[]
for x in (4,2,1):
    a,A=end((1,x),"bm0",ks,11.4,None); b,B=end((2,x),"bm0",ks,11.4,S+"/d.txt"); print("battle, ARM9 x%d: nearest"%x,near(A[::2],B),"late",b.r(D+48),"rate",b.now,flush=True)
a,A=end((1,4),"bm0",ks,8,None); b,B=end((1,4),"bm0",ks,8,S+"/d.txt"); print("codes at a fixed 60 Hz: nearest",near(A[::2],B[::2]),"mode",b.r(D))
m=M(2,4,"bm0",S+"/d.txt"); m.f(n=30); m.f("L+R+START+SELECT",n=20)
while m.t<14: m.f()
s=m.r(D+4); h=m.r(T); m.f(n=120); print("soft reset: mode",m.r(D),"rate",m.now,"in a second: display",m.r(D+4)-s,"steps",m.r(T)-h,flush=True)
q=[]
o=M(1,4,None); O=[]
while o.t<24.5: o.f("A" if o.t>10 and int(o.t*60)%60<4 else 0); O.append((o.t,o.scr()))
m=M(2,4,None,S+"/d.txt")
while m.t<24.5:
    m.f("A" if m.t>10 and int(m.t*60)%60<4 else 0)
    if m.t>len(q)*2: q.append(m.scr())
print("cold boot, delivered form: mode",m.r(D),"rate",m.now,"end nearest",min(int((m.scr()!=x).sum()) for t,x in O[-20:])); sheet(q,"o/cold.png",7)
