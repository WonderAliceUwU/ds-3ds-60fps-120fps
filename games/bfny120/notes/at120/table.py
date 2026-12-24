"""speed and difficulty, original / way A (real codes), at equal real time"""
from cmpa import *
sg=lambda v: v-(1<<32) if v>>31 else v
def go(A,st,plan):
    m=M('bfny120',2 if A else 1,4,st,'games/bfny120/codes.txt' if A else None); T=[]
    h=0
    for k,t in plan:
        m.f(k,None,n=2 if A else 1); r=m.ram.view('<u4'); o,w=objs(r)
        h=next((x for x in o if w(w(x)+0x68)==0x02035A54),0)
        T.append((sg(w(h+0x4c)),sg(w(h+0x50)),w(0x02161324),w(0x02161330),w(0x02172A98),w(h+0x1a0)))
    return np.array(T)
for st in ('p0_0','p1_0'):
    a,b=(go(A,st,script('_*20 RIGHT*120')) for A in (0,1)); print(st,'run 2 s:',a[-1][0]-a[0][0],b[-1][0]-b[0][0],'steps',a[-1][4]-a[0][4],b[-1][4]-b[0][4])
    a,b=(go(A,st,script('_*20 B*30 _*70')) for A in (0,1)); f=lambda q:(q[:,1].min()-q[0][1],q[:,1].max()-q[0][1],int((q[:,1]!=q[0][1]).sum())); print(st,'jump: lowest, highest, steps in the air',f(a),f(b))
    a,b=(go(A,st,script('_*20 B*3 _*70')) for A in (0,1)); print(st,'short jump',f(a),f(b))
for st in ('p2_0','p5_0','p7_0','p12_0','p15_0','p16_0','p17_0','p18_0','p21_0'):
    for seed in (1,2,3):
        pl=[(k&~8,t) for k,t in chance(seed,900)]
        a,b=(go(A,st,pl) for A in (0,1)); hit=lambda q,c:int((np.diff(q[:,c].astype(int))<0).sum())
        print(st,'seed',seed,'15 s: health lost',a[0][2]-a[:,2].min(),b[0][2]-b[:,2].min(),'in hits',hit(a,2),hit(b,2),'| boss lost',a[0][3]-a[:,3].min(),b[0][3]-b[:,3].min(),'in',hit(a,3),hit(b,3),'| steps',a[-1][4]-a[0][4],b[-1][4]-b[0][4],flush=True)
