from play import *
ims=[]
for t0 in (3.4,3.6,3.7,3.8,3.9,4.0,4.1):
    m=M(1,1,'powA'); run(m,[(t0,(128,46),.05)],t0+.08)
    for i in range(6): ims.append(m.scr()[1:]); m.f(0,None,5)
sheet(ims,S+'/o/p.png',12)
from PIL import Image; q=Image.open(S+'/o/p.png'); q.resize((q.width//2,q.height//2)).save(S+'/o/p.png')
