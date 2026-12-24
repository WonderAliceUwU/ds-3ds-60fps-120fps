import sys,time
from wm import *
from PIL import Image
t=time.time(); m=M(1,1); ims=[]
for i in range(48):
    m.f(0,n=50); 
    if i>20: m.f("START",n=4)
    ims.append(m.scr())
sheet(ims,"boot.png",12); print(time.time()-t); m.save("boot")
