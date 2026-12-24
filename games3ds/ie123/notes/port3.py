"""Find the IE3 (ina_main3ogre.cro) equivalents of the IE1 and IE2 patch sites by instruction pattern (as port2.py).

    .venv/bin/python games3ds/ie123/notes/port3.py [1|2] [0xADDR ...]

Without addresses: every site of the current build (IE1: patch60's hooks, entries and words; IE2: ie2_field + ie2_match).
Needs out/ie123/ina_main3.mem (dump of 0x939000, size 0x352000, from any IE3 state). The pattern grows from +-2 words,
and may lean to one side of the site; port's leftover nops are skipped; immediates and offsets are dropped (`~`) when the
exact ones give nothing, because struct offsets moved.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "..", "out", "ie123")
BASE = {1: 0xA89000, 2: 0x9EC000, 3: 0x939000}
FILE = {1: "ina_main1.mem", 2: "ina_main2.cro", 3: "ina_main3.mem"}
NOP = 0xE320F000


def words(g):
    b = open(os.path.join(OUT, FILE[g]), "rb").read()
    return [int.from_bytes(b[i:i + 4], "little") for i in range(0, len(b) - 3, 4)]


def mask(w, fuzzy):
    if (w >> 25) & 7 == 5:
        return w & 0xFF000000
    if (w & 0x0F7F0000) == 0x051F0000:
        return w & 0xFFFFF000
    if (w & 0x0F3F0E00) == 0x0D1F0A00:
        return w & 0xFFFFFF00
    return w & 0xFFFFF000 if fuzzy else w


class Game:
    def __init__(self, g):
        self.g, self.w = g, words(g)
        self.idx = [j for j, w in enumerate(self.w) if w != NOP]
        self.pos = {j: k for k, j in enumerate(self.idx)}
        self.seq = {f: [mask(self.w[j], f) for j in self.idx] for f in (0, 1)}
        self.cand = {}

    def where(self, f, a):
        if f not in self.cand:
            c = self.cand[f] = {}
            for k, w in enumerate(self.seq[f]):
                c.setdefault(w, []).append(k)
        return self.cand[f].get(a, ())


def find(src, dst, a):
    """-> (address in dst, words matched, 'exact'|'fuzzy') or (None, best number of candidates, why)"""
    i = (a - BASE[src.g]) // 4
    d = 0
    while i not in src.pos:             # a nop: the first real word before it
        i -= 1
        d += 1
    k = src.pos[i]
    left = None
    for f in (0, 1):
        s, t = src.seq[f], dst.seq[f]
        hits = [(h, 0, 0) for h in dst.where(f, s[k])]
        hits = [h for h, _, _ in hits]
        lo = hi = 0
        best = {h: 0 for h in hits}
        for h in hits:                  # length of the common run around the site
            u = 0
            while u < 40 and h - u - 1 >= 0 and s[k - u - 1] == t[h - u - 1]:
                u += 1
            v = 0
            while v < 40 and h + v + 1 < len(t) and s[k + v + 1] == t[h + v + 1]:
                v += 1
            best[h] = u + v + 1
        r = sorted(best.items(), key=lambda x: -x[1])
        if r and r[0][1] >= (6 if f == 0 else 8) and (len(r) == 1 or r[0][1] > r[1][1] + 1):
            return BASE[dst.g] + 4 * (dst.idx[r[0][0]] + d), r[0][1], "fuzzy" if f else "exact"
        if r:
            left = [(f"{BASE[dst.g] + 4 * (dst.idx[h] + d):X}", n) for h, n in r[:3]]
    return None, 0, left


def sites(g):
    import patch60 as P
    out = {}
    if g == 1:
        for n, v in {**P.HOOKS, **P.LIVE_HOOKS}.items():
            if v[0] and P.M1[0] <= v[0] < P.M1[1]:
                out[n] = v[0]
        for n, v in {**P.ENTRIES, **P.LIVE_ENTRIES}.items():
            if P.M1[0] <= v[0] < P.M1[1]:
                out[n] = v[0]
        for a in {**P.WORDS, **P.LIVE_WORDS}:
            if P.M1[0] <= a < P.M1[1]:
                out[f"W_{a:X}"] = a
        for n, v in P.REWRITES.items():
            if P.M1[0] <= v[0] < P.M1[1]:
                out[n] = v[0]
    else:
        import ie2_match as M, ie2_field as F
        for n, v in M.hooks_all().items():
            if v[0]:
                out[n] = v[0]
        for n, v in M.ENTRIES.items():
            out[n] = v[0]
        for a in {**M.WORDS, **F.WORDS, F.FIELD_HOOK: 0}:
            out[f"W_{a:X}"] = a
        for n, v in M.REWRITES.items():
            out[n] = v[0]
    return out


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    a = sys.argv[1:]
    g = int(a.pop(0)) if a and a[0] in "12" else 2
    src, dst = Game(g), Game(3)
    todo = {x: int(x, 16) for x in a} or sites(g)
    ok = 0
    for n, x in todo.items():
        b, k, how = find(src, dst, x)
        ow = src.w[(x - BASE[g]) // 4]
        if b:
            ok += 1
            w = dst.w[(b - BASE[3]) // 4]
            print(f"{n:12s} {x:08X} -> {b:08X} {how} {k:2d}  {'same' if w == ow else f'{ow:08X} -> {w:08X}'}")
        else:
            print(f"{n:12s} {x:08X} -> ? {how}")
    print(ok, "of", len(todo))
