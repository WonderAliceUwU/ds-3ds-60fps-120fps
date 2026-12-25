"""python trace.py <state> "<keys>" <addr:type,...> : first VBlank and value of every change, original | patch (nothing drawn)."""
import subprocess, sys, os; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.abspath(H + "/../../../out/poky"); st, keys, mem = sys.argv[1:4]; tag = f"tr{os.getpid()}"
subprocess.run([sys.executable, H + "/ab.py", st, keys, tag, "--draw", "0-0", "--mem", mem], check=True, stdout=subprocess.DEVNULL)
for i, a in enumerate(mem.split(",")):
    print(a)
    for m in ("orig", "patch"):
        v = np.load(f"{O}/ab_{tag}_{m}.npz")["mem"][:, i]; k = [0] + [j for j in range(1, len(v)) if v[j] != v[j - 1]]
        print(f"  {m:5s} {len(k) - 1} changes:", " ".join(f"{j}:{v[j]:.6g}" for j in k[:18]), "... last", k[-1], f"{v[-1]:.6g}")
for m in ("orig", "patch"): os.remove(f"{O}/ab_{tag}_{m}.npz")
os.remove(f"{O}/ab_{tag}.png")
