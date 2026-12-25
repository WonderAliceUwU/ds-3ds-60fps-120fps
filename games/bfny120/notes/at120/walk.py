"""walk.py [m0 [secs]]: the whole game in the original, part after part, winning each with the game's own message; a state p<m>_<part> of each"""
from cmpa import *
import msg,wm,random
A=len(sys.argv)>3; C=msg.codes("out/bfny120/final.txt" if A else None); R=random.Random(4)
st=sys.argv[1]; lim=float(sys.argv[2]) if len(sys.argv)>2 else 500
m=M('bfny120',2 if A else 1,4,st,C); P=[]; seen=set(); t=0
def step(k=0,n=1):
    global t; m.f(k,None,n=2*n if A else n); t+=n
def play():
    """is the level running and the player free? the step clock advances, there is a player"""
    a=m.r(0x02172A98); step(0,4); b=m.r(0x02172A98); 
    if b<=a or b-a>8: return False
    o,w=objs(m.ram.view('<u4')); return any(w(w(x)+0x68)==0x02035A54 for x in o if w(x))
q=0; ORIG=msg.bl(0x02052ACC,0x0208BD20)
while t<lim*60:
    pl=(m.r(0x021614F4),m.r(0x021614F8))
    if pl not in seen and play():
        ok=0
        for _ in range(12):
            step(KEY['X'],6); step(0,10); ok+=play()
            if m.r(0x02172A98)>60 and ok>3: break
        pl=(m.r(0x021614F4),m.r(0x021614F8)); seen.add(pl)
        if A:
            P.append(m.screens()); a0=m.r(0x02172A98)
            for _ in range(20): step(KEY[R.choice(('RIGHT','LEFT','A','B','Y','X','R'))]|KEY[R.choice(('RIGHT','LEFT','Y'))],6)
            P.append(m.screens()); print('  120 steps ->',m.r(0x02172A98)-a0,'mode',m.r(0x023D9004),end=' ')
        else: m.codes(None); m.w(0x02052ACC,ORIG); step(0,2); m.save('p%d_%d'%pl); P.append(m.screens()); m.codes(C); step(0,2)
        print('%.0f s'%(t/60),pl,flush=True); step(0,60); msg.post(m,1,4,0); q=0
    else:
        q+=1; step(KEY[('A','RIGHT','X','RIGHT','A','RIGHT','B','RIGHT','RIGHT','DOWN')[q%10]],6); step(0,14)
        if q%60==59 and pl in seen: msg.post(m,1,4,0)
        if q>400: print('stuck at',pl); P.append(m.screens()); break
wm.sheet(P,f'out/bfny120/walk{'A' if A else ''}_{st}.png',10,1)
