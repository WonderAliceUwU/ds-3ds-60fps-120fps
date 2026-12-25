"""acts.py [ids hex]: every movement action (0-0x70) forced on the player, original / codes: last movement, end, highest"""
from go import *
import multiprocessing as mp
def one(a):
    out=[]
    for cf,c in (((1,4),None),((2,4),CODES)):
        m=M(*cf,"bk0",c); m.f(n=30*cf[0]); O=m.r(m.r(FS+0x40)+0x30)
        # one step after a step's start, so that both begin on the same footing
        for _ in range(1): m.f(n=4)
        m.w(O+ACT,a); m.w(O+STP,0); m.w(O,(m.r(O)|0x10)&~0x20); t0=m.t; last=0; hi=0; done=None; p=None
        while m.t-t0<1.6:
            m.f(); q=tuple(m.r(O+0x70+4*i) for i in range(12)); 
            if p and q!=p: last=m.t-t0
            p=q; hi=max(hi,max(abs(np.int32(np.uint32(x)))/65536 for x in q[3:]))
            if done is None and m.r(O)&0x20: done=m.t-t0
            if m.r(FS+0x10): break
        out.append((round(last,2),done and round(done,2),tuple(round(float(np.int32(np.uint32(x)))/65536,2) for x in q[:3]),round(float(hi),2)))
    return a,out
ACT,STP=0xA4,0xA8
if __name__=="__main__":
    M(1,4,"boot60").save("bk0") if not os.path.exists(S+"/st/bk0.mln") else 0
    ids=[int(x,16) for x in sys.argv[1:]] or range(0x71)
    bad=0
    with mp.get_context("spawn").Pool(4) as P_:
        for a,(o,c) in P_.imap(one,ids):
            w=abs(o[0]-c[0])>.045 or o[2]!=c[2] or abs(o[3]-c[3])>.13 or abs((o[1] or 0)-(c[1] or 0))>.045; bad+=w
            if w or len(ids)<20: print("%02X"%a,o,c,"<-" if w else "",flush=True)
    print(len(ids),"actions",bad,"different")
