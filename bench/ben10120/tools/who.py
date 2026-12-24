# who.py STATE SEED ADDR FROM TO [kind]: writers of a word by step, original against 120
from exact import *
st,seed,a,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3],16),int(sys.argv[4]),int(sys.argv[5]); kd=int(sys.argv[6]) if len(sys.argv)>6 else 1
keys=script(seed,hi+2)
for R,co in((1,None),(2,CO)):
    vals={}; armed=[0]
    def snap(i,m):
        if i>=lo: vals[i]=(m.r(a),L.wm_lag(m.p))
    m=M(R,1 if R==1 else 4,state=st,codes=co); cnt=[0]; log=[]
    @C.CFUNCTYPE(None,U,C.POINTER(U))
    def cb(pc,r):
        if pc&~1!=0x204027c: 
            return
        cnt[0]+=1
    exec_on(0x0204027c); L.wm_cb(cb); mem_on(a,a+4,kd); L.wm_evclr()
    while cnt[0]<=hi:
        c=cnt[0]; j=0
        while cnt[0]==c and j<600: 
            m.f(keys[c]); j+=1
        e=m.events()
        if c>=lo:
            log.append(f"step {c} fr{j} val {m.r(a):x} | "+" ".join(f"l{x['line']} pc{x['pc']:x} lr{x['lr']:x}" for x in e if int(x['addr'])&~3==a))
    L.wm_exec_off(); mem_off(); print("R",R); print("\n".join(log))
