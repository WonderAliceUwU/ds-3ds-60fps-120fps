"""Opens any chapter with the original game: forces its number (0 = first) from the title on, and saves a state in play.

    python games/sm2120/notes/steps/chapters.py 1 2 3 ...     -> out/sm2120/st/chNN.mln, out/sm2120/chNN.png
"""
import os, sys
sys.path.insert(0, os.path.abspath(__file__ + "/../../../../../tools"))
from wm import *
from bench120 import script
CHAPTER, TICK = 0x0215B3D4, 0x021581B0
for c in map(int, sys.argv[1:]):
    m = M("sm2120", 1, 4, "title"); i = 0
    def go(k):
        global i
        if i >= 266 and m.r(CHAPTER) != c: m.w(CHAPTER, c)
        m.f(*k); i += 1
    for k in script("_*90 A*6 _*170 A*6 _*8"): go(k)
    t0 = m.r(TICK); K = script("START*4 _*26 A*4 _*26")
    while i < 4000 and not 30 < (m.r(TICK) - t0) < 100000:
        go(K[i % len(K)])
        if m.r(TICK) < t0: t0 = m.r(TICK)
    for k in script("_*70"): go(k)
    a = m.r(TICK)
    for k in script("_*20"): go(k)
    if m.r(TICK) == a:                       # the last START opened the pause
        for k in script("START*4 _*60"): go(k)
    m.save(os.path.join(ROOT, f"out/sm2120/st/ch{c:02d}.mln")); m.shot(os.path.join(ROOT, f"out/sm2120/ch{c:02d}.png"))
    print(c, i, m.r(TICK), flush=True)
