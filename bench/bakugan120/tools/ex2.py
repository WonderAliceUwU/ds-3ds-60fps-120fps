from wm import *
import sys
# ex2.py state out codes(0/1) "steps": like ex1, in 60ths of a second. sw = throw stroke. >name saves
cod=int(sys.argv[3]); m=M(2,4,sys.argv[1],CODES) if cod else M(1,2,sys.argv[1],'heap.txt'); ims=[]; r=2 if cod else 1
def go(k_,t,n): m.f(k_,t,n*r)
for t in sys.argv[4].split():
    if t[0]=='w' and t[1:].isdigit(): go(0,None,int(t[1:]))
    elif t[:2]=='sw':
        for i in range(16): go(0,(128,165-i*8),1)
        go(0,None,40)
    elif ':' in t: x,y=map(int,t.split(':')); go(0,(x,y),10); go(0,None,80)
    elif t[0]=='>': m.save(t[1:]); continue
    else: go(t,None,8); go(0,None,80)
    ims.append(m.scr())
q=[x for i,x in enumerate(ims) if i==0 or (x!=ims[i-1]).mean()>.02]; sheet(q[-32:],f'o/{sys.argv[2]}.png',8)
