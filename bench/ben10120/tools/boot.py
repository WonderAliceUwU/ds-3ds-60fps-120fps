from wm import *
m=M(1,1); ims=[]
for i in range(60*24):
    m.f("START" if i%60<4 and i>600 else 0)
    if i%60==59: ims.append(m.scr())
sheet(ims,S+"/o/boot.png",8)
