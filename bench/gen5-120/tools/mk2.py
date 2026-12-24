from ab import *
m=M(1,2); m.load("menu"); ims=[]
m.f("A",n=6); m.f(n=100); m.f("DOWN",n=6); m.f(n=20); m.f("A",n=6); m.f(n=150); m.f("A",n=6)
for i in range(12): m.f(n=100)
m.save("field"); ims.append(m.scr()); m.f("X",n=6); m.f(n=60); m.save("xmenu"); ims.append(m.scr())
sheet(ims,"see.png",8)
