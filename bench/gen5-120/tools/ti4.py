from ab import *
c=codefile() if len(sys.argv)<2 else S+"/%s_nob.txt"%G; open(S+"/%s_nob.txt"%G,"w").write(open(R+f"{G}120/codes.txt").read()+open(R+f"{G}120menus/codes.txt").read()); m=M(2,4,None,c); m.f(n=1300)
for i in range(120):
    m.f("START",n=10); m.f(n=30)
    s=m.scr()
    if (s[1]>>16&255).astype(int).sum()>256*192*60 and (s[1]>>16&255).astype(int).sum()<256*192*200: break
m.f(n=240); m.save("title120"); m.shot("title.png")
g=[]
for i in range(60): m.f(); g.append((m.scr()[1]>>8&255).astype(int))
print(i,[round(float(np.abs(p-q).mean()),2) for p,q in zip(g,g[1:])])
print("turns",m.r(0x023CE018),"A",m.r(0x023CE014))
