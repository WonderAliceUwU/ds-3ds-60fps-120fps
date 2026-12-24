# wr.py STATE KEYS ADDR: writers of a word in one step at 120, with stack
from wm import *
import sys
CO=S+"/../../../games/ben10120/codes.txt"
m=M(2,4,state=sys.argv[1],codes=CO); q=k(sys.argv[2]); m.f(q,n=61); a=int(sys.argv[3],16)
mem_on(a,a+4,1); m.f(q); m.f(q); e=m.events()
for x in e: print("l",x['line'],hex(x['pc']),"lr",hex(x['lr']),"val",hex(x['val']),"sp",hex(x['sp']),"r0-3",*[hex(x[c]) for c in("r0","r1","r2","r3")])
