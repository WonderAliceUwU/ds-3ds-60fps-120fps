"""rooms.py [ids]: every room (st/lvXX), the same 300 steps in the original, 60 and 120: way of the hero, health, steps, pictures"""
from lib import *
from multiprocessing import Pool
import pickle
R=S+'/repo/games/'; s32=lambda v:v-(1<<32) if v>>31 else v
SC="10:RIGHT:45 25:B:3 70:LEFT:45 85:B:12 130:RIGHT:60 140:B:10 156:A:40 200:Y:4 210:Y:4 222:X:4 235:LEFT:40 245:B:10 262:A:30"; N=300
K=[0]*N
for p in SC.split():
    a,b,c=p.split(':')
    for i in range(int(a),min(N,int(a)+int(c))): K[i]|=k(b)
def one(q):
    st,F=q; m=M(0 if F==4 else 1,4,st,None if F==1 else R+('wos/codes.txt' if F==2 else 'wos120/codes.txt'))
    w=m.ram.view('<u4'); i=np.nonzero(w[0x200000//4:0x300000//4]==0x21352a4)[0]
    if not len(i): return st,F,None
    sm=0x2200000+4*int(i[0]); P=m.r(0x02145C5C); g=P+0x18; g0=m.r(g); H=m.r(sm+0x44); out=[]; fr=0; pic=0; last=None; t0=m.t
    for i in range(N):
        c=0
        if m.r(sm)!=0x21352a4 or m.r(sm+0x44)>>20!=0x22:
            j=np.nonzero(w[0x200000//4:0x300000//4]==0x21352a4)[0]
            if len(j): sm=0x2200000+4*int(j[0])
        H=m.r(sm+0x44)
        while (m.r(g)-(g0+(i+1)*F))&0x80000000 and c<60:
            m.f(K[i]); c+=1; fr+=1; b=arr(L.wm_fb(m.p,0),196608); h=hash(b.tobytes()); pic+=h!=last; last=h
        if c>=60 or m.r(0x02145C5C)!=P: break
        out.append((s32(m.r(m.r(H+0x30)+0x44)),s32(m.r(m.r(H+0x30)+0x48)),m.r(sm+0x14),s32(m.r(P+0x84)),float((m.scr()[0]&255).mean()) if i%10==9 else 0))
    return st,F,(out,fr,pic,m.t-t0)
if __name__=='__main__':
    ids=sys.argv[1:] or [f'lv{i:02x}' for i in range(0x4b)]; D={}
    with Pool(9,maxtasksperchild=1) as p:
        for s,F,r in p.imap_unordered(one,[(s,F) for s in ids for F in (1,2,4)]): D[s,F]=r
    pickle.dump(D,open('o/rooms.pkl','wb'))
