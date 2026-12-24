from lk import *; import random
lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}; D=lab["D"]; T=lab["T"]
def near(m,ref,n=24):
    r=[]
    for i in range(n): m.f(); s=m.scr(); r.append(min(int((x!=s).sum()) for x in ref))
    return min(r)
def ref(st,ks,secs,cf=(1,4)):
    m=M(*cf,st); g=keyfn(ks)
    while m.t<secs: m.f(*g(m.t))
    A=[]
    for i in range(16): m.f(); A.append(m.scr())
    return A
ks="0.3:A:.1 1.2:A:.1 2.2:A:.1 3:A:.1"
for x in (4,2,1):
    R=ref("bm0",ks,8,(1,x)); m=M(2,x,"bm0",S+"/d.txt"); g=keyfn(ks)
    while m.t<8: m.f(*g(m.t))
    print("battle, ARM9 x%d: nearest %d pixels, shown %d late %d, 3D busy %d as always %d"%(x,near(m,R),m.r(D+44),m.r(D+48),m.r(lab["T"]+4*13+4*4) ,0),[m.r(T+4*i) for i in range(17,22)])
R=ref("card","2:B:.1",4); m=M(1,4,"card",S+"/d.txt"); g=keyfn("2:B:.1")
while m.t<4: m.f(*g(m.t))
print("codes at a fixed 60 Hz: nearest",near(m,R),"mode",m.r(D))
# soft reset from a battle, then the opening
m=M(2,4,"bm0",S+"/d.txt"); m.f(n=30); m.f("L+R+START+SELECT",n=20); 
while m.t<14: m.f()
print("soft reset: mode",m.r(D),"rate",m.now,"picture lit",int((m.scr()&0xffffff!=0).sum()))
s=m.r(D+4); h=m.r(T); m.f(n=120); print("  a second later: display",m.r(D+4)-s,"steps",m.r(T)-h)
# cold boot with the codes on, to the menu
m=M(2,4,None,S+"/d.txt"); q=[]
while m.t<24:
    m.f()
    if m.t>len(q)*4: q.append(m.scr())
print("cold boot: mode",m.r(D),"rate",m.now); sheet(q,"o/cold.png",6)
