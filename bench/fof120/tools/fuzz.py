# random keys and touches through menus and game: ticks per second must stay ~20, no hang; wireless must stay at 60
import sys,random; from wm import *
st,seed,c=sys.argv[1],int(sys.argv[2]),sys.argv[3]; R=random.Random(seed); m=M(0,4,st,c); D=0x20e3800
bad=[];s0=m.r(D+0x18);v0=m.r(0x210e1d8);t0=m.t;hz=0;n=0;low=[];p=m.scr();chg=0;k=0;hold=0;tch=None
while m.t<90:
    if hold<=0: k=R.choice(['A','A','A','B','START','UP','DOWN','LEFT','RIGHT','Y',0,0,'X']); hold=R.randint(8,40); tch=(R.randint(5,250),R.randint(5,185)) if R.random()<.15 else None
    hold-=1
    m.f(k,tch) if tch else m.f(k)
    n+=1; hz+=m.now==2
    if m.t-t0>=2:
        s=m.r(D+0x18); q=m.scr(); 
        low.append(((s-s0) if s>=s0 and s-s0<1000 else float('nan'))/(m.t-t0)); s0=s; t0=m.t; chg+=any((q[i]!=p[i]).any() for i in (0,1)); p=q
a=np.array(low); i=[2*j+2 for j,v in enumerate(a) if v==v and v<17]; print('slow at',i[:20]); a=a[a==a]; print(st,seed,'ticks/s median %.1f min %.1f max %.1f'%(np.median(a),a.min(),a.max()),'windows under 15: %d of %d'%((a<15).sum(),len(a)),'120 Hz %d%%'%(100*hz/n),'windows with change',chg)
