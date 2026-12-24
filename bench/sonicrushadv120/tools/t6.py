# geometry writes of step I: original against the real picture of the 120 version
exec(open("sra/t2.py").read().split("if __name__")[0]); st=sys.argv[1]; I=int(sys.argv[2]); K=keys(SEED)
def grab(codes):
    m=SM(st,refresh=0 if codes else 1,codes=codes); c0=m.r(CNT); n=0; out=[]
    while n<I+2:
        if n>=I-2 and not out: mem_on(0x4000400,0x4000600,1); L.wm_evclr()
        m.f(K[n]); n=m.r(CNT)-c0
        if n>=I-2: out+=[(int(x[2]),int(x[3]),int(x[0]),n) for x in m.events()]
        L.wm_evclr()
    mem_off(); segs=[[]]
    for e in out:
        segs[-1].append(e)
        if e[0]==0x4000540: segs.append([])
    return segs
R={}
for c in(None,CO):
    s=grab(c); R[bool(c)]=s
    for q in s: print("ours" if c else "orig",len(q),"step",q[0][3] if q else "","first pc",[hex(x[2]) for x in q[:1]],"last",[(hex(x[0]),hex(x[1])) for x in q[-1:]])
np.save("sra/t6.npy",np.array([R[False],R[True]],dtype=object),allow_pickle=True)
