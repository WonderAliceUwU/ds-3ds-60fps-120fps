from ab import *
import random
c=codefile(); o=S+"/%s_old.txt"%G
def find(st):
    m=M(1,4,S+"/../%s120/%s.mln"%(G,st)); random.seed(3)   # original, so the state holds no codes
    for i in range(400):
        m.save("pre%d"%(i%3)); d=random.choice(["LEFT","RIGHT","UP","DOWN"]); m.f(d,n=random.choice([16,32,48]))
        x=m.r(0x021F7954 if G=="black" else 0x021DF2C4); 
        if x==(0xE806F650 if G=="black" else 0xFBFEF66A): break
    global LAST; LAST=d; return m,i
m,i=find(sys.argv[1]); import shutil; shutil.copy(S+"/stb/"+G+"/pre%d.mln"%((i-1)%3),S+"/stb/"+G+"/prebat.mln"); print("steps",i,LAST); m.f(n=30); m.save("bat0"); m.f(n=800); m.shot("a.png"); m.save("bat")
