from ab import *
f=S+"/%s_nob.txt"%G; m=M(2,4,None,f if sys.argv[1]=="nob" else codefile())
m.f(n=1300 if G=="black" else 2600); 
for i in range(1 if G=="white2" else 4): m.f("START",n=12); m.f(n=400); m.f(n=0) if 0 else 0; 
p=None;ch=0
for i in range(100):
    m.f(); q=m.scr()[1].tobytes(); ch+=(q!=p); p=q
print(G,sys.argv[1],"changes in 100 pictures",ch,"pc",hex(m.regs()[15])); m.shot("n_%s_%s.png"%(G,sys.argv[1])); 
