from wm import *
import collections
m=M(1,4); m.f(n=1300)
ims=[]
for i in range(14):
    m.f("START",n=6); m.f(n=60); ims.append(m.scr()); m.save("t%d"%i)
sheet(ims,"see.png",7)
