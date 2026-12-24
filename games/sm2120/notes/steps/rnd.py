"""rnd.py STEPS SEED state...: random play (seed 0: hands off), original against prototype: where the hero is, its state, health, clock"""
from lib import *
def tr(st,seq,A,n):
    m=machine(st,A); out=[]; H=[0]; s=lambda v:v-(1<<32) if v>>31 else v
    def hook(pc,r): H[0]=r[0]
    def each(k,m):
        g=lambda a:s(m.r(a)); h=H[0]
        out.append([g(h+0x298),g(h+0x29c),g(h+0x388),g(0x215B3EC),g(0x21581B0),g(0x215B440),g(0x215B444)] if h else [0]*7)
    play(m,A,seq,n,each,(HERO,),hook); m.shot(f"{ROOT}/out/sm2120/r_{st}_{int(A)}.png"); return np.array(out)
if __name__=="__main__":
    n,seed=int(sys.argv[1]),int(sys.argv[2])
    hits=lambda q:[(int(i),int(d)) for i,d in enumerate(np.diff(q[:,3])) if d<0][:14]
    seq=script('_*%d'%n) if seed==0 else [(0 if k&wm.KEY["START"] else k,t) for k,t in chance(seed,n)]
    for st in sys.argv[3:]:
        o=tr(st,seq,False,n);p=tr(st,seq,True,n); k=min(len(o),len(p));o,p=o[:k],p[:k]
        d=np.maximum(abs(o[:,0]-p[:,0]),abs(o[:,1]-p[:,1])); f=lambda t:int(np.argmax(d>t)) if (d>t).any() else k
        path=lambda q:int(np.abs(np.diff(q[1:,:2],axis=0)).clip(0,2000).sum())
        print(f"{st} s{seed} n{k} apart>300 at {f(300)} >2000 at {f(2000)} | travel {path(o)} {path(p)} | states {len(np.nonzero(np.diff(o[:,2]))[0])} {len(np.nonzero(np.diff(p[:,2]))[0])} | health {o[-1,3]} {p[-1,3]} hits {hits(o)} {hits(p)} tick {o[-1,4]} {p[-1,4]} clock {o[-1,5]} {p[-1,5]} left {o[-1,6]} {p[-1,6]}",flush=True)
