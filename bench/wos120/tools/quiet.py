from rooms import *
"""quiet.py: from each arXX state, in the original, the moments with every enemy and the hero standing on the ground, no shot in the air -> st/q_<ar>"""
VT={0x2133368:'E',0x21338c4:'E2',0x21340e8:'E3',0x21338e4:'B',0x2133c18:'B2',0x2134128:'B3'}
def mach(m,w=None):
    w=m.ram.view('<u4')[0x200000//4:0x300000//4]; o=[]
    for vt in (*VT,0x21352a4):
        for j in np.nonzero(w==vt)[0]:
            a=0x2200000+4*int(j)
            if m.r(a+0x44)>>20==0x22: o.append((a,vt))
    return o
def shots(m):
    w=m.ram.view('<u4')[0x200000//4:0x300000//4]; return [0x2200000+4*int(j) for j in np.nonzero(w==0x212d8e4)[0] if m.r(0x2200004+4*int(j))]
def pos(m,a): H=m.r(a+0x44); p=m.r(H+0x30); return s32(m.r(p+0x44))/4096,s32(m.r(p+0x48))/4096
def go(st):
    m=M(1,4,st); P=m.r(0x02145C5C); g=P+0x18; g0=m.r(g); best=None
    for t in range(700):
        b=m.r(g); c=0
        while m.r(g)==b and c<60: m.f(0); c+=1
        if c==60: break
        m.w(P+0x84,0x7000)
        if t<5: continue
        M_=mach(m); E=[(a,v) for a,v in M_ if v!=0x21352a4]; h=[a for a,v in M_ if v==0x21352a4]
        if not E or not h or shots(m): continue
        hs=m.r(h[0]+0x14); es=[m.r(a+0x14) for a,_ in E]; hx=pos(m,h[0]); ds=[abs(pos(m,a)[0]-hx[0]) for a,_ in E]; near=sum(d<120 for d in ds)
        if hs!=0 or not near: continue
        bad=sum(s not in(0,1,2,3) for s in es); sc=(bad,-near,t)
        if best is None or sc<best[0]: best=(sc,[(VT[v],m.r(a+0x14),round(d)) for (a,v),d in zip(E,ds)]); m.save('q_'+st)
    return st,best
if __name__=='__main__':
    with Pool(11,maxtasksperchild=1) as p:
        for r in p.imap(go,sys.argv[1].split(',')): print(*r)
