"""Switches dragged slowly along their track: new pictures of the lower screen, original and codes. 1.5 pixels a step: every other move is of
one pixel and has nothing in between, so 114 of 152 is all there can be."""
from minirun import *
for st,x,y,dx in (("mg19",204,58,-1.5),("mg03",204,58,-1.5),("mg06",44,130,1.5)):
    seq=TAP+[(0,(x,y))]*6+[(0,(int(x+dx*i),y)) for i in range(80)]
    for c in (0,1):
        m=M("sm2120",2 if c else 1,4 if c else 2,st,codes=bool(c)); last=None; n=0; t=0; pos=[]
        for i,q in enumerate(seq):
            for _ in range(2 if c else 1):
                m.f(*q)
                p=m.screens()[1]
                if last is not None and i>=len(TAP)+10: n+=(p!=last).any(); t+=1; q2=np.nonzero((p!=last).any(0))[0]; pos.append((int(q2.min()),int(q2.max())) if len(q2) else 0)
                last=p
        print(st,c,"new",n,"of",t,pos[20:34],m.r(0x215B438))
