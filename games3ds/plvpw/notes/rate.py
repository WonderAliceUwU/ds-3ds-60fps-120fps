"""How many different pictures a second, on each screen, and pictures that do not belong between their neighbours.

    rate.py STATE|PLACE[:WARM] KEYS [STEPS60] [orig|patch]    default: 60 refreshes of 60 Hz, both. WARM: 1/60 s to let the place open first (default 200)
For each screen: new pictures out of the refreshes of the display, the longest wait, and `odd`: pictures far from both neighbours while the neighbours are alike."""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, "games3ds/plvpw/notes")


def run(place, keys, n, who):
    from pl import PL, Bench, Emu3DS
    from same import SCRIPTS
    p, _, warm = place.partition(":")
    st = p.endswith(".st")
    g = PL(f"rate{os.getpid()}", fps=120 if who == "patch" else 60)
    g.load(p if st else "out/pl/base.st", patch=who == "patch")
    b = Bench(g)
    if not st:
        b.goto(*[int(x) for x in p.split(",")])
    f = SCRIPTS[keys]()
    g.write(b.STOP, 0xFFFFFFFF)

    def step():
        b.fill(f, 1 << 30)
        Emu3DS.step(g)
    for _ in range(int(warm or (0 if st else 200)) * g.mult):
        step()
    g.draw(True)
    for _ in range(4):
        step()
    pics, s0 = [], b.now()
    for _ in range(n * g.mult):
        step()
        data, w, h, pitch = g.fb
        a = np.frombuffer(bytes(data), "u1")[:pitch * h].reshape(h, pitch, )
        a = a.reshape(h, -1, 4)[:, :w, :3] if g.pixfmt == 1 else a.reshape(h, -1, 2)[:, :w]
        pics.append(a[::2, ::2].astype(np.int16))
    d = lambda x, y: float(abs(x - y).mean())
    out = [f"{who:5} {place} {keys}: steps {b.now() - s0} of {n}/60 s"]
    H = pics[0].shape[0]
    for name, sl in (("top", slice(0, H // 2)), ("bottom", slice(H // 2, H))):
        q = [x[sl] for x in pics]
        new = [i for i in range(1, len(q)) if (q[i] != q[i - 1]).any()]
        gap = max(np.diff([0] + new + [len(q)])) if new else len(q)
        odd = [i for i in new if i + 1 < len(q) and min(d(q[i], q[i - 1]), d(q[i], q[i + 1])) > 3 * d(q[i - 1], q[i + 1]) + 1]
        out.append(f"{name} {len(new)} of {len(q)} (wait {gap}) odd {len(odd)}")
    print("; ".join(out), flush=True)
    os._exit(0)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[-1] == "run":
        run(a[0], a[1], int(a[2]), a[3])
    n = a[2] if len(a) > 2 else "60"
    who = a[3:] or ["orig", "patch"]
    r = [subprocess.Popen([sys.executable, sys.argv[0], a[0], a[1], n, w, "run"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) for w in who]
    for x in r:
        print(x.communicate()[0].strip().split("\n")[-1])
