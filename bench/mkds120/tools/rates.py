# time to spare: whole start and first corners with 3D on: different pictures a second, at x4 and x2; SV misses
import sys; sys.path.insert(0,"games/mkds120/notes")
from scenes import *
S="<temp>"
def go(a):
    c,v=a; t=host(v,24,"--state-in",state(c if c in list(MODES)+["ghost","replay"] else "gp "+c),"--keysfile",S+f"keys_{c}.txt",env={"REP":"4"}); return c,v,re.findall(r"that change ([\d.]+)",t)
for c,v,r in each(go,[(c,v) for c in sys.argv[1:] for v in("original","120","120 x2")],4): print(f"{c:12} {v:9}",*r)
