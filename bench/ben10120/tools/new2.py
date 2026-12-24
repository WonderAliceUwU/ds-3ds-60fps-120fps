from wm import *
m=M(1,1); ims=[]
m.load("n1"); m.save("map")
def tap(x,y,w=50):
    m.f(0,(x,y),6); m.f(0,None,w); ims.append(m.scr())
tap(62,64,60)
for i in range(3): tap(250,185,90)
for i in range(12): tap(128,170,80)
sheet(ims,S+"/o/new.png",8); m.save("n2")
