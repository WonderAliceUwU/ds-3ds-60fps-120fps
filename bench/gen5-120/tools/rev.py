# rev.py scene...: how many times each layer (place, rotation, size) and sprite turns back from one picture to the next, original against 120
import sys; NM=sys.argv[1:]; sys.argv[1:]=[]
from tour import *
import collections
c=codefile()
try:
    from scn import SC2; SC.update(SC2)
except ImportError: pass
SC.setdefault("pre",("prebat",[("LEFT",None,60),(0,None,700)]+touch(128,80,60)+touch(60,40,400)))
def series(n,rf):
    st,seq=SC[n]; st="title120" if n=="title" and rf==2 else st; m=M(rf,4,st,c if rf==2 else None); R=[];O=[]; aff=[0x04000020,0x04000030,0x04001020,0x04001030]
    sh={a:0 for a in range(0)}; cur={}
    mem_on(0x04000020,0x04000040); mem_on(0x04001020,0x04001040)
    for k_,t,s in seq:
        for _ in range(rf*s):
            m.f(k_,t); g=np.zeros(35,'<i4'); L.wm_regs2d(m.p,g.ctypes.data)
            # writes from line 192 on count for the next picture: the last ones before it is drawn
            for e in m.events():
                if e['kind']==4: cur[int(e['addr'])]=int(e['val'])
            d={}
            for e in(0,1):
                for l in range(4):
                    if g[17*e]>>(8+l)&1:
                        d[(e,l,'x')]=int(g[17*e+5+l]);d[(e,l,'y')]=int(g[17*e+9+l])
                for l in (2,3):
                    b=0x04000000+0x1000*e+0x10*l
                    if g[17*e]>>(8+l)&1 and b in cur: d[(e,l,'size')]=((cur[b]&0xffff)^0x8000)-0x8000
            R.append(d)
            q=m.oam.view('<u2').reshape(-1,4); O.append({(i,int(q[i,2])):(int(q[i,1]&511),int(q[i,0]&255)) for i in range(256) if g[17*(i>>7)]>>12&1 and (q[i,0]>>8&3)!=2 and (q[i,0]&255)<192})
    mem_off(); return R,O
def turns(S,wrap):
    c_=collections.Counter(); ex={}
    for i in range(1,len(S)-1):
        for k in S[i]:
            if k in S[i-1] and k in S[i+1]:
                a,b,z=S[i-1][k],S[i][k],S[i+1][k]
                for x,(p,q,r) in enumerate(zip(a,b,z) if isinstance(a,tuple) else [(a,b,z)]):
                    d1=(q-p+wrap//2)%wrap-wrap//2 if wrap else q-p; d2=(r-q+wrap//2)%wrap-wrap//2 if wrap else r-q
                    if d1*d2<0 and max(abs(d1),abs(d2))>1: c_[k]+=1; ex.setdefault(k,(i,p,q,r))
    return c_,ex
if __name__=="__main__":
    for n in NM:
        (Ro,Oo),(Rc,Oc)=series(n,1),series(n,2)
        a,_=turns(Ro,512); b,ex=turns(Rc,512); p,_=turns(Oo,512); q,exq=turns(Oc,512)
        worse=[(k,a[k],b[k],ex[k]) for k in b if b[k]>a[k]]; ws=[(k,p[k],q[k],exq[k]) for k in q if q[k]>p[k]]
        print(G,n,"layers turn back: orig",sum(a.values()),"120",sum(b.values()),worse[:4],"| sprites: orig",sum(p.values()),"120",sum(q.values()),len(ws),ws[:4],flush=True)
