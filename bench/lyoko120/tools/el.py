"""Elements of the scene graph."""
from wm import *
def els(m):
    o=m.r(0x020ff554); n=m.r(o+8); end=o+4; k_=0
    while n!=end and k_<50:
        k_+=1; s=m.r(n+8)
        if m.r(s+0xc)&255:
            c=m.r(s+0x20)
            if c: yield s,c,0
            a=m.r(s+0x24)
            for i in range(m.r(s+0x28)):
                e=m.r(a+4*i)
                if e: yield s,e,m.r(e+8)
        n=m.r(n+4)
def words(m,e,n): return np.array([m.r(e+4*i) for i in range(n)],'<u4').view('<i4')
if __name__=="__main__":
    import sys,collections
    for s,k_ in(('lv','UP'),('rc',0),('hk',0),('t14','LEFT'),('boot','START'),('a6','DOWN')):
        m=M(1,1,s); m.f(k_,None,6); E=list(els(m)); c=collections.Counter((hex(x[0]),x[2],m.r(x[1]+0x14)&255 if x[2] else 1) for x in E); print(s,dict(c))
        prev={(e):words(m,e,45) for s_,e,t in E}; T={e:t for s_,e,t in E}
        m.f(k_); ch=collections.defaultdict(collections.Counter)
        for s_,e,t in els(m):
            if e in prev:
                w=words(m,e,45)
                for i in np.flatnonzero(w!=prev[e]): ch[t][hex(i*4)]+=1
        for t in ch: print('   type',t,dict(ch[t]))
