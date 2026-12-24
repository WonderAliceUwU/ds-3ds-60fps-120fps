# rd.py STATE LO HI [120]: readers of an address (pc, lr, line) in 2 steps
from exact import *
P1=len(sys.argv)>4
m=M(2 if P1 else 1,4 if P1 else 1,state=sys.argv[1],codes=CO if P1 else None); m.f(0,n=30)
mem_on(int(sys.argv[2],16),int(sys.argv[3],16),2); m.f(0); m.events()
for j in range(2): m.f(0); print("--"); [print("l",x['line'],hex(x['pc']),"lr",hex(x['lr'])) for x in m.events()]
