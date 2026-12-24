from wm import *; from tasks import tasks
import sys
m=M(1,1,'street'); m.f(0,n=20); m.f('START',n=12); m.f(0,n=60); ims=[m.scr()]; a=tasks(m); m.f(0,n=60); b={x[0]:x for x in tasks(m)}; ims.append(m.scr())
print([(hex(x[1]),hex(x[2]),b[x[0]][4]-x[4]) for x in a if x[0] in b]); m.f('DOWN',n=6); m.f(0,n=20); ims.append(m.scr()); sheet(ims,S+'/o/pause.png',3)
