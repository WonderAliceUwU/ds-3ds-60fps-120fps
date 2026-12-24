"""explore.py from prefix seed secs [bias dx dy]: frontier search; taps talk/boxes away; saves <prefix>_ev<n> when the field does not come back in 25 s"""
import sys,random,time,math,glob; from play import *
src,pre,seed,lim=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]); R=random.Random(seed)
m=M(1,1,src,'vx.txt'); m.f(0,None,3); hud=m.scr()[0][34:60,2:30].copy()
pos=lambda:(int(np.int32(m.r(0x21ae01c))),int(np.int32(m.r(0x21ae020))))
def field(): return (m.scr()[0][34:60,2:30]==hud).mean()>.8
G=60000; N=[]; seen={}
def add(tag=''):
    p=pos(); c=(p[0]//G,p[1]//G,tag)
    if c in seen: return
    seen[c]=1; f='%s_n%d_%d'%(pre,seed,len(N)); m.save(f); N.append([f,p,0,0])
add(); t0=time.time(); ev=0; talks=0
while time.time()-t0<lim and ev<int(os.environ.get('EV','3')):
    n=min(R.sample(N,min(len(N),6)),key=lambda n:n[2]*3-0.3*N.index(n)); n[2]+=1; m.load(n[0]); a=R.random()*2*math.pi
    for _ in range(4):
        a+=R.uniform(-.7,.7); tc=(int(128+90*math.cos(a)),int(96+70*math.sin(a)))
        for i in range(60): m.f(k('L') if i%20<3 else 0,tc if i%20>=3 else None)
        ok=0
        for _ in range(12):
            if field(): ok=1; break
            m.f(0,None,10)
        if not ok:
            talks+=1; m.save('%s_t%d'%(pre,seed)); shot=m.scr()
            for j in range(60):
                m.f(0,((128,88),(128,176))[j%2],6); m.f(0,None,18)
                if field(): m.f(0,None,30); ok=field()
                if ok: break
            if not ok:
                os.rename(S+'/st/%s_t%d.mln'%(pre,seed),S+'/st/%s_ev%d_%d.mln'%(pre,seed,ev)); m.shot(S+'/o/%s_ev%d_%db.png'%(pre,seed,ev)); ev+=1
                T=((170,58),(128,40),(100,50),(128,176),(156,50),(128,88),(128,164))
                for j in range(int(os.environ.get('BT','500'))):
                    m.f(0,T[j%7],6); m.f(0,None,30)
                    if field():
                        m.f(0,None,40)
                        if field(): ok=1; break
                print(seed,'battle',ev,'back' if ok else 'LOST',flush=True)
                if not ok: m.shot(S+'/o/%s_ev%d_%dc.png'%(pre,seed,ev-1)); break
            hud=m.scr()[0][34:60,2:30].copy(); add('talk')
        else: add()
b=max(N,key=lambda n:n[1][1]); m.load(b[0]); m.save('%s_far%d'%(pre,seed)); m.f(0,None,2); m.shot(S+'/o/%s_far%d.png'%(pre,seed))
print(seed,len(N),'cells',ev,'events',talks,'talks',min(n[1] for n in N),max(n[1] for n in N),'far',b[1])
for f in glob.glob(S+'/st/%s_n%d_*'%(pre,seed)): os.remove(f)
