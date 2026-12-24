from ab import *
m=M(1,4); m.f(n=700)
for i in range(60):
    m.f("START" if i%8==0 else 0,n=5 if i%8==0 else 20)
    v=m.rh(0x04000000)
    s=m.scr()
    if i>5 and (s[1]>>16&255).astype(int).sum()>256*192*90: break
m.f(n=120); m.save("title"); m.shot("title.png")
