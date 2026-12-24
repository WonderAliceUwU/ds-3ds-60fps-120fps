from ab import *
c=S+"/%s_all.txt"%G; o=S+"/%s_old.txt"%G
d=sys.argv[1]; x=int(sys.argv[2])
seq=[(d,None,60),(0,None,900),(0,(128,80),6),(0,None,60),(0,(60,40),6),(0,None,500)]
r={}
for nm,cd in (("old",o),("new",c)):
    m=M(2,x,"prebat",cd); out=[]
    for k_,t,s in seq: 
        for _ in range(2*s): m.f(k_,t); out.append(m.scr())
    r[nm]=out; print(nm,"battle turns",m.r(0x023DA01C),"second",m.r(0x023DA020),"site",hex(m.r(0x020051A0)))
    if nm=="new": sheet(out[::len(out)//24],"see.png",12); m.save("batend120")
for s in(0,1):
    A=[z[s].tobytes() for z in r["old"]];B=[z[s].tobytes() for z in r["new"]]; sa=set(A)
    print("screen",s,"changes",sum(a!=b for a,b in zip(A,A[1:])),sum(a!=b for a,b in zip(B,B[1:])),"new pictures that the old has",sum(b in sa for b in B),len(B))
