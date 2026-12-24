"""busy.py A9 "state:script"...: lines (263 = one VBlank) from the start of the step and of the real drawing to the wait"""
from run1 import *
A=int(sys.argv[1])
for a in sys.argv[2:]:
    s,_,sc=a.partition(":"); m=M(2,A,s,C_); m.f(0,None,8); m.events(); exec_on(0x0205BC14,0x020571E0,0x020571D4,0x0204D930,0x020564A4)
    for it in sc.split():
        k_,_,c=it.partition("*"); m.f(0 if k_=='_' else k_,None,int(c))
    e=m.events(); exec_off(); fr=0; t0=None; r={'step':[], 'real':[]}; w=None; T=0
    for x in e:
        pc=x['pc']; ln=int(x['line'])
        if pc==0x0204D930: fr+=1
        t=(fr*263+(ln-192)%263)
        if pc==0x0205BC14: t0=t; w='step'
        elif pc==0x020564A4 and w is None: t0=t; w='real'
        elif pc in(0x020571E0,0x020571D4) and w: r[w].append(t-t0); w=None
    print(A,a,{q:(len(v),int(np.median(v)) if v else 0,max(v,default=0),sum(x>263 for x in v)) for q,v in r.items()})
