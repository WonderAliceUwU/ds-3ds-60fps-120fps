# projects the origin of every model part through the recorded stream: exact average of two steps against the averaged words
from wm import *
from scan import rk
import sys,random
C="repo/games/sonicrush120/codes.txt"; D=0x023B1800
AR=[0]*256
for o,n in {0x10:1,0x12:1,0x13:1,0x14:1,0x16:16,0x17:12,0x18:16,0x19:12,0x1a:9,0x1b:3,0x1c:3,0x20:1,0x21:1,0x22:1,0x23:2,0x24:1,0x25:1,0x26:1,0x27:1,0x28:1,0x29:1,0x2a:1,0x2b:1,0x30:1,0x31:1,0x32:1,0x33:1,0x34:32,0x40:1,0x50:1,0x60:1,0x70:3,0x71:2,0x72:1}.items():AR[o]=n
def words(m,p): 
    n=m.r(p); return m.ram[p-0x2000000+0x1400:p-0x2000000+0x1400+4*n].copy().view("<i4")
def parse(w):
    i=0;out=[]
    while i<len(w):
        op=int(w[i])&0xffffffff;i+=1
        if op==0xFE: out.append((0xFE,w[i:i+2]));i+=2;continue
        while op:
            c=op&255;out.append((c,w[i:i+AR[c]]));i+=AR[c];op>>=8
    return out
def run(ops):
    I=np.eye(4);P=I.copy();V=I.copy();st={};stk=[];mode=0;pst=I;res=[]
    for c,a in ops:
        a=np.asarray(a,float)/4096 if c>=0x16 and c<=0x1c else a
        def M43(a): x=np.eye(4);x[:,:3]=a.reshape(4,3);return x
        def S3(a): x=np.diag([a[0],a[1],a[2],1.]);return x
        def T(a): x=np.eye(4);x[3,:3]=a;return x
        def R3(a): x=np.eye(4);x[:3,:3]=a.reshape(3,3);return x
        cur=P if mode==0 else V
        if c==0x10: mode=int(a[0])&3;continue
        if mode==3 : 
            continue
        if c==0x15:cur=I.copy()
        elif c==0x16:cur=a.reshape(4,4)
        elif c==0x17:cur=M43(a)
        elif c==0x18:cur=a.reshape(4,4)@cur
        elif c==0x19:cur=M43(a)@cur
        elif c==0x1a:cur=R3(a)@cur
        elif c==0x1b:cur=S3(a)@cur
        elif c==0x1c:cur=T(a)@cur
        elif c==0x11:
            if mode==0:pst=cur
            else:stk.append(cur)
        elif c==0x12:
            if mode==0:cur=pst
            else:
                n=int(a[0])&63;n=n-64 if n>31 else n
                for _ in range(max(n,0)):
                    if stk:cur=stk.pop()
        elif c==0x13 and mode: st[int(a[0])&31]=cur
        elif c==0x14 and mode: cur=st.get(int(a[0])&31,I)
        elif c==0xFE or c==0x40:
            q=np.array([0,0,0,1.])@V@P; res.append(((q[0]/q[3])*128,(q[1]/q[3])*96) if abs(q[3])>1e-6 else (9e9,9e9))
        if mode==0:P=cur
        else:V=cur
    return np.array(res)
for z in sys.argv[1:]:
    m=M(0,4,state=z,codes=C); r=random.Random(4); E=[];
    for i in range(1000):
        if i%40==0:key=rk(r,0)
        m.f(key)
        if i>400 and i%9==0 and m.r(D+28):
            A=parse(words(m,m.r(D+13*4)));B=parse(words(m,m.r(D+14*4)))
            if [a[0] for a in A]!=[b[0] for b in B]: continue
            H=[(a[0], a[1]-((a[1]-b[1])>>1) if a[0] in(0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c) else a[1]) for a,b in zip(A,B)]
            try: x,y,h=run(A),run(B),run(H)
            except Exception as e: print(z,e);break
            g=(np.abs(x-y).max(1)<40)&(np.abs(x).max(1)<200)
            E+=list(np.abs(h-(x+y)/2)[g].max(1))
    E=np.array(E); print(z,len(E),"px off the middle: median %.3f p99 %.3f max %.3f"%((np.median(E),np.percentile(E,99),E.max()) if len(E) else (0,0,0)))
