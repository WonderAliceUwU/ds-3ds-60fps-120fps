"""IE3 bench: one state, one script, one build -> per 1/60 s: positions, engine delta, new pictures.

    run3.py <state> <n60> "<script>" [--orig] [--out name] [--watch addr[:type],...] [--shot N] [--save st]
            [--at clock:addr=value,...]      write once, when the match clock (0x598 of the match manager) gets there: same update in both builds
EMU3DS_VBLANK_MULT=1 with the default build (60) or --orig; =2 with IE_HZ120=1 IE_INTERP120=1. Script in 1/60 s units.
Prints new pictures per screen and second, the engine delta's histogram; saves everything to out/ie123/hz120/run3_<name>.npz.
cmp3.py-style comparisons: `run3.py --cmp a b` = where the camera target of b is, against a, at the same 1/60 s.
"""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "out", "ie123", "hz120")
DELTA, CAM, NODES = 0x87EB378, 0x87EB120, 0x87EB260


def changed(x, y):
    return int((x != y).any(-1).sum()) > 4


def run(a):
    from hz120 import steps
    from ie import make_emu, put_words
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    m = int(os.environ.get("EMU3DS_VBLANK_MULT", "1"))
    e = make_emu(a[0])
    if "--orig" not in a:
        import even120
        put_words(e, even120.words("3"))
    rd = lambda x, t="u32": e.read(x, t) if e.host(x) else 0  # noqa: E731
    w = [(int(x.split(":")[0], 16), (x.split(":") + ["u32"])[1]) for x in opt("--watch", "").split(",") if x]
    at = opt("--at", "")
    at = (int(at.split(":")[0]), [[int(q, 16) for q in x.split("=")] for x in at.split(":")[1].split(",")]) if at else None
    seq = steps(a[2])
    n = int(a[1])
    seq += [(None, None)] * (n - len(seq))
    ev = int(opt("--shot", "0"))
    prev, new, delta, cam, watch, shots, low, nodes = None, [], [], [], [], [], [], []
    for f in range(n):
        for _ in range(m):
            e.touch = seq[f][1]
            e.step(seq[f][0])
            if at and rd(0x87EB0FC) and rd(rd(0x87EB0FC) + 0x598, "s32") >= at[0]:
                for x, v in at[1]:
                    e.write(x, v, 4)
                print("placed at", f, "clock", rd(rd(0x87EB0FC) + 0x598))
                at = None
            d, wd, h, p = e.fb
            im = np.frombuffer(d, np.uint8).reshape(h, p)[:, :wd * 4].reshape(h, wd, 4)[:, :, 2::-1].copy()
            new.append([changed(im[:h // 2], prev[:h // 2]), changed(im[h // 2:], prev[h // 2:])] if prev is not None else [0, 0])
            prev = im
            low.append(im[h // 2 + 168:h // 2 + 236:4, 48:350:8].copy())
            delta.append(rd(DELTA))
            c = rd(CAM)
            c = c + rd(c + 0x5F0) * 0x130 + 0x68 if c and rd(c + 0x5F0) < 8 else 0
            cam.append([rd(c + 4 * i, "s32") if c else 0 for i in range(6)])
            row, nd = [], rd(NODES)
            nd = rd(nd + 0x28) if nd else 0
            while nd and len(row) < 64:
                row.append([nd] + [rd(nd + 0xC + 4 * i, "s32") for i in range(3)])
                nd = rd(nd + 0x20)
            nodes.append(row + [[0] * 4] * (64 - len(row)))
            watch.append([rd(x, t) for x, t in w])
        if ev and f % ev == ev - 1:
            shots.append(im)
    nm = opt("--out", "r")
    if shots:
        from PIL import Image
        q = [Image.fromarray(s).resize((300, 360)) for s in shots]
        s = Image.new("RGB", (1500, 360 * ((len(q) + 4) // 5)))
        for i, x in enumerate(q):
            s.paste(x, (300 * (i % 5), 360 * (i // 5)))
        s.save(os.path.join(DIR, f"run3_{nm}.png"))
    e.touch = None
    if opt("--save"):
        e.save_state(opt("--save"))
    new = np.array(new)
    print(nm, "new pictures per second, top", [int(new[i:i + 60 * m, 0].sum()) for i in range(0, len(new), 60 * m)],
          "bottom", [int(new[i:i + 60 * m, 1].sum()) for i in range(0, len(new), 60 * m)],
          "delta", sorted(collections.Counter(delta).items()))
    np.savez(os.path.join(DIR, f"run3_{nm}.npz"), new=new, delta=delta, cam=np.array(cam), watch=np.array(watch), m=m, low=np.array(low), nodes=np.array(nodes))


def cmp(x, y):
    a, b = (np.load(os.path.join(DIR, f"run3_{k}.npz")) for k in (x, y))
    ca, cb = a["cam"][a["m"] - 1::a["m"]], b["cam"][b["m"] - 1::b["m"]]
    print(x, y, "camera target moved", [int(v) for v in ca[-1, 3:] - ca[0, 3:]], [int(v) for v in cb[-1, 3:] - cb[0, 3:]])
    d = cb[:, 3:] - ca[:, 3:]
    print("  difference every 30:", [[int(v) for v in d[i]] for i in range(0, len(d), 30)])
    if a["watch"].size:
        wa, wb = a["watch"][a["m"] - 1::a["m"]], b["watch"][b["m"] - 1::b["m"]]
        for i in range(0, len(wa), 15):
            print("  ", i, [int(v) for v in wa[i]], [int(v) for v in wb[i]])


if __name__ == "__main__":
    if sys.argv[1] == "--cmp":
        cmp(*sys.argv[2:4])
    else:
        run(sys.argv[1:])
