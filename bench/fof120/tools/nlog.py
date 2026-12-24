"""nlog.py state "{sec:(key,dur)}" secs : what the 2D nodes do per logic step in the original"""
import sys,collections; from wm import *
def nodes(m,g):
    out=[];fl=m.rb(g+0x125a)&1
    b=g+(0x48 if fl else 0x448)
    for l in range(256):
        p=m.r(b+4*l)
        while p:
            w=[m.r(p+4*i) for i in range(7)]; d=w[5]
            out.append(((d or (w[6]&0xffff)),w[3]&0xffff,(w[3]>>16)&0xff,l,(w[2]&0xffff)-((w[2]&0x8000)<<1),((w[2]>>16)&0xffff)-((w[2]>>16&0x8000)<<1),m.rb(d+0x12) if d else 1)); p=w[0 if fl else 1]
    return out
def main():
    st=sys.argv[1]; ks=eval(sys.argv[2]); secs=float(sys.argv[3]); m=M(1,1,st); prev={}; H=collections.Counter(); n=0
    snap={}
    exec_on(0x0208F190)
    while m.t<secs:
        k=0
        for t,(key,d) in ks.items():
            if t<=m.t<t+d: k=key
        m.f(k); 
        # nodes are gone at frame end: rebuild positions from the shadow instead
        for g in (0x2131cf8,0x2132fc4):
            sh=np.frombuffer(bytes(m.ram[(m.r(g+0x1050)-0x2000000):][:0x400]),'<u2').reshape(128,4)
            o=[(int(a[2])&0x3ff,int(a[2])>>10,int(a[0])>>14,int(a[1])>>14,int(a[1])&511,int(a[0])&255,(int(a[0])>>8)&3) for a in sh if (a[0]>>8)&3!=2]
            if o==prev.get(g): continue
            p=prev.get(g,[]); prev[g]=o; same=[x[:4] for x in o]==[x[:4] for x in p]
            if same:
                d=collections.Counter(((a[4]-b[4]+256)%512-256,a[5]-b[5]) for a,b in zip(o,p)); d.pop((0,0),0)
                print('%.2f %s same n=%d moves %s'%(m.t,'A' if g==0x2131cf8 else 'B',len(o),dict(d)))
            else: 
                import difflib; s=difflib.SequenceMatcher(None,[x[:4] for x in p],[x[:4] for x in o],autojunk=False)
                eq=[(p[i+q],o[j+q]) for i,j,z in s.get_matching_blocks() for q in range(z)]
                d=collections.Counter(((a[4]-b[4]+256)%512-256,a[5]-b[5]) for b,a in eq); d.pop((0,0),0)
                print('%.2f %s DIFF n=%d->%d eq=%d moves %s'%(m.t,'A' if g==0x2131cf8 else 'B',len(p),len(o),len(eq),dict(d)))
if __name__=='__main__': main()
