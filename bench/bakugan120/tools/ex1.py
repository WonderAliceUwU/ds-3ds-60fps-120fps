from wm import *
import sys
# ex1.py state out "steps": KEY | x:y (tap) | wN ; a picture after each
m=M(1,1,sys.argv[1]); ims=[]
for t in sys.argv[3].split():
    if t[0]=='w' and t[1:].isdigit(): m.f(n=int(t[1:]))
    elif ':' in t: x,y=map(int,t.split(':')); m.f(0,(x,y),10); m.f(n=80)
    elif t[0]=='>': m.save(t[1:]); continue
    else: m.f(t,n=8); m.f(n=80)
    ims.append(m.scr())
q=[x for i,x in enumerate(ims) if i==0 or (x!=ims[i-1]).mean()>.02]; sheet(q[-24:],f'o/{sys.argv[2]}.png',8)
