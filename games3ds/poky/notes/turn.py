"""python turn.py <orig state> <patch state> "<keys>" <tag> <lo-hi> : long comparison in parts that fit in a minute.
Plays VBlanks lo..hi of the keys in both builds and saves the states <tag>_orig and <tag>_patch to start the next part from; the
recording (out/poky/ab_<tag>_*.npz, for phase.py) grows with every part. Every picture is drawn."""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from drive import *
import p60
def child(st, keys, tag, m, lo, hi, out):
    emu = new(f"ab_{m}"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
    if m == "patch": p60.apply(emu)
    fb = []; seen = set(p60.cros(emu)); L = p60.layout()
    ks = [p.split("*")[0] for p in keys.split(",") for _ in range(int((p.split("*") + ["1"])[1]))][lo:hi]
    def each(n):
        if m == "patch":
            b = p60.cros(emu); seen.intersection_update(b)
            for k in set(b) - seen:
                seen.add(k)
                for x, w in L.get(k, {}).items(): emu.write(b[k] + x, w, 4)
        fb.append(np.asarray(img(emu))[1::4, 1::4].copy())
    play(emu, ",".join(k + "*1" for k in ks), each)
    img(emu).save(f"{OUT}/end_{tag}_{m}.png"); emu.save_state(f"{ST}/{out}.st"); np.save(f"{OUT}/part_{tag}_{m}_{lo}.npy", np.array(fb)); os._exit(0)
if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 7: child(a[0], a[1], a[2], a[3], int(a[4]), int(a[5]), a[6])
    so, sp, keys, tag, lo, hi = *a[:4], *map(int, a[4].split("-"))
    ps = [subprocess.Popen([sys.executable, __file__, s, keys, tag, m, str(lo), str(hi), f"{tag}_{m}"]) for s, m in ((so, "orig"), (sp, "patch")) if s != "-"]      # "-": leave that build out
    assert not any(p.wait() for p in ps)
    for m, s in (("orig", so), ("patch", sp)):
        if s == "-": continue
        f = f"{OUT}/ab_{tag}_{m}.npz"; q = f"{OUT}/part_{tag}_{m}_{lo}.npy"; n = np.load(q); os.remove(q)
        if lo: n = np.concatenate([np.load(f)["fb"], n])
        np.savez(f, fb=n)
        print(m, len(n))
