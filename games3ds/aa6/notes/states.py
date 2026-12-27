"""Which state of which object takes longer? Every object of the game keeps the function of its present state at +0x34.

    python games3ds/aa6/notes/states.py STATE "w60 A w200" [CLASSES,..]

Runs the actions (as in dual.py) at 30 and at 120 and prints, for each object, its states with the VBlank they began in.
Without classes: the u...GUI, a..., movie and effect classes alive at the start or at the end."""
import json
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
from series import find


def one(st, acts, fps, want):
    from aa6 import AA6
    g = AA6(f"states{fps}_{os.getpid()}", fps=fps)
    C = json.load(open("out/aa6/classes.json"))
    names = want or [c for c in C if c[0] in "ua" and c[1:2].isupper()]
    out = {}
    for turn in (0, 1):  # 0: only to learn which objects there are at the end
        g.load(st, fps)
        v, x, seen = 0, [], {}
        if turn:
            objs = {**objs0, **objs1}
        else:
            objs0 = {o: c for c in names for o in find(g, c, x)}
        todo = [(k, a) for a in acts.split() for k in ((int(a[1:]),) if a[0] == "w" and a[1:].isdigit() else (5,))]
        for n, a in todo:
            for _ in range(n):
                g.go(1, a if a[0] != "w" else None)
                v += 1
                if turn:
                    for o, c in objs.items():
                        s = (g.read(o), g.read(o + 0x34))
                        if seen.get(o) != s:
                            seen[o] = s
                            out.setdefault((c, o), []).append((v, s[1]))
        x = []
        if not turn:
            objs1 = {o: c for c in names for o in find(g, c, x)}
    return out


if __name__ == "__main__":
    st, acts = sys.argv[1:3]
    want = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    for fps in (30, 120):
        if os.fork():
            continue
        r = one(st, acts, fps, want)
        txt = "\n".join(f"{fps:3} {c}@{o:x}: " + " ".join(f"{v}:{s:x}" for v, s in L) for (c, o), L in sorted(r.items()) if len(L) > 1)
        print(txt, flush=True)
        os._exit(0)
    os.wait(), os.wait()
