"""edge.py state... : runs and jumps to each side of a place, original against the codes: where and when the hero falls out of it."""
from lib import *
from deaths import run, s
MOVES = {f"{d} jump {a}": f"_*{a} {d}*30 " + f"{d}+B*24 {d}*16 " * 12 + f"{d}*60" for d in ("LEFT", "RIGHT") for a in (4, 20)}
MOVES.update({f"{d} run": f"{d}*400 _*60" for d in ("LEFT", "RIGHT")})
for st in sys.argv[1:]:
    for n, q in MOVES.items():
        r = [run(st, new, script(q)) for new in (False, True)]
        print(st, n, "| second, lost, health, height, mode:", *r, flush=True)
