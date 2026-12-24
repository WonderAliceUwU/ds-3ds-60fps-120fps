# io.py STATE LO HI [KEYS]: who writes these registers in 2 pictures of the original
from wm import *
import sys
m=M(1,1); m.load(sys.argv[1]); q=k(sys.argv[4]) if len(sys.argv)>4 else 0; m.f(q,n=30)
mem_on(int(sys.argv[2],16),int(sys.argv[3],16),1); m.f(q); m.events()
for j in range(2):
    m.f(q); print("--"); [print("l",x['line'],hex(x['pc']),"lr",hex(x['lr']),hex(x['addr']),hex(x['val'])) for x in m.events()]
