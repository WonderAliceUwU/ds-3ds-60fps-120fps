"""Many places opened by number, original against patch: the same keys at the same steps, and at some stops the picture, the random numbers, the order of the
places opened and the game's own variables (.data/.bss).

    survey.py run NAME WHO KEYS STOPS PLACE[ PLACE...]     WHO: orig | orig2 | patch; PLACE: 1200,10010 (or @file with one per line); out/pl/survey_NAME_WHO/
    survey.py cmp NAME [A] [B]                             table of what differs
The original opens the place from out/pl/base.st, plays OPEN steps and leaves a state; every run starts from that state (`open` makes them, first).

    survey.py open NAME KEYS OPEN PLACE[ PLACE...]"""
import os
import pickle
import sys
import time
import zlib

import numpy as np

sys.path.insert(0, "games3ds/plvpw/notes")
RNG = 0x38CC00


def guard(f):
    """a place where the emulator hangs: the process ends after 70 s and the next one skips it (NAME.bad stays)"""
    import faulthandler
    bad = f + ".bad"
    if os.path.exists(bad):
        return False
    open(bad, "w").close()
    faulthandler.dump_traceback_later(70, exit=True)
    return True


def places(a):
    out = []
    for x in a:
        out += open(x[1:]).read().split() if x.startswith("@") else [x]
    return out


def opening(name, keys, n, todo):
    from pl import PL, Bench
    from same import SCRIPTS
    d = f"out/pl/survey_{name}_st"
    os.makedirs(d, exist_ok=True)
    g = PL(f"survey_{name}_st{os.getpid()}")
    for p in todo:
        f = f"{d}/{p.replace(',', '_')}"
        if os.path.exists(f + ".xz") or os.path.exists(f"out/pl/survey_{name}_patch/{p.replace(',', '_')}"):
            continue
        if not guard(f):
            continue
        g.load("out/pl/base.st")
        b = Bench(g)
        b.goto(*[int(x) for x in p.split(",")])
        ok = b.play(SCRIPTS[keys](), [n], lambda s: None, limit=n * 2 + 600)
        if ok:
            g.save_state(f + "_")
            os.rename(f + "_.xz", f + ".xz")
        os.remove(f + ".bad")
        print(p, ok, b.log()[1][-1:], flush=True)
    os._exit(0)


def run(name, who, keys, stops, todo):
    from PIL import Image
    from pl import PL, Bench
    from same import SCRIPTS
    d = f"out/pl/survey_{name}_{who}"
    os.makedirs(d, exist_ok=True)
    g = PL(f"survey_{name}_{who}", fps=120 if who == "patch" else 60)
    for p in todo:
        f = f"{d}/{p.replace(',', '_')}"
        if os.path.exists(f):
            continue
        t0 = time.time()
        st = f"out/pl/survey_{name}_st/{p.replace(',', '_')}.xz"
        t1 = time.time()
        while not os.path.exists(st) and time.time() - t1 < float(os.environ.get("WAIT", 90)):
            time.sleep(.3)
        if not os.path.exists(st):
            continue
        if not guard(f):
            continue
        g.load(st, patch=who == "patch")
        if who == "orig2":
            g.go(1)
        b = Bench(g)
        res = {}
        vb = [0]

        def each():
            vb[0] += 1
            if min((s for s in every if s >= b.now()), default=0) - b.now() == 4:
                g.draw(True)
        g.each = each

        every = sorted({t + k for t in stops for k in (0, 1, 2)})  # what a press lights up may come one step earlier with the patch: neighbours are kept

        def at(s):
            g.screenshot(f"{d}/tmp{os.getpid()}.png")
            g.draw(any(s + 1 == t for t in every))
            im = Image.open(f"{d}/tmp{os.getpid()}.png").convert("RGB")
            bss = b"".join(g.read_bytes(a, 0x1000) for a in range(0x35A000, 0x3C7000, 0x1000))
            res[s] = dict(im=zlib.compress(im.tobytes(), 1), size=im.size, rng=g.read_bytes(RNG, 16), bss=zlib.compress(bss, 1), log=b.log(), clock=g.clock(), vb=vb[0] / g.mult)
        ok = "ok"
        try:
            if not b.play(SCRIPTS[keys](), every, at, limit=(stops[-1] * 2 + 900) * g.mult):
                ok = f"stuck at step {b.now()}"
        except Exception as e:
            ok = "error " + repr(e)[:80]
        res["ok"] = ok
        res["log"] = b.log()
        pickle.dump(res, open(f, "wb"))
        os.remove(f + ".bad")
        print(p, ok, round(time.time() - t0, 1), flush=True)
    os._exit(0)


def pixels(t):
    return np.frombuffer(zlib.decompress(t["im"]), "u1").astype(int)


def cmp(name, a="orig", b="patch"):
    from same import NOISE
    da, db = (f"out/pl/survey_{name}_{w}" for w in (a, b))
    n = good = 0
    for f in sorted(os.listdir(da)):
        if "." in f or not os.path.exists(f"{db}/{f}"):
            continue
        A, B = (pickle.load(open(f"{d}/{f}", "rb")) for d in (da, db))
        n += 1
        out = [] if A["ok"] == B["ok"] == "ok" else [f"{A['ok']} | {B['ok']}"]
        for s in A:
            if not isinstance(s, int) or s not in B or not (s + 1 in A and s - 1 in A):
                continue
            x, y = A[s], B[s]
            q = pixels(y)
            pic = min(float((abs(pixels(A[t]) - q).reshape(-1, 3).max(1) > 24).mean() * 100) for t in (s, s + 1, s - 1))
            u, v = (np.frombuffer(zlib.decompress(t["bss"]), "<u4") for t in (x, y))
            w = [0x35A000 + 4 * int(i) for i in np.nonzero(u != v)[0]]
            w = [i for i in w if not any(lo <= i < hi for lo, hi in NOISE) and not 0x3AD000 <= i < 0x3B2000]
            bad = [t for t, c in ((f"picture {pic:.1f}%", pic > .3), ("random", pic > .3 and x["rng"] != y["rng"]), (f"log {x['log'][1][-1:]} {y['log'][1][-1:]}", x["log"] != y["log"]),
                                  (f"time {x['vb']} {y['vb']}", abs(x["vb"] - y["vb"]) > 6)) if c]
            if bad:
                out.append(f"step {s}: " + ", ".join(bad) + f", {len(w)} words {[hex(i) for i in w[:3]]}")
        good += not out
        if out:
            print(f, " ;; ".join(out)[:420])
    print(f"SURVEY {name}: {good} of {n} equal")


if __name__ == "__main__":
    if sys.argv[1] == "open":
        opening(sys.argv[2], sys.argv[3], int(sys.argv[4]), places(sys.argv[5:]))
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], sys.argv[4], [int(x) for x in sys.argv[5].split(",")], places(sys.argv[6:]))
    cmp(*sys.argv[2:])
