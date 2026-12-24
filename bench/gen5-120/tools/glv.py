# side by side: original software | original OpenGL | 120 software | 120 OpenGL, at a few steps
from glk import *
n=sys.argv[1]; st,seq=SC[n]; T=[int(x) for x in sys.argv[2:]]; ims=[]
r=[go(("title120" if n=="title" and rf==2 else st),seq,cd,rf,gl) for cd,rf,gl in ((None,1,0),(None,1,1),(c,2,0),(c,2,1))]
for t in T: ims+=[r[0][t],r[1][t],r[2][2*t],r[3][2*t],r[3][2*t+1]]
sheet(ims,"see.png",10)
