# dice.py state...: who asks for random numbers, times in 12 s of original and codes. Twice as often (or 4 times) = a chance taken in each step
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *; import random
from collections import Counter
for st in sys.argv[1:]:
    Q=[]
    for new in (0,1):
        mm=load(st,new); c=Counter(); wm.exec_on(0x20a3794,0x20a3770,0x20aba10); R=random.Random(3); k="_"
        for i in range(720):
            if i%30==0: k=R.choice(["RIGHT","LEFT","RIGHT+B","Y","_","_","LEFT+B","_"])
            mm.f(k,n=mm.fr)
            for e in wm.events():
                if int(e["lr"]) not in (0x20a377c,0x20aba1c): c[int(e["lr"])]+=1
        wm.hooks_off(); Q.append(c)
    print(st,*[f"{a-4:x}:{Q[0][a]}/{Q[1][a]}" for a in sorted(set(Q[0])|set(Q[1]))],flush=True)
