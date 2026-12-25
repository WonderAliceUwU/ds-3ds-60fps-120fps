from rooms import *
import collections
"""depth.py codes120 codes60: how far under / over its start a homing shot goes when it passes the hero (x 282..296), by direction"""
def go(q):
    st,v,cf,F=q; m=M(0 if F==4 else 1,4,st,cf); P=m.r(0x02145C5C); g=P+0x18; g0=m.r(g); w=m.ram.view('<u4'); t=0; A={}; R_=[]
    def out(a):
        q=A.pop(a)
        if q[0][0]<3 or len(q)<14*F: return
        i=12*F; n=3*F; vy=(q[n][2]-q[0][2])/(n/F); R_.append((v,'down' if vy<-.3 else 'up' if vy>.3 else 'flat',round(q[i][1]-q[0][1],2),round(q[i][2]-q[0][2],2),round((min if vy<0 else max)(z[2] for z in q[:20*F])-q[0][2],2)))
    while t<200:
        b=m.r(g); c=0
        while m.r(g)==b and c<60: m.f(0); c+=1
        if c==60: break
        m.w(P+0x84,0x7000); t=(m.r(g)-g0)/F
        for j in np.nonzero(w[0x200000//4:0x300000//4]==0x212d8e4)[0]:
            a=0x2200000+4*int(j); p=(t,s32(m.r(a+0x60))/4096,s32(m.r(a+0x64))/4096)
            if m.r(a+4):
                if a in A and (abs(p[1]-A[a][-1][1])>8 or abs(p[2]-A[a][-1][2])>8): out(a)
                A.setdefault(a,[]).append(p)
            elif a in A: out(a)
    for a in list(A): out(a)
    return R_
if __name__=='__main__':
    C=collections.defaultdict(list); import collections as cc
    V=[('o',None,1),('60',R+'wos/codes.txt',2),('120',R+'wos120/codes.txt',4)]
    with Pool(9,maxtasksperchild=1) as p:
        for r in p.imap(go,[(f'mu_ar00R_{t}',*V_) for t in(20,100,180,260,340) for V_ in V]):
            for x in r: C[x[0],x[1]].append(x[2:])
    for k_ in sorted(C,key=lambda z:(z[1],z[0])): print(k_,len(C[k_]),'after 12 steps dx dy, extreme:',np.round(np.mean(C[k_],0),2),'+-',np.round(np.std(C[k_],0),2))
