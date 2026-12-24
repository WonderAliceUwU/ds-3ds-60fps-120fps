"""cd.py out: codes.txt without extras, for the core; and labels"""
import sys,os; R=os.path.abspath(__file__+"/../../../.."); sys.path[:0]=[R+"/tools",R+"/games/plat/notes"]
from codes import is_optional, read_groups
import build_codes as b
T=R+"/out/plat120/t/"
with open(T+"c.txt","w") as f:
    for t,cs in read_groups(R+"/games/plat120/codes.txt"):
        if not is_optional(t): f.writelines("%08X %08X\n"%c for c in cs)
w,n=b.menu(); open(T+"labels","w").write("".join("%08X %s\n"%(v,k) for k,v in sorted(n.items(),key=lambda x:x[1])))
print("code to %08X data to %08X"%(n["CODEEND"],n["BUFEND"]), len(w))
from codes import chunked, load_game
gd=R+"/games/plat120"; g=load_game(gd); L=[c for t,cs in read_groups(gd+"/codes.txt") if not is_optional(t) for c in cs]
with open(T+"d.txt","w") as f:                                # the form that is delivered: guarded parts
    for ch in chunked(L,g["guard"],g.get("blocks",False)): f.writelines("%08X %08X\n"%tuple(c) for c in ch)
