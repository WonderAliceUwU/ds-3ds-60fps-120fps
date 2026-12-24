from wm import *
m=M(1,1); ims=[]
m.load("title")
def tap(x,y,w=50):
    m.f(0,(x,y),6); m.f(0,None,w); ims.append(m.scr())
tap(128,40,90);tap(58,110,60);tap(33,78,60)
for i in range(29): tap(128,100,60)
sheet(ims,S+"/o/new.png",8); m.save("n1")
