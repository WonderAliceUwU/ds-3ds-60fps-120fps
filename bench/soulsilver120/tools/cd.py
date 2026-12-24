"""codes.txt without extras, for the core; and labels"""
import sys,os; R=os.path.abspath(__file__+"/../../../.."); sys.path[:0]=[R+"/tools",R+"/games/soulsilver120/notes"]
import build_codes as b
from codes import is_optional, read_groups
T=R+"/out/ss120/t/"
with open(T+"c.txt","w") as f:
    for t,cs in read_groups(R+"/games/soulsilver120/codes.txt"):
        if not is_optional(t): f.writelines("%08X %08X\n"%c for c in cs)
n=b.NAME; open(T+"labels","w").write("".join("%08X %s\n"%(v,k) for k,v in sorted(n.items(),key=lambda x:x[1])))
print("code to %08X data to %08X far to %08X"%(n["CODEEND"],n["BUFEND"],n["FAREND"]),len(b.CODE))
from codes import chunked, load_game
gd=R+"/games/soulsilver120"; g=load_game(gd); L=[c for t,cs in read_groups(gd+"/codes.txt") if not is_optional(t) for c in cs]
with open(T+"d.txt","w") as f:                                # the form that is delivered: guarded parts
    for ch in chunked(L,g["guard"],g.get("blocks",False)): f.writelines("%08X %08X\n"%tuple(c) for c in ch)
