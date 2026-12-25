"""Counters that go round once per update (`n = (n + 1) mod K`, signed division by multiply) in the three games' CROs:
pulses, blinks and small sheets. `cyc3.py [1|2|3]` prints the `add rX, rY, #1` of each with K and whether a build patches it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from port3 import BASE, words  # noqa: E402

MAGIC = {0x88888889: "15/30/60", 0x66666667: "5/10/20/40", 0x2AAAAAAB: "6/12/24", 0x55555556: "3", 0x92492493: "7/14/28"}
OP = lambda w: (w >> 21) & 15  # noqa: E731


def patched(g):
    if g == 1:
        import patch60 as P
        return P.patches()
    if g == 2:
        import ie2_field, ie2_match  # noqa: E401
        return {**ie2_field.cro_patches(), **ie2_match.patches()}
    import ie3
    return ie3.patches()


def find(g):
    W = words(g)
    for i, w in enumerate(W[:-24]):
        if (w & 0x0FF000F0) not in (0x00E00090, 0x00C00090):      # smlal / smull
            continue
        a, b = w & 15, (w >> 8) & 15
        lit = None
        for j in range(i - 1, max(i - 24, 0), -1):                # which register holds a magic number
            x = W[j]
            if (x & 0x0F7F0000) == 0x051F0000 and ((x >> 12) & 15) in (a, b):
                t = j + 2 + ((x & 0xFFF) if x & 0x800000 else -(x & 0xFFF)) // 4
                if 0 <= t < len(W) and W[t] in MAGIC:
                    lit = (W[t], (x >> 12) & 15)
                    break
        if not lit:
            continue
        n = b if lit[1] == a else a                               # the number divided
        for j in range(i - 1, max(i - 9, 0), -1):
            x = W[j]
            if (x & 0x0FF00000) == 0x02800000 and ((x >> 12) & 15) == n:
                if (x & 0xFFF) in (1, 2):
                    yield BASE[g] + 4 * j, x, MAGIC[lit[0]]
                break


if __name__ == "__main__":
    for g in [int(v) for v in sys.argv[1:]] or (1, 2, 3):
        p = patched(g)
        for a, x, k in find(g):
            near = [f"{q:X}" for q in p if a - 64 <= q <= a + 64]
            print(f"IE{g} {a:08X} {x:08X} mod {k:10} {'patched near ' + ' '.join(near[:4]) if near else 'NOT patched'}")
