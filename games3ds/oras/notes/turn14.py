"""v1.4: a long scene, original against patch, in parts that fit in a minute, and where the patch gains or loses time.

    python turn14.py <orig state> <patch state> "<KEYS*frames,...>" <tag> <lo-hi>     ("-" leaves a build out)
    python turn14.py phase <tag> [step]            original VBlank > patch VBlank (difference, picture distance)
    python turn14.py sheet <tag> <v1,v2,...>       pictures side by side: original above, patch below

KEYS: names joined with +, NONE, T<x>_<y> (touch, bottom screen), MASH:A (4 of every 16 frames). Every VBlank is drawn. The states
<tag>_orig / <tag>_patch are where the next part starts. States are looked up in states/. EXCL=a,b leaves hooks out.
EVERY=10 draws and keeps only every 10th VBlank (phase and sheet then count in those): several times faster.
"""
import os, subprocess, sys
import numpy as np; np.seterr(all="ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../..")
sys.path.insert(0, HERE); sys.path.insert(0, ROOT + "/games3ds/tools")
from PIL import Image
OUT = ROOT + "/out/oras14/turn"; ST = ROOT + "/games3ds/oras/states"; os.makedirs(OUT, exist_ok=True)

def img(emu):
    d, w, h, p = emu.fb
    if emu.pixfmt == 1: return Image.frombuffer("RGBX", (w, h), d, "raw", "BGRX", p, 1).convert("RGB")
    return Image.frombuffer("RGB", (w, h), d, "raw", "BGR;16", p, 1)

def cached(Q):
    """Q.assemble with its results kept in out/oras14/asm.pkl (assembling every cave takes 40 s)."""
    import hashlib, pickle
    f = ROOT + "/out/oras14/asm.pkl"; d = pickle.load(open(f, "rb")) if os.path.exists(f) else {}; real = Q.assemble; n0 = len(d)
    def go(at, src):
        k = hashlib.sha1(f"{at}{src}".encode()).hexdigest()
        if k not in d: d[k] = real(at, src)
        return d[k]
    Q.assemble = go
    def save():
        if len(d) > n0: pickle.dump(d, open(f + str(os.getpid()), "wb")); os.replace(f + str(os.getpid()), f)
    return save

def start(state, m):
    import emu14, patch60_14 as Q
    from ab14 import apply14
    emu = emu14.new_emu14(); emu.run(1); emu.load_state(f"{ST}/{state}.st")
    if m == "patch":
        ex = set(os.environ.get("EXCL", "").split(","))
        save = cached(Q); apply14(emu, [h for h in Q.HOOKS if h not in ex]); save()
    return emu

def expand(spec):
    return [p.split("*")[0] for p in spec.split(",") for _ in range(int((p.split("*") + ["1"])[1]))]

def press(emu, k, n):
    emu.touch = None
    if k == "NONE": k = None
    elif k.startswith("MASH:"): k = k[5:] if n % 16 < 4 else None
    elif k[0] == "T" and k[1:2].isdigit(): emu.touch = tuple(int(v) for v in k[1:].split("_")); k = None
    emu.step(k)

def child(st, keys, tag, m, lo, hi):          # m may be "patch"
    emu = start(st, m); fb = []
    ev = int(os.environ.get("EVERY", 1))
    for n, k in enumerate(expand(keys)[lo:hi], lo):
        if ev > 3: emu.draw(n % ev >= ev - 3 or n >= hi - 4)
        press(emu, k, n)
        if n % ev == ev - 1: fb.append(np.asarray(img(emu))[1::4, 1::4].copy())
    img(emu).save(f"{OUT}/end_{tag}_{m}.png"); emu.save_state(f"{ST}/{tag}_{m}.st"); np.save(f"{OUT}/{tag}_{m}_part.npy", np.array(fb)); os._exit(0)

def phase(tag, st):
    o, p = (np.load(f"{OUT}/{tag}_{m}.npy")[:, 2:58:3, ::4].astype(np.float32) for m in ("orig", "patch"))
    o, p = o.reshape(len(o), -1), p.reshape(len(p), -1)
    D = np.sqrt(np.maximum((o ** 2).sum(1)[:, None] + (p ** 2).sum(1)[None] - 2 * o @ p.T, 0)) / o.shape[1] ** .5 + .05
    n, m = D.shape; A = np.full((n + 1, m + 1), np.inf); A[0, 0] = 0; B = np.zeros((n, m), np.int8)
    for i in range(n):
        for j in range(m):
            c = (A[i, j], A[i, j + 1], A[i + 1, j]); k = int(np.argmin(c)); B[i, j] = k; A[i + 1, j + 1] = c[k] + D[i, j]
    i, j, r, last = n - 1, m - 1, [], -st
    while i >= 0 and j >= 0:
        r.append((i, j, D[i, j])); k = B[i, j]; i -= k in (0, 1); j -= k in (0, 2)
    for i, j, d in r[::-1]:
        if i >= last + st: last = i; print(f"{i}>{j}({j - i:+d},{d:.0f})", end=" ")
    print()

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "phase": phase(a[1], int(a[2]) if len(a) > 2 else 20)
    elif a[0] == "sheet":
        v = [int(x) for x in a[2].split(",")]
        Image.fromarray(np.concatenate([np.concatenate([(b := np.load(f"{OUT}/{a[1]}_{m}.npy"))[min(x, len(b) - 1)] for x in v], 1) for m in ("orig", "patch")])).save(f"{OUT}/{a[1]}.png")
    elif a[0] == "--child": child(a[1], a[2], a[3], a[4], int(a[5]), int(a[6]))
    else:
        so, sp, keys, tag = a[:4]; lo, hi = a[4].split("-")
        ps = [(m, subprocess.Popen([sys.executable, __file__, "--child", s, keys, tag, m, lo, hi], stdout=subprocess.DEVNULL, stderr=open(f"{OUT}/{tag}_{m}.err", "w"))) for s, m in ((so, "orig"), (sp, "patch")) if s != "-"]
        for m, p in ps:
            if p.wait(): sys.exit(open(f"{OUT}/{tag}_{m}.err").read()[-1500:])
            f = f"{OUT}/{tag}_{m}.npy"; q = f"{OUT}/{tag}_{m}_part.npy"; n = np.load(q); os.remove(q)
            if int(lo): n = np.concatenate([np.load(f), n])
            np.save(f, n); print(m, len(n))
