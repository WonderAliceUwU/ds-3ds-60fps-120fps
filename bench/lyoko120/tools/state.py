"""state.py state script : when each step starts, the fields of every object: original against codes, step by step"""
from half import *
import collections, ctypes as C
def rec(R,s,sc,c):
    m=M(R,4,s,c); m.f(0,None,2 if R==1 else 4); out=[]
    def cb(*a):
        d={}
        for s_,e,ty in els(m):
            if ty==0: d[(e,0)]=words(m,e+0x38,12)
            else:
                d[(e,ty)]=words(m,e,42 if ty==2 else 33 if ty==1 else 14 if ty==4 else 15)
                if ty==4 and m.r(e+0x1c): 
                    b=m.r(e+0x1c); n=min(m.r(b+0xc),64)
                    if n: d[(e,40)]=words(m,m.r(b+8),13*n)
        out.append(d)
    f=C.CFUNCTYPE(None,C.c_uint32)(cb); exec_on(0x0202ECA4); L.wm_cb(f)
    for ks,t in seq(s,sc): m.f(ks,t,R)
    L.wm_cb(None); exec_off(); m.events(); return out
if __name__=="__main__":
    s,sc=sys.argv[1:3]; a=rec(1,s,sc,None); b=rec(2,s,sc,C_)
    def cmp(x,y):
        r=collections.Counter()
        for k_ in x:
            if k_ not in y: r[(k_[1],'gone')]+=1; continue
            u,v=x[k_],y[k_]
            if len(u)!=len(v): r[(k_[1],'len')]+=1; continue
            for i in np.flatnonzero(u!=v): r[(k_[1],hex(4*(i%13 if k_[1]==40 else i)))]+=1
        return r
    off=min(range(-3,4),key=lambda o:sum(sum(cmp(a[i],b[i+o]).values()) for i in range(10,60,7)))
    T=collections.Counter();first={}
    for i in range(6,len(a)-6):
        if i+off<len(b):
            for k_,n in cmp(a[i],b[i+off]).items(): T[k_]+=n; first.setdefault(k_,i)
    print(s,'offset',off,'steps',len(a),len(b)); print('  ',{k_:(n,'from',first[k_]) for k_,n in T.most_common(25)})
