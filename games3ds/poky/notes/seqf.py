"""near(file, [(value, mask)...], window): places where all instruction patterns occur close together."""
from armdis import *
def near(n, pats, win, lo=0, hi=1 << 32):
    ws, b = load(n); hs = [np.nonzero((ws & m) == v)[0] for v, m in pats]; out = []
    for i in hs[0]:
        if lo <= i * 4 + b < hi and all(h[(h >= i - win) & (h <= i + win)].size for h in hs[1:]): out.append(int(i) * 4 + b)
    return out
R = 0xFFF00FFF; F = 0xFF300FFF
def ldr(o): return (0xE5900000 | o, R)
def st(o): return (0xE5800000 | o, R)
def ldrb(o): return (0xE5D00000 | o, R)
def strb(o): return (0xE5C00000 | o, R)
def vldr(o): return (0xED100A00 | o // 4, F)
def vstr(o): return (0xED000A00 | o // 4, F)
