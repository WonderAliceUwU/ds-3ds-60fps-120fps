from state import *
def rec2(R,s,sc,c):
    m=M(R,4,s,c); m.f(0,None,2 if R==1 else 4); out=[]
    def cb(*a):
        d={}
        for s_,e,ty in els(m):
            v=m.r(e+0x10)
            if ty==1 and v:
                x=m.r(v+0x48)
                for q in range(min(m.r(v+0x4c),40)):
                    w=x+0x80*q
                    if m.r(w+0x6c)&255:
                        for j in range(min(m.r(w+0x64),4)): pp=m.r(m.r(w+0x60)+4*j); d[(e,'tex',q,j)]=(m.r(pp),m.r(m.r(pp+8)+4)&0xffff)
        d['oam']=m.oam.copy(); out.append(d)
    f=C.CFUNCTYPE(None,C.c_uint32)(cb); exec_on(0x0202ECA4); L.wm_cb(f)
    for ks,t in seq(s,sc): m.f(ks,t,R)
    L.wm_cb(None); exec_off(); m.events(); return out
s,sc=sys.argv[1:3]; a=rec2(1,s,sc,None); b=rec2(2,s,sc,C_); n=0
for i in range(6,min(len(a),len(b))):
    x,y=a[i],b[i]; t=[(hex(k_[0]),k_[2:],[hex(z) for z in x[k_]],[hex(z) for z in y.get(k_,())]) for k_ in x if k_!='oam' and x[k_]!=y.get(k_)]
    o=np.flatnonzero((x['oam'].view('<u2').reshape(-1,4)[:,:3]!=y['oam'].view('<u2').reshape(-1,4)[:,:3]).any(1)) 
    if t or len(o):
        n+=1
        if n<6 or n%20==0: print(s,i,'tex',t[:3],len(t),'oam',[(int(j),x['oam'].view('<u2').reshape(-1,4)[j].tolist(),y['oam'].view('<u2').reshape(-1,4)[j].tolist()) for j in o[:4]],len(o))
print(s,'different',n,len(a),len(b))
