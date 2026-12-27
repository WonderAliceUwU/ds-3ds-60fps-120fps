import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from us import *
from collections import Counter
for new in (0,1):
  for name,seq in (("fast",12),("slow",40)):
    mm=loadu("un4" if SIX else "ub4",new); c=Counter(); ob=[0]
    def f(pc,r):
        if pc==0x209a698: c["small" if r[2] else "big"]+=1
        elif pc==0x209ae08: c["sound"]+=1
        else: ob[0]=r[0]
    cb=CALLBACK(f); wm.exec_on(0x209a698,0x209ae08,0x209a7c0); L.wm_cb(C.cast(cb,C.c_void_p)); j=None
    for i in range(480 if not new else 480*FR):
        t=i/(2 if not new else 2*FR); k=t%60; n=int(t/60)
        if ob[0] and j is None: j=sg(mm.r(ob[0]+44))
        mm.f(0,touch=(60 if n%2==0 else 200,int(50+min(k-4,seq)*84/seq)) if 4<=k<50 else None,n=1)
    print(LAB if new else "30 ",name,dict(c),"milk in the jar",round((sg(mm.r(ob[0]+44))-j)/4096,1)); wm.hooks_off(); wm.events()
