from wm import *
import sys,random,zlib
# long.py seed seconds: a battle played by a bot (reacts to nothing, tries everything); contact sheet every 4 s, stalls, flashes
seed,sec=int(sys.argv[1]),int(sys.argv[2]); R=random.Random(seed); st=sys.argv[3] if len(sys.argv)>3 else 'h_t2'
m=M(0,0,st,CODES); T=0; ims=[]; nxt=0; s_=[0]; cur=(0,None); until=0; stroke=None; prev=None; low=[]; ls=0; lt=0
@C.CFUNCTYPE(None,C.c_uint32,P)
def cb(pc,r): s_[0]+=1
exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P)); Q=[]; fl=[]; FI=[]; pk=0
sm=lambda a:np.stack([((a&0xF8F8F8)>>s&255).reshape(-1,48,4,64,4).mean((2,4)) for s in(16,8,0)],-1)
while T<sec:
    if T>=until:
        c=R.random(); stroke=None
        if c<.45: cur=(1,None); until=T+.12
        elif c<.6: cur=(0,(238,48)); until=T+.12
        elif c<.9: stroke=(T,R.choice((5,7,8,9,10)),R.uniform(-2.5,2.5)); until=T+.35
        else: cur=(0,(84,161)); until=T+.12
        gap=T
    if stroke:
        f=(T-stroke[0])*60; cur=(0,(int(min(250,max(4,128+f*stroke[2]))),int(max(165-f*stroke[1],5)))) if f<17 else (0,None)
    k_=cur if T<until-.0 else (0,None)
    if not stroke and T>until-.02: until=T+.45 if k_!=(0,None) else until; cur=(0,None)
    m.f(*k_); T+=1/60/m.now; a=m.scr(); Q.append((sm(a),a,T))
    if len(Q)>3: Q.pop(0)
    if len(Q)==3:
        for s in(0,1):
            x,y,z=[q[0][s] for q in Q]; xz=np.abs(x-z).mean(); e=min(np.abs(y-x).mean(),np.abs(y-z).mean())
            if e>2 and e>1.6*xz: fl.append((round(T,2),s,round(float(e),1),round(float(xz),1))); 
    if fl and fl[-1][0]==round(T,2) and len(FI)<36 and T>float(__import__("os").environ.get("FT","0")): FI.extend(q[1] for q in Q)
    pk=max(pk,(fld(m,'WP')-fld(m,'CUR'))//4 if fld(m,'REC') else 0)
    if T-lt>=2:
        if (s_[0]-ls)/2<45: low.append((round(lt),round((s_[0]-ls)/2)))
        ls=s_[0]; lt=T
    if T>=nxt: ims.append(a); nxt+=sec/40
print('peak words',pk);print('seed',seed,st,'steps/s %.1f'%(s_[0]/sec),'slow 2 s windows',low[:12],'flashes',len(fl),fl[:6],'HZ',fld(m,'HZ')); sheet(ims,f'o/long{seed}.png',10)
if FI: sheet(FI,f'o/lf{seed}.png',9); print([x for x in fl])
