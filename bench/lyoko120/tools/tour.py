"""tour.py index,index,.. name : from the adventure room jump to each entry of the table (levels: to the menu before them, then A)"""
from wm import *
G=0x02164B50; I=[int(x) for x in sys.argv[1].split(",")]; ims=[]
for i in I:
    m=M(1,4,'t14'); t=m.r(G+0x18); lv=m.r(t+0x1c*i)==1; a=i-1 if lv else i
    m.w(G+0xC,a-1); m.w(G+0x60,m.r(G+0x60)|1); m.f(0,None,240); ims.append(m.scr()); 
    for j in range(20):
        if m.r(G+0xC)!=a or not lv: break
        m.f('A',None,3); m.f(0,None,37)
    m.f(0,None,400); x=m.scr(); ims.append(x); print(i,'at',m.r(G+0xC),'black' if not (x&0xffffff).any() else 'ok',flush=True); m.save(f'z{i}')
sheet(ims,f'o/tour_{sys.argv[2]}.png',12)
