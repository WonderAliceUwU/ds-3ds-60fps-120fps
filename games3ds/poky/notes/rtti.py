"""rtti.py <file> [filter]: class names (Itanium mangled) and vtables. For CROs the vtable words are filled by
relocations at load, so only names are given (use a RAM dump: rtti.py dump <file> <base>)."""
import re, struct, sys
from armdis import *
def rtti(d, base):
    names = {base + m.start(): m.group().decode() for m in re.finditer(rb"(?<=\0)N?[A-Z]?\d[\w]{4,200}(?=\0)", d)}
    w = np.frombuffer(d[:len(d) & ~3], "<u4"); out = {}
    idx = np.nonzero(np.isin(w, np.array(list(names), np.uint32)))[0]
    ti = {base + (int(i) - 1) * 4: names[int(w[i])] for i in idx if i}
    for i in np.nonzero(np.isin(w, np.array(list(ti), np.uint32)))[0]:
        i = int(i)
        if i and w[i - 1] == 0: out[base + (i + 1) * 4] = ti[int(w[i])]
    return out, names
if __name__ == "__main__":
    n = sys.argv[1]; f = sys.argv[2] if len(sys.argv) > 2 else ""
    w, b = load(n); v, names = rtti(w.tobytes(), b)
    for a, s in sorted(v.items()):
        if re.search(f, s): print(hex(a), s)
