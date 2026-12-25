"""hard.py out rooms sets seeds steps [versions] : the same fight many times. Same start (quiet: nobody attacks, no shot in the air), same keys;
the dice of the game (0x02045270, 0x02044FE0) give the n-th number of a list per place in the code and seed, so a decision gets the same number
whatever the steps a second. Damage only from the game's own hit function."""
from rooms import *
from quiet import mach,pos,VT
import collections,time,pickle,random
B=open('hard.bin','rb').read(); CODE=[int.from_bytes(B[i:i+4],'little') for i in range(0,len(B),4)]; RAND=17
FIGHT=[]
for a,b,c in ((0,'Y',3),(12,'Y',3),(24,'Y',3),(36,'Y',3),(44,'LEFT',10),(56,'Y',3),(68,'Y',3),(80,'R',4),(92,'RIGHT',10),(104,'Y',3),(116,'Y',3),(128,'B',8),(140,'Y',3)): FIGHT.append((a,k(b),c))
def key(s,t,seed):
    r=random.Random(seed*7919); w=r.randint(0,14); d=r.choice(('LEFT','RIGHT')); z=w+r.randint(0,12)   # before the fight: some steps, a wait
    if t<w: return k(d)
    if t<z or s=='still': return 0
    t=int(t-z)%150; q=0
    for a,b,c in FIGHT: q|=b if a<=t<a+c else 0
    return q
def dice(m,seed):
    for i,x in enumerate(CODE): m.w(0x02371100+4*i,x)
    for i in range(64): m.w(0x02371200+4*i,0)
    m.w(0x02371300,(seed*0x2545F491+12345)&0xffffffff)
    m.w(0x02045270,0xEA000000|((0x02371100-0x02045270-8)>>2)&0xffffff); m.w(0x02044FE0,0xEA000000|((0x02371100+4*RAND-0x02044FE0-8)>>2)&0xffffff)
def go(q):
    st,s,v,seed,N,cf=q; F=1 if v=='o' else 2 if v.startswith('60') else 4
    m=M(0 if F==4 else 1,4 if F>1 else 2,'q_'+st,cf); P=m.r(0x02145C5C); g=P+0x18; dice(m,seed)
    if F>1:
        for a,vt in mach(m):
            m.w(a+8,m.r(a+8)*F); H=m.r(a+0x44)
            for o in (0x18,0x1c): m.w(H+o,int(s32(m.r(H+o))/F)&0xffffffff)
    r=random.Random(seed*104729+7); L_=mach(m); h0=pos(m,[a for a,x in L_ if x==0x21352a4][0])   # nobody starts at quite the same place: up to 10 pixels, the same in every version
    for a,vt in sorted(L_):
        d=r.uniform(-10,10)
        if abs(pos(m,a)[1]-h0[1])<1: p=m.r(m.r(a+0x44)+0x30)+0x44; m.w(p,int(s32(m.r(p))+d*4096)&0xffffffff)
    g0=m.r(g); exec_on(0x020B3738,0x020B3B08,0x02094658,0x02371100); w=m.ram.view('<u4'); t=0; last={}; ev=[]; D=collections.Counter(); dist=[]; shots={}; nsh=0; hp={}; room=m.r(P)
    hero=[a for a,x in mach(m) if x==0x21352a4][0]; M_=mach(m)
    while t<N:
        b=m.r(g); c=0; hit=[]
        while m.r(g)==b and c<60:
            m.f(key(s,t,seed)); c+=1; m.w(P+0x84,0x7000)
            for e in m.events():
                pc=int(e['pc'])
                if pc==0x02371100: D[int(e['lr'])-4]+=1
                elif pc==0x020B3738: hit.append(['try',0])
                elif pc==0x020B3B08: hit.append(['hit',int(e['r1'])])
                else: ev.append((round(t,2),'ehit',int(e['r1'])))
        if c==60 or m.r(0x02145C5C)!=P or m.r(P)!=room: break
        t=(m.r(g)-g0)/F
        if (m.r(g)-g0)%F==0:
            M_=mach(m); hs=[a for a,x in M_ if x==0x21352a4]
            if not hs: break
            hero=hs[0]; hx=pos(m,hero); near=1e9; f=0
            for a,vt in M_:
                if a==hero: continue
                p=pos(m,a); d=abs(p[0]-hx[0])+abs(p[1]-hx[1]); near=min(near,d)
            dist.append(min(near,400))
        if hit:
            at=m.r(hero+0x5c)-4; who=next(((a,vt) for a,vt in M_ if m.r(a+0x44)==at),None) if at>>24==2 else None
            sh=at>>24==2 and m.r(at)==0x212d8e4
            for h in hit: ev.append((round(t,2),h[0],h[1],('shot' if sh else (m.r(who[0]+0x48),m.r(who[0]+0x14)) if who else None)))
        for a,vt in M_:
            if m.r(a)!=vt: continue
            H=m.r(a+0x44); sa=m.r(a+0x14); r=m.r(a+0x48) if a!=hero else 0
            if last.get(a)!=sa: ev.append((round(t,2),'state',a,r,last.get(a),sa)); last[a]=sa
            if a!=hero:
                x=s32(m.r(H+0x44))
                if a in hp and hp[a][0]==H and x!=hp[a][1] and abs(x)<200000 and abs(x-hp[a][1])<40000: ev.append((round(t,2),'ehp',a,x-hp[a][1],x,r))
                hp[a]=(H,x)
        for j in np.nonzero(w[0x200000//4:0x300000//4]==0x212d8e4)[0]:
            a=0x2200000+4*int(j); on=m.r(a+4)!=0; x=s32(m.r(a+0x60))/4096; y=s32(m.r(a+0x64))/4096; o=shots.get(a)
            if on and (o is None or not o[0] or abs(x-o[1])>12 or abs(y-o[2])>12): ev.append((round(t,2),'shot',a,m.r(a+0x90) if 0 else 0))
            shots[a]=(on,x,y)
    return q[:4],dict(n=t,ev=ev,dice=dict(D),dist=np.array(dist,'f4'))
if __name__=='__main__':
    out,rs,ss,se,N=sys.argv[1],sys.argv[2].split(','),sys.argv[3].split(','),sys.argv[4],int(sys.argv[5]); a,b=map(int,se.split('-'))
    V={'o':None,'60':R+'wos/codes.txt','120':R+'wos120/codes.txt'}
    for x in (sys.argv[6].split(',') if len(sys.argv)>6 else []): V[x.split('=')[0]]=x.split('=')[1]
    if len(sys.argv)>7: V={x:V[x] for x in sys.argv[7].split(',')}
    J=[(r,s,v,i,N,c) for i in range(a,b) for r in rs for s in ss for v,c in V.items()]; A={}; t0=time.time()
    with Pool(11,maxtasksperchild=1) as p:
        for q,r in p.imap_unordered(go,J): A[q]=r
    try: A={**pickle.load(open(out,'rb')),**A}
    except FileNotFoundError: pass
    pickle.dump(A,open(out,'wb')); print(len(J),'runs',round(time.time()-t0),'s')
