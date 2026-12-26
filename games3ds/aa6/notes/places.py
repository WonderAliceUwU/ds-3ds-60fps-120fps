"""Which screens (GUI classes) each script command touches, and so in which scenes each kind of place can be found.

    python games3ds/aa6/notes/places.py [DEPTH=1]  class: commands: scenes (earliest ones: how many commands come before, scene number)
Static: the handler of a command and what it calls (two levels) is searched for the accessors 0x4BA000..0x4BE000 that hand
out the screens; each one names its class. Needs out/aa6/classes.json."""
import collections
import json
import re
import struct
import sys

import capstone

sys.path.insert(0, "games3ds/aa6/notes")
import kinds
from handlers import handler

c = open("out/aa6/code.bin", "rb").read()
B = 0x100000
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
md.skipdata = True
DTI = {v[0]: k for k, v in json.load(open("out/aa6/classes.json")).items()}


def order():
    """{scene: [command numbers in the order of the script]}"""
    f, o = kinds.romfs.files()
    out = {}
    for k, (a, n) in o.items():
        if k.startswith("script/_output/_sce"):
            f.seek(a)
            out[k.split("/")[-1][1:-8]] = [int(m.group(1)) for m in re.finditer(rb"<E(\d+)[ >]", kinds.text(f.read(n)))]
    return out


CMD = order()


def body(a, n=700):
    """Instructions of the function at a: up to the last return no branch jumps over."""
    far, out = a, []
    for i in md.disasm(c[a - B:a - B + 4 * n], a):
        out.append(i)
        o = i.op_str
        if i.mnemonic[0] == "b" and i.mnemonic not in ("bl", "blx", "bx") and o.startswith("#0x"):
            t = int(o[1:], 0)
            if i.address < t < a + 4 * n:
                far = max(far, t)
        if i.address >= far and (i.mnemonic in ("bx", "b") or (i.mnemonic.startswith("pop") and "pc" in o)):
            break
    return out


def acc(t, memo={}):
    if t not in memo:
        memo[t] = None
        if 0x4B9000 <= t < 0x4BF000:
            for i in body(t, 40):
                if i.mnemonic == "ldr" and "[pc" in i.op_str:
                    p = i.address + 8 + int(i.op_str.split("#")[-1].strip("]"), 0)
                    w, = struct.unpack_from("<I", c, p - B)
                    if w in DTI:
                        memo[t] = DTI[w]
                        break
    return memo[t]


def touches(a, depth, seen):
    if a in seen or not 0x100000 <= a < 0x5DB000:
        return set()
    seen.add(a)
    r = set()
    for i in body(a):
        if i.mnemonic in ("bl", "b") and i.op_str.startswith("#0x"):
            t = int(i.op_str[1:], 0)
            k = acc(t)
            if k:
                r.add(k)
            elif depth and i.mnemonic == "bl" or i.mnemonic == "b" and not a <= t < a + 2800:
                r |= touches(t, depth - (i.mnemonic == "bl"), seen)
    return r


if __name__ == "__main__":
    DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    names = sorted(CMD)
    use = collections.defaultdict(list)
    for n, s in enumerate(names):
        for k, e in enumerate(CMD[s]):
            if not any(x[1] == n for x in use[e][-1:]):
                use[e].append((k, n))
    by = collections.defaultdict(list)
    for e in sorted(use):
        try:
            t = touches(handler(e), DEPTH, set())
            try:
                t |= touches(handler(e, 0x251038), DEPTH, set())  # the code of its wait
            except Exception:
                pass
            for k in t:
                by[k].append(e)
        except Exception as x:
            print("command", e, x, file=sys.stderr)
    for k in sorted(by):
        es = sorted(by[k], key=lambda e: len(use[e]))
        print(k, "|", *[f"E{e}({len(use[e])}): {sorted(use[e])[:3]}" for e in es[:5]])
