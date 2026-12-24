"""mk.py state seed steps [out]: random play on both, original at 60 Hz and patch at 120 Hz. First difference, flashes, still pictures."""
import sys, random; from t import *
st,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(seed); K=[]
PT=[(232,30),(232,95),(232,160),(60,40),(100,100),(200,20),(128,96),(100,180),(20,100)]
while len(K)<N:
    c=r.random(); n=r.randint(4,24)
    if c<.62: K+=[(k(r.choice(["UP","DOWN","LEFT","RIGHT","UP+LEFT","UP+RIGHT","DOWN+LEFT","DOWN+RIGHT","UP+B","LEFT+B","RIGHT+A"])),None)]*n
    elif c<.86: K+=[(k(r.choice(["A","B","X","Y","L","R","A","B"])),None)]*3+[(0,None)]*4
    elif c<.90: K+=[(k(r.choice(["START","SELECT"])),None)]*3+[(0,None)]*8
    else: K+=[(0,r.choice(PT))]*4+[(0,None)]*6
sm=lambda a:np.stack([(a>>s&255).reshape(2,48,4,64,4).mean((2,4)) for s in(16,8,0)],-1)
o=M(1,int(os.environ.get('A9','2')),st,'heap.txt'); p=M(1,int(os.environ.get('A9','2')),st,C); bad=[]; ims=[]; Q=[]; diff=0; first=None; cnt={}; steps=0; pk=[0]*4; hp=9<<20; lowp=[]
LB={l.split()[1]:int(l.split()[0],16)-0x2000000 for l in open('o/labels')}; BZ=(LB['OUT']-LB['B'])//2; sh0=0
for (s,po,ro),(s2,pp,rp) in zip(run(o,K,0),run(p,K,not os.environ.get('OO'))):
    steps+=1; cnt[len(po),len(pp)]=cnt.get((len(po),len(pp)),0)+1; (len(po)!=len(pp)) and print('step',s,len(po),len(pp))
    for b in (0,1):
        q=rp[LB['B']+b*BZ:][:16].view('<u4')
        if q[0]<=256: pk=[max(int(x),y) for x,y in zip(q,pk)]
    v=int(rp[D+56:D+60].view('<u4')[0])
    if s>8 and v-sh0<1 and len(pp)==2: lowp.append((s,v-sh0))
    sh0=v
    if s<8: continue
    d=ro.view("<u4")!=rp.view("<u4"); d[0x3C0000//4:0x3E0000//4]=0; n=int(d.sum()); px=(po[0]!=pp[0]).sum()
    if px: diff+=1
    if first is None and s>8 and (px>0 or n>3000): first=(s,int(px),n); ims0=[po[0],pp[0]]
    for j,f in enumerate(pp):
        Q.append((f,sm(f),s,j)); Q=Q[-3:]
        if len(Q)==3:
            for q in (0,1):
                x,y,z=(Q[i][1][q] for i in(0,1,2)); xz=np.abs(x-z).mean(); e=min(np.abs(y-x).mean(),np.abs(y-z).mean())
                if e>1.5 and e>1.5*xz and Q[1][3]:
                    bad.append((Q[1][2],q,round(float(e),1),round(float(xz),1))); ims+=[w[0] for w in Q] if len(ims)<24 else []
print(sys.argv[1:4],"steps",steps,"frames",cnt,"real pictures different",diff,"first (step, px, ram words)",first,"peak entries/words/cams/full",pk,"steps with fewer in-between",len(lowp),lowp[:5],"flashes",len(bad),bad[:8],"D",[int(x) for x in p.ram[D+32:D+68].view('<u4')])
if ims: sheet(ims,f"o/mk_{st}{seed}.png",6)
sheet([o.scr(),p.scr()]+(ims0 if first else []),f"o/me_{st}{seed}.png",4)
