"""Same keys on the original (60) and the codes (120): real pictures equal? how many new ones between? contact sheet."""
from wm import *
import sys
R=S+"/../../games/"
def codefile(battle=True):
    p=S+"/%s_all.txt"%G
    open(p,"w").write("\n".join(open(R+f"{G}120{x}/codes.txt").read() for x in(["","battle","menus"] if battle else ["","menus"])))
    return p
def run(state,seq,arm9=4,codes=None,refresh=1,warm=0):
    """seq = [(keys, touch, steps)]; returns pictures: per step 1 (60) or 2 (120)"""
    m=M(refresh,arm9,state,codes); out=[]; n=0
    for i in range(warm*refresh): m.f()
    for keys,touch,steps in seq:
        for _ in range(steps):
            m.f(keys,touch); out.append(m.scr())
            if m.now==2: m.f(keys,touch); out.append(m.scr())
    return m,out
def tap(k_,wait=40): return [(k_,None,5),(0,None,wait)]
def touch(x,y,wait=40): return [(0,(x,y),5),(0,None,wait)]
def key(a): return a.tobytes()
