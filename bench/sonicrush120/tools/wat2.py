from wm import *
import sys,random
from scan import rk
C="repo/games/sonicrush120/codes.txt"
a=int(sys.argv[1]); m=M(0,a,state="z21",codes=C); o=[]
r=random.Random(1)
for i in range(400):
    if i%40==0:key=rk(r,0)
    m.f(key); s=m.scr()
    o.append(int((s[1][60:100]>>16&255).sum()//1000))
d=np.diff(o); print("x%d"%a,"dips",[ (i,o[i-1],o[i],o[i+1]) for i in range(20,398) if o[i]<o[i-1]-60 and o[i]<o[i+1]-60][:20])
