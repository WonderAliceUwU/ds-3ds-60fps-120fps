"""The same key script in the original, the 60 and the 120 build of IE3 (three processes), pictures compared.

    tour3.py <state> "<script>" [--at N] [--save-sheet name]
The script is one press per line of the tour: "A/90,DOWN/30,touch:265:60/90" = press 4 refreshes, then wait the rest;
"touch:250:31@20/60" holds it for 20.
At the end of every press the picture is compared with the original's (share of pixels that differ by more than 24, both
screens), and the refresh at which the picture first changed after the press and last changed are printed for each build.
Env: GAME=1|2|3 (3), IE_HZ120 IE_INTERP120 EMU3DS_CORE=rf as in run3.py."""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "../../../out/ie123/hz120")


def presses(s):
    for p in s.split(","):
        k, n = p.rsplit("/", 1)
        k, _, hold = k.partition("@")
        yield k, int(n), int(hold or 4)


def worker(which, state, script):
    from ie import make_emu, put_words
    m = int(os.environ["EMU3DS_VBLANK_MULT"])
    e = make_emu(state)
    if which != "o":
        import even120
        put_words(e, even120.words(os.environ.get("GAME", "3")))
    shots, first, last = [], [], []
    prev = None
    for k, n, hold in presses(script):
        fi = la = -1
        for f in range(n):
            for s in range(m):
                e.touch = None
                key = None
                if f < hold and k != "-":
                    if k.startswith("touch:"):
                        e.touch = tuple(int(v) for v in k.split(":")[1:])
                    else:
                        key = k
                e.step(key)
                data, w, h, pitch = e.fb
                a = np.frombuffer(bytes(data), np.uint8).reshape(-1, pitch)[:, :w * 4]
                small = a[::4, ::4].copy()
                if prev is not None and (np.abs(small.astype(int) - prev) > 24).mean() > 0.002:
                    la = f + s / m
                    fi = la if fi < 0 else fi
                prev = small.astype(int)
        shots.append(a.reshape(a.shape[0], -1, 4)[:, :, :3].copy())
        first.append(fi)
        last.append(la)
    np.savez_compressed(f"{OUT}/tour_{which}.npz", shots=np.array(shots), first=first, last=last)


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        worker(*sys.argv[2:5])
        sys.exit()
    state, script = sys.argv[1:3]
    ps = []
    for w, mult, drop in (("o", "1", ()), ("a", "1", ("IE_HZ120", "IE_INTERP120")), ("b", "2", ())):
        env = {k: v for k, v in os.environ.items() if k not in drop}
        env.update(EMU3DS_VBLANK_MULT=mult, IE_SAVEDIR="modtest/i3o_" + {"o": "ogre", "a": "spark", "b": "bomb"}[w])
        ps.append(subprocess.Popen([sys.executable, __file__, "--worker", w, state, script], env=env))
    assert all(p.wait() == 0 for p in ps)
    z = {w: np.load(f"{OUT}/tour_{w}.npz") for w in "oab"}
    print("press            differs % (60, 120) | first change, last change: original / 60 / 120")
    for i, (k, n, hold) in enumerate(presses(script)):
        s = {w: z[w]["shots"][i].astype(int) for w in "oab"}
        df = [100 * (np.abs(s[w] - s["o"]).max(2) > 24).mean() for w in "ab"]
        print(f"{i:2} {f'{k}@{hold}':18} {df[0]:5.2f} {df[1]:5.2f} | " + " / ".join(
            f"{z[w]['first'][i]:g}-{z[w]['last'][i]:g}" for w in "oab"))
    if "--save-sheet" in sys.argv:
        from PIL import Image
        n = len(z["o"]["shots"])
        h, w = z["o"]["shots"].shape[1:3]
        im = Image.new("RGB", (n * w // 3, h))
        for r, x in enumerate("oab"):
            for i in range(n):
                q = Image.fromarray(z[x]["shots"][i]).resize((w // 3, h // 3))
                im.paste(q, (i * (w // 3), r * (h // 3)))
        cols = 10
        rows = (n + cols - 1) // cols
        out = Image.new("RGB", (cols * w // 3, rows * h))
        for i in range(n):
            out.paste(im.crop((i * (w // 3), 0, (i + 1) * (w // 3), h)), ((i % cols) * (w // 3), (i // cols) * h))
        out.save(f"{OUT}/{sys.argv[sys.argv.index('--save-sheet') + 1]}.png")
