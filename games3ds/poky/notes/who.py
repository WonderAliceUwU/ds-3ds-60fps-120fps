"""Who writes these addresses: python who.py <state> "<keys>" <addr,addr,...> [frames]  -> module+offset and the code there."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.abspath(__file__ + "/../../../tools")]
from drive import *
import pagewatch, p60, armdis
st, keys, adr = sys.argv[1:4]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 8
emu = new("ab_x"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
if os.environ.get("P60"): p60.apply(emu)
play(emu, keys, None, lambda n: False); last = keys.split(",")[-1].split("*")[0]; mods = p60.cros(emu)
def where(a):
    for m, b in mods.items():
        if b <= a < b + 4 * len(armdis.load(m)[0]): return m, a - b
    return "code", a
seen = set()
for a in adr.split(","):
    a = int(a, 16); c, v = pagewatch.watch(emu, a, 4, n, None if last == "NONE" else last)
    print(f"== {a:08x}", hex(emu.read(a)), "stores not decoded", pagewatch._L.pw_unknown(), hex(pagewatch._L.pw_uinsn() & 0xFFFFFFFF))
    for (g, lr), k in c.items():
        if not g: continue
        m, o = where(g[0]); print("  ", k, m, hex(o), "lr", *[hex(x) if isinstance(x, int) else x for x in where(lr)])
        if (m, o) not in seen: seen.add((m, o)); print(armdis.dis(m, o - 0x40, 20))
