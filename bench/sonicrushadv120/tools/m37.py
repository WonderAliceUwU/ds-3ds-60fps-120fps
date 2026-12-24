src=open("sra/men.py").read(); import sys
sys.argv=["x","f37","170","r1"]; exec(src[:src.index("o,io,no=run(None)")]); o=run(None)[0]; p=run(CO)[0]
for i in range(148,166): print(i,int((o[i]!=p[i]).sum()),"p[i] is o[..]:",[k_-i for k_ in range(i-20,i+20) if k_ in o and (o[k_]==p[i]).all()][:3],inp(i))
sheet([o[150],p[150],o[156],p[156],o[164],p[164]],"sra/m37.png",6)
m=SM("f37",1,4,None); mm=SM("f37",0,4,CO)
def adv(m,N,c):
    c0=m.r(CNT)
    while m.r(CNT)-c0<N: m.f(*inp((m.r(CNT)-c0)&0xffffffff))
    return m.ram.view("<u4").copy()
