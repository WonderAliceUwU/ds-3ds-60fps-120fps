import sys; A=sys.argv[1:]; sys.argv[1:]=[]
from glb import *
n,i0,k,what=A[0],int(A[1]),int(A[2]),A[3]; st,seq=SC[n]
def go2(rf):
    m=M(rf,4,st,c if rf==2 else None); t=0; o=[]
    a,b=(i0,i0+k) if rf==2 else (i0//2-8,i0//2+k//2+8)
    for k_,tc,s in seq:
        for _ in range(rf*s):
            m.f(k_,tc)
            if a<=t<b:
                g=np.zeros(35,'<i4'); L.wm_regs2d(m.p,g.ctypes.data)
                if what[0]=='l': e,l=int(what[1]),int(what[2]); o.append((int(g[17*e+5+l]),int(g[17*e+9+l])))
                else:
                    q=m.oam.view('<u2').reshape(-1,4); lo,hi=(0,128) if what[1]=='0' else (128,256); x0,y0,x1,y1=map(int,what[2:].split(","))
                    o.append([(i-lo,int(q[i,1]&511),int(q[i,0]&255),int(q[i,2]&1023),int(q[i,3-0]) if 0 else int(q[i,0]>>8)) for i in range(lo,hi) if (q[i,0]>>8&3)!=2 and x0<=(q[i,1]&511)<=x1 and y0<=(q[i,0]&255)<=y1])
            t+=1
            if t>b: return o
    return o
for rf in (2,1):
    print("120" if rf==2 else "orig"); r=go2(rf)
    if what[0]=='l': print([y for x,y in r],set(x for x,y in r))
    else:
        for i,z in enumerate(r): print((i0 if rf==2 else i0//2-8)+i,z[:7])
