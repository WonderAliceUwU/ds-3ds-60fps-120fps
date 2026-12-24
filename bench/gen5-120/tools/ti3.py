from ab import *
c=codefile(); m=M(2,4,None,c); m.f(n=2600); m.f("START",n=12); m.f(n=400)

m.save("title120"); ims=[m.scr()]
g=[]
for i in range(60): m.f(); g.append((m.scr()[1]>>8&255).astype(int))
print([round(float(np.abs(p-q).mean()),2) for p,q in zip(g,g[1:])])
ims.append(m.scr()); sheet(ims,"see.png",4)
print("turns",m.r(0x023CE018),"A",m.r(0x023CE014),hex(m.r(0x0219d74c)),hex(m.r(0x02044d44)))
