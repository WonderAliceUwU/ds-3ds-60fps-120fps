from wm import *
import sys
# states h_* : made at x1 with only the shorter heap. From the start of the game.
m=M(1,1,None,'heap.txt'); f=lambda s:int(s*59.826)
def tap(x,y,w=80): m.f(0,(x,y),10); m.f(n=w)
def key(k,w=80): m.f(k,n=12); m.f(n=w)
pts=[(8,'START'),(10,'START'),(13,'A'),(16,'A')]; t=0
for s,k_ in pts: m.f(n=f(s)-t); m.f(k_,n=12); t=f(s)+12
m.f(n=f(21)-t); m.f(0,(0x48,0x30),12); m.f(n=f(16))
m.save('h_city'); print(hex(m.r(0x023FFDA0))); ims=[m.scr()]
m.f(n=20); tap(125,180); m.f(n=30); key('A',200); m.save('h_park'); ims.append(m.scr())
which=sys.argv[1]
if which=='throw':
    key('A',200); key('A',100); tap(84,161); m.f(n=60); ims.append(m.scr()); key('A',600); ims.append(m.scr())
    for i in range(4): key('A')
    m.f(n=60); m.save('h_throw')
else:
    m.f(n=20); key('RIGHT'); key('RIGHT'); m.f(n=20); key('A',200); key('A',140); tap(84,161,100); ims.append(m.scr()); key('A',350); m.save('h_deck'); ims.append(m.scr())
    key('A',140); tap(84,161,100); m.save('h_bat0'); key('A',420); m.save('h_bat1')
ims.append(m.scr()); sheet(ims,f'o/mk_{which}.png',6)
