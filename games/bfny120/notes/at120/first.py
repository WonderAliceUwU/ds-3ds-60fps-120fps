"""first.py seed steps states... : first step where something other than tiny place/speed changes, and by how much the hero is apart over time"""
from cmpa import *
seed,N=int(sys.argv[1]),int(sys.argv[2])
sg=lambda v: v-(1<<32) if v>>31 else v
POS={0x3c,0x40,0x4c,0x50,0x54,0x58,0x5c,0x60,0x64,0x68,0x94,0x98,0x9c,0xa0,0xe8,0xec,0x114,0x118,0x11c}
f=noearly() if 'keep' not in os.environ else 'out/bfny120/noearly.txt'
for st in sys.argv[3:]:
    plan=[(0,None)]*8+[(k&~8,None) for k,t in chance(seed,N)]
    m,a,fa=run(st,None,plan); del m
    m,b,fb=run(st,f,plan); mode=m.r(0x023D9004); CAMP[0]=m.r(0x023D9094); del m
    n=min(len(a),len(b)); tiny=None; big=None; txt=''
    def hero(o,w): return next((x for x in o if w(w(x)+0x68)==0x02035A54),0)
    ap=[]
    for i in range(n):
        if a[i] is None or b[i] is None: break
        oa,wa=objs(a[i]); ob,wb=objs(b[i]); h=hero(oa,wa); h2=hero(ob,wb)
        if h and h2 and i%30==0: ap.append(max(abs(sg(wa(h+q))-sg(wb(h2+q))) for q in (0x4c,0x50)))
        if big is None:
            if oa!=ob: big=i; txt=f'objects {len(oa)} {len(ob)}'; continue
            for x in oa:
                for q in range(0x1C,0x2C0,4):
                    u,v=wa(x+q),wb(x+q)
                    if u!=v:
                        if q in (0x28c,0x2a0,0x1c4,0x1d8,0x23c,0x240) : continue
                        if q in POS and abs(sg(u)-sg(v))<0x60: tiny=tiny or (i,f'{x:08X}+{q:X}/{wa(wa(x)+8):08X}'); continue
                        big=i; txt+=f' {x:08X}/{wa(wa(x)+8):08X}+{q:X} {u:X}/{v:X}'
                if len(txt)>160: break
    print(st,'steps',len(a),len(b),'pics',fa,fb,'mode',mode,'tiny',tiny,'BIG',big,txt[:230],'\n    hero apart',ap,flush=True)
