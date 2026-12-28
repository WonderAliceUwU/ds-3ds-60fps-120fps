"""Original against patch from the same state, per VBlank.
    python ab.py <state> "<keys>" [tag] [--every k] [--mem addr:type,...] [--sheet n] [--skip orig]
Two processes in parallel (orig = mod's per-frame counter only, nothing changed). Writes out/poky/ab_<tag>_<mode>.npz:
fb (n,120,100,3) small pictures, cnt (main loops), boost, mode (sys+0xD), mem. Then prints a summary:
rate = pictures that changed per 60 VBlanks (top / bottom), and for each memory address the value every 1/8th.
Env HOOKS_OFF via OFF=name,name (p60)."""
import os, signal, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from drive import *
import p60
SYS = None; DRAW = None
def child(state, keys, tag, mode, mem):
    state = state.split("/")[-1 if mode == "patch" else 0]      # "a/b": the original starts at a, the patch at b (same moment of a scene, cut.py)
    emu = new(f"ab_{mode}"); emu.run(1); emu.load_state(f"{ST}/{state}.st")
    if mode == "orig":
        L = p60.layout()["code"]; a = p60.HOOKS["VBL"][1]; c = p60.GAP["code"][0][0]
        n = len(p60.assemble(c, p60.VBL()))
        for i in range(n): emu.write(c + 4 * i, L[c + 4 * i], 4)
        emu.write(a, L[a], 4)
    else: print("patched:", p60.apply(emu), "loaded:", list(p60.cros(emu)))
    fb, meta, vals = [], [], []; seen = set(p60.cros(emu)); L = p60.layout()
    def each(n):
        signal.alarm(20)         # a VBlank that takes 20 s is a hang
        if mode == "patch":      # modules loaded during the run: patch them on their first VBlank
            c = p60.cros(emu); new_ = set(c) - seen; seen.intersection_update(c); seen.update(new_)
            for m in new_ & set(L):
                for x, w in L[m].items(): emu.write(c[m] + x, w, 4)
                print(f"patched {m} at VBlank {n}")
        d, w, h, p = emu.fb
        a = np.frombuffer(d, np.uint8).reshape(h, p // 4, 4)[:, :w, 2::-1] if emu.pixfmt == 1 else np.asarray(img(emu))
        fb.append(a[1::4, 1::4].copy())
        s = emu.read(p60.SYSP); meta.append((emu.read(p60.CNT), emu.read(p60.BOOST, "u8"), emu.read(s + 0xD, "u8") if s else 9))
        vals.append([emu.read(x, t) if emu.host(x) else 0 for x, t in mem])
    play(emu, keys, each, DRAW)
    np.savez(f"{OUT}/ab_{tag}_{mode}.npz", fb=np.array(fb), meta=np.array(meta), mem=np.array(vals, float).reshape(len(fb), -1))
def rate(fb):
    d = np.abs(np.diff(fb.astype(np.int16), axis=0)); h = fb.shape[1] // 2
    return [(d[:, s].reshape(len(d), -1).max(1) > 2) for s in (slice(0, h), slice(h, None))]
def summary(tag, mem):
    for m in ("orig", "patch"):
        f = f"{OUT}/ab_{tag}_{m}.npz"
        if not os.path.exists(f): continue
        z = np.load(f); t, b = rate(z["fb"]); n = len(t); k = z["meta"]
        seg = [f"{int(t[i:i+60].sum())}/{int(b[i:i+60].sum())}" for i in range(0, n - 30, 60)]
        print(f"{m:5s} n={n} changed top/bottom per 60: {' '.join(seg[:24])} | mode {k[0][2]}->{k[-1][2]} boost {k[:,1].mean():.2f} loops {k[-1][0]-k[0][0]}")
        for i, (a, ty) in enumerate(mem):
            v = z["mem"][:, i]; print(f"      {a:08x} " + " ".join(f"{x:.5g}" for x in v[::max(1, n // 12)]))
def match(tag, win=40):
    """Which original picture (top screen) is closest to each patch picture: lag = orig index - patch index.
    Steady lag = same speed; a lag that grows by one per VBlank = double speed."""
    o, p = (np.load(f"{OUT}/ab_{tag}_{m}.npz")["fb"][:, :60].astype(np.int16) for m in ("orig", "patch")); r = []
    for i in range(5, min(len(o), len(p)), 10):
        lo = max(0, i - win); d = np.abs(o[lo:i + win] - p[i]).mean((1, 2, 3)); k = int(d.argmin()); r.append(f"{lo + k - i:+d}({d[k]:.1f})")
    print("      lag (diff) every 10:", " ".join(r))
def contact(tag, k):
    o = [np.load(f"{OUT}/ab_{tag}_{m}.npz")["fb"] for m in ("orig", "patch") if os.path.exists(f"{OUT}/ab_{tag}_{m}.npz")]
    ix = k if isinstance(k, list) else np.linspace(0, len(o[0]) - 1, k).astype(int)
    if isinstance(k, list): o = [x[:, :60] for x in o]       # top screen only, 15 a row, original over patch
    im = np.concatenate([np.concatenate([x[min(i, len(x) - 1)] for i in list(ix[j:j + 15]) + [0] * max(0, min(15, len(ix)) - len(ix[j:j + 15]))], 1) for j in range(0, len(ix), 15) for x in o], 0)
    Image.fromarray(im).resize((im.shape[1] * 3 // 2, im.shape[0] * 3 // 2)).save(f"{OUT}/ab_{tag}.png")
def parse_mem(s): return [(int(x.split(":")[0], 16), (x.split(":") + ["f32"])[1]) for x in s.split(",") if x]
if __name__ == "__main__":
    a = sys.argv[1:]; opt = {}
    while any(x.startswith("--") for x in a):
        i = next(i for i, x in enumerate(a) if x.startswith("--")); opt[a[i][2:]] = a[i + 1]; del a[i:i + 2]
    st, keys, tag = a[0], a[1], a[2] if len(a) > 2 else a[0]; mem = parse_mem(opt.get("mem", ""))
    if "draw" in opt:            # --draw a-b: only these VBlanks are drawn (0-0: memory only, 500 fps)
        lo, hi = map(int, opt["draw"].split("-")); ev = int(opt.get("every", 0))      # --every k: draw only the 7 VBlanks before each k-th one; the sheet shows those
        kl, kh = map(int, opt.get("also", "0-0").split("-"))    # --also a-b: draw all of these too (transitions need it)
        DRAW = lambda n: kl <= n < kh or lo <= n < hi and (not ev or n % ev >= ev - 7)
    if "child" in opt: child(st, keys, tag, opt["child"], mem); sys.exit()
    ps = [subprocess.Popen([sys.executable, __file__, st, keys, tag, "--child", m, "--mem", opt.get("mem", "")] + (["--draw", opt["draw"], "--every", opt.get("every", "0"), "--also", opt.get("also", "0-0")] if "draw" in opt else [])) for m in ("orig", "patch") if m != opt.get("skip")]
    if any(p.wait() for p in ps): sys.exit("child failed")
    summary(tag, mem)
    if "every" in opt:
        contact(tag, list(range(lo + ev - 1 - lo % ev, hi, ev))); sys.exit()
    if "skip" not in opt: match(tag)
    contact(tag, int(opt.get("sheet", 10)))
