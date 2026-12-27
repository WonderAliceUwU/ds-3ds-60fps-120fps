import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from us import *
for new in (0,1):
    mm=loadu("un4" if SIX else "ub4",new); ob=[0]; cb=CALLBACK(lambda pc,r:ob.__setitem__(0,r[0])); wm.exec_on(0x209a7c0); L.wm_cb(C.cast(cb,C.c_void_p)); mm.f(0,n=8); wm.hooks_off(); wm.events()
    T=[[] for _ in range(40)]; old=[None]*40
    for i in range(120*FR if new else 120):
        k=i/(2*FR if new else 2)%60
        mm.f(0,touch=(60,int(50+min(k-4,12)*7)) if 4<=k<50 else None,n=1)
        for d in range(40):
            p=mm.r(ob[0]+100+4*d); v=mm.r(p+20); x,y=(v&0xffff)-(v>>15&1)*65536,(v>>16)-(v>>31)*65536
            if old[d] is None or y<old[d]-20: T[d].append([])
            T[d][-1].append((x,y)); old[d]=y
    F=[f for t in T for f in t if 99<=f[0][1]<=103 and f[-1][1]>=200]; m=2*FR if new else 2
    n=[next(i for i,q in enumerate(f) if q[1]>=200)/m for f in F]
    print(LAB if new else "30",len(F),"drops; 1/30 s to fall",round(float(np.mean(n)),1),"x moved",round(float(np.mean([f[-1][0]-f[0][0] for f in F])),1),"y each 1/30:",[q[1] for q in F[0][::m]][:16])
