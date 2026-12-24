# turns whose picture changed but whose half-way picture did not: what had changed
from tour import *
import collections
REG=dict(win=[0x04000040,0x04000044,0x04001040,0x04001044,0x04000048,0x04001048,0x0400004A,0x0400104A],alpha=[0x04000050,0x04000052,0x04001050,0x04001052],evy=[0x04000054,0x04001054],bright=[0x0400006C,0x0400106C])
for n in sys.argv[1:]:
    st,seq=SC[n]; m=M(1,4,st); mo=M(2,4,st,S+"/%s_all.txt"%G); C_=collections.Counter(); ex={}; mem_on(0x04000040,0x04000056); mem_on(0x04001040,0x04001056)
    S_=[]; cur={}
    for k_,t,s in seq:
        for _ in range(2*s):
            mo.f(k_,t)
            for e in mo.events(): 
                if e['kind'] in(2,4): cur[int(e['addr'])]=int(e['val'])
            q=mo.oam.view('<u2').reshape(-1,4); g=np.zeros(35,'<i4'); L.wm_regs2d(mo.p,g.ctypes.data)
            S_.append(dict(scr=[z.tobytes() for z in mo.scr()],oam=[q[a:a+128,:2].tobytes() for a in(0,128)],drw=[q[a:a+128,2].tobytes() for a in(0,128)],rot=[q[a:a+128,3].tobytes() for a in(0,128)],lay=[g[:17].tobytes(),g[17:34].tobytes()],pal=[mo.pal[:0x400].tobytes(),mo.pal[0x400:].tobytes()],win=[tuple(cur.get(x+0x1000*e,0) for x in(0x04000040,0x04000042,0x04000044,0x04000046)) for e in(0,1)],alpha=[tuple(cur.get(x+0x1000*e,0) for x in(0x04000050,0x04000052,0x04000054)) for e in(0,1)],mb=[mo.rh(0x0400006C),mo.rh(0x0400106C)]))
    mem_off()
    for e in(0,1):
        sw=(mo.r(0x04000304)>>15&1); 
        ph=0
        for i in range(2,len(S_)-1):
            a,b,z=S_[i-1],S_[i],S_[i+1]
            # changed only once within a turn: picture i equal to i-1, i+1 different, and i-2 different or equal
            if b['scr'][e]!=z['scr'][e] and b['scr'][e]==a['scr'][e]:
                eng=e^(1-sw)
                w='+'.join(k for k in('oam','drw','rot','lay','pal','win','alpha','mb') if b[k][eng]!=z[k][eng]) or 'tiles'
                C_[(e,w)]+=1; ex.setdefault((e,w),i)
    print(G,n,[(k,v,ex[k]) for k,v in C_.most_common(9)],flush=True)
