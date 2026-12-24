from wm import *; import sys
for s in sys.argv[1:]:
    m=M(1,1,s);m.f(0,None,2);a=m.scr()[0];print(s,[hex(a[y,x]&0xffffff) for y,x in((185,10),(185,120),(125,120),(182,200))])
