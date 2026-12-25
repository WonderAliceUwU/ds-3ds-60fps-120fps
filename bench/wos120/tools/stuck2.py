from rooms import *
import random
def go(q):
    sd,v,st=q; F={'o':1,'60':2,'120':4,'old60':2,'oldb120':4}[v]; hz=2 if F==4 else 1; cf={'o':None,'60':R+'wos/codes.txt','120':R+'wos120/codes.txt'}.get(v,v+'.txt')
    m=M(0 if F==4 else 1,4,st,cf); P=m.r(0x02145C5C); g=P+0x18; r=random.Random(sd); K_=0; H=[]; room=m.r(P); gl=m.r(g); same=0; n=1500*hz
    for i in range(n):
        if i%(8*hz)==0: K_=k(r.choice(['A','B','X','Y','LEFT','RIGHT','UP','DOWN','L','R','START'])) if r.random()<.7 else 0
        m.f(K_); x=m.r(g)
        if m.r(P)!=room: H.append((round(i/60/hz,1),'room',hex(m.r(P)))); room=m.r(P)
        if x==gl: same+=1
        else: same=0; gl=x; hp=s32(m.r(P+0x84))
        if same==90*hz: 
            rg=m.regs(); H.append((round(i/60/hz,1),'steps stopped, health',hp,'light',round(float((m.scr()[0]&255).mean()),1),'pc',str(rg)[:90]))
            if (m.scr()[0]&255).mean()<1: break
    return sd,v,H[-3:]
if __name__=='__main__':
    with Pool(9,maxtasksperchild=1) as p:
        for r in p.imap(go,[(s,v,sys.argv[1]) for v in('o','old60','60','oldb120','120') for s in range(1,9)]): print(*r)
