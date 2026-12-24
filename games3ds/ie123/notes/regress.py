"""Two sets of words of one game, same state and same input: is every picture the same? For a change that should not be seen
outside its own screens (caves added, functions moved by compact.py).

    regress.py worker <state> "<hz120 script>" <out.npz>      with the environment of the build (IE_PACE=0 = without the
                                                              menu counters, GAME=1|2|3, EMU3DS_VBLANK_MULT=1|2)
    regress.py cmp a.npz b.npz"""
import os
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if sys.argv[1] == "worker":
    from ie import make_emu, put_words
    from hz120 import steps
    import even120
    g = os.environ.get("GAME", "2")
    m = int(os.environ["EMU3DS_VBLANK_MULT"])
    e = make_emu(sys.argv[2])
    put_words(e, even120.words(g))
    clock = {"1": 0x8639EE0, "2": 0x8593A88}.get(g)
    crc, clk = [], []
    for k, t in steps(sys.argv[3]):
        for _ in range(m):
            e.touch = t
            e.step(k)
            crc.append(zlib.crc32(bytes(e.fb[0])))
            clk.append(e.read(clock) if clock and e.host(clock) else 0)
    np.savez(sys.argv[4], crc=np.array(crc, np.uint32), clk=np.array(clk, np.uint32))
else:
    a, b = (np.load(p) for p in sys.argv[2:4])
    d = np.nonzero(a["crc"] != b["crc"])[0]
    print(f"{len(a['crc'])} pictures, {len(set(a['crc'].tolist()))} different ones; not the same in both: {len(d)}"
          + (f", first at {d[0]}" if len(d) else "") + f"; match clock equal: {bool((a['clk'] == b['clk']).all())}"
          + f", moved {int(a['clk'][-1]) - int(a['clk'][0])}")
    # the same words twice also differ: some pictures come out a refresh earlier or later. The order of the pictures does not.
    import difflib
    q = [[int(v) for i, v in enumerate(z["crc"]) if i == 0 or v != z["crc"][i - 1]] for z in (a, b)]
    s = difflib.SequenceMatcher(None, *q, autojunk=False)
    odd = [(o, i2 - i1, j2 - j1) for o, i1, i2, j1, j2 in s.get_opcodes() if o != "equal"]
    print(f"    in order: {len(q[0])} and {len(q[1])} pictures, only in the first {sum(o[1] for o in odd)}, only in the second "
          f"{sum(o[2] for o in odd)}; never seen in the first: {len(set(q[1]) - set(q[0]))}")
