"""img.py state seed steps [arm9]: every picture of the original must be one of the 120 version's. OA=arm9 of the original"""
from cmp import *
import mmap
if __name__=="__main__":
    z=sys.argv[1];seed=int(sys.argv[2]);N=int(sys.argv[3]);a=int(sys.argv[4]) if len(sys.argv)>4 else 4
    r=random.Random(seed);keys=[]
    for i in range(N):
        if i%20==0:key=rk(r,0)
        keys.append(key)
    sh=mmap.mmap(-1,N*2*192*256*4); OR=np.frombuffer(sh,"<u4").reshape(N,2,192,256)
    if (pid:=os.fork())==0 if sys.version_info>=(3,8) else False:
        try:
            o=M(1,int(os.environ.get("OA","2")),state=z); exec_on(AT);L.wm_cb(C_.cast(snap,C_.c_void_p));HIT[1]=0
            for i in range(N):
                step(o,keys[i]); OR[i]=o.scr()
        finally: os._exit(0)
    m=M(0,a,state=z,codes=C); exec_on(AT);L.wm_cb(C_.cast(snap,C_.c_void_p));HIT[1]=0
    p=m.scr();ch=np.zeros(2,int);fr=0;late=0;keep=[]
    for i in range(N):
        h=HIT[0];n=0;f=[]
        while HIT[0]==h:
            m.f(keys[i],touch=TT());n+=1;fr+=1;q=m.scr();ch+=(q!=p).any((1,2));p=q;f.append(q)
            if n>400: raise SystemExit("STUCK")
        L.wm_evclr(); late+=n!=2; keep.append(f[-2:])
    os.waitpid(pid,0)
    oc=sum((OR[i]!=OR[i-1]).any((1,2)).astype(int) for i in range(1,N)); bad=[]
    offs=[]
    for off in (-1,0,1):   # which of our pictures shows the original's: the same for the whole run
        t=0
        for i in range(5,N-5,7):
            c=[x for j in(i-1,i,i+1) for x in keep[j][-2:]]; q=c[len(keep[i-1][-2:])+off] 
            t+=((q^OR[i])&0xFCFCFC!=0).sum()
        offs.append((t,off))
    off=min(offs)[1]
    for i in range(5,N-5):
        c=[x for j in(i-1,i,i+1) for x in keep[j][-2:]]; q=c[len(keep[i-1][-2:])+off]
        s=min(((((q^OR[j])&0xFCFCFC)!=0).sum((1,2)) for j in ((i-1,i,i+1) if os.environ.get('BEST') else (i,))),key=lambda x:x.sum())
        if s.sum(): bad.append((int(s.sum()),i,s.tolist(),q,OR[i].copy()))
    print(z,"frames/step %.3f"%(fr/N),"irregular",late,"changed/step",(ch/N).round(2),"original",(oc/N).round(2),"off",off,"bad",len(bad),"worst",[b[:3] for b in sorted(bad,key=lambda b:-b[0])[:4]])
    if bad:
        b=sorted(bad,key=lambda b:-b[0])[:3]; sheet([x for t in b for x in(t[4],t[3])],f"img_{z}.png",6)
