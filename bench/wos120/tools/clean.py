"""clean.py: ml1-3 (saved with the 60 fps codes in RAM) -> c1-3 with the original code back"""
from lib import *
import sys; sys.path.insert(0,S+'/repo/games/wos/notes'); import build_codes as B
for i in (1,2,3):
    m=M(1,4,f'ml{i}'); d=0
    for e in B.PATCHES: d+=m.r(e[0])!=e[1]; m.w(e[0],e[1])
    for a in range(0x02370400,0x02370D00,4): m.w(a,0)
    m.f('',None,60); m.save(f'c{i}'); print(i,'words put back',d,'G',[m.r(0x0213fe28)])
