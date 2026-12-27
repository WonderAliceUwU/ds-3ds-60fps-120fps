"""Smallest list of scenes whose beginnings use every script command: one place of each kind, for survey.py.

    python games3ds/aa6/notes/cover.py [PAGES=8]      prints scene numbers (survey.py's) and the commands nobody reaches
"""
import re
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import kinds
import romfs


def starts(pages):
    f, o = romfs.files()
    out = {}
    for k in sorted(k for k in o if k.startswith("script/_output/_sce")):
        f.seek(o[k][0])
        t = kinds.text(f.read(o[k][1]))
        p = [m.start() for m in re.finditer(rb"<PAGE>", t)]
        out[k.split("/")[-1][1:-8]] = {m.decode() for m in re.findall(rb"<(E\d+)", t[:p[pages]] if len(p) > pages else t)}, \
            {m.decode() for m in re.findall(rb"<(E\d+)", t)}
    return out


if __name__ == "__main__":
    S = starts(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
    names = sorted(S)
    S = {n: v for n, v in S.items() if re.fullmatch(r"sce\d\d_c\d{3}_\d{4}", n)}  # the rest are parts of a scene
    every = set().union(*(b for _, b in S.values()))
    left = set().union(*(a for a, _ in S.values()))
    print("commands", len(every), "within the start of some scene", len(left))
    print("never at a start:", *sorted(every - left))
    pick = []
    while left:
        n = max(sorted(S), key=lambda n: len(S[n][0] & left))
        pick.append((names.index(n), n, sorted(S[n][0] & left)))
        left -= S[n][0]
    print(len(S), "scenes of the game;", len(pick), "scenes:", ",".join(str(p[0]) for p in pick))
    for p in pick:
        print(p[0], p[1], *p[2][:12])
