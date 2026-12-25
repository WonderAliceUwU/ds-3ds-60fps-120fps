"""shot.py out.png state:seed:pic ... : way A, one picture of each"""
from cmpa import *
import wm
I=[]
for q in sys.argv[2:]:
    st,seed,pic=q.split(':'); pic=int(pic); m=M('bfny120',2,4,st,True); j=0
    for k,t in chance(int(seed),pic//2+2):
        for _ in range(2):
            if j<=pic: m.f(k&~8,None)
            j+=1
    I.append(np.array(m.screens())); del m
print(I[0].shape); wm.sheet(I,sys.argv[1],3,2)
