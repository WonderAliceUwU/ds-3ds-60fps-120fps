"""enter.py name index.. : from st/z<index> into the level, past the talking; saves st/y<index>"""
from wm import *
ims=[]
for i in sys.argv[2:]:
    m=M(1,4,f'z{i}')
    for j in range(38): m.f('A',None,3); m.f(0,None,22)
    m.f(0,None,20); ims.append(m.scr()); m.save(f'y{i}'); m.f('UP',None,60); ims.append(m.scr())
sheet(ims,f'o/enter_{sys.argv[1]}.png',12)
