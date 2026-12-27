"""Wide pictures as the device draws them (OpenGL, with the 3D of the sides), from tools/wm120's glhost. From the repository's root.

    .venv/bin/python games/eos120/notes/pictures.py NAME "STATE;KEY*n KEY*n" ...     -> out/eos120/NAME.png, the last picture of each
CODES=file for other codes (default: 120 and widescreen); EVERY=n keeps a picture each n sixtieths instead of the last."""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

os.chdir(os.path.abspath(__file__ + "/../../../.."))
sys.path.insert(0, "tools")
import wm  # noqa: E402

G, W, OUT = wm.Game("eos120"), 342, "out/eos120"
CODES, EVERY = os.environ.get("CODES", f"{OUT}/both.txt"), int(os.environ.get("EVERY", 0))


def one(job):
    n, (st, seq) = job[0], job[1].split(";")
    t, keys = .1, []
    for s in seq.split():
        k, c = s.split("*")
        if k != "_":
            keys.append(f"{t:.4f}:{wm.keys(k):x}:{int(c) / 60:.4f}")
        t += int(c) / 60
    f = f"{OUT}/gl_{os.getpid()}_{n}.raw"
    subprocess.run(["out/wm120/glhost", G.rom, "--secs", str(t + .02), "--state-in", G.state(st), "--keys", ",".join(keys),
                    "--full", f"{.1 if EVERY else t - .012}:{t + .02}", "--fullout", f, "--codes", CODES],
                   capture_output=True, env=dict(os.environ, REFRESH="0", ARM9X="0", WIDE=str(W), SCALE="1"))
    q = np.fromfile(f, "<u4").reshape(-1, 386, W)
    os.remove(f)
    return q[::2 * EVERY] if EVERY else q[-1:]


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        P = [p for q in ex.map(one, enumerate(sys.argv[2:])) for p in q]
    P = [np.pad(p, ((0, 4), (0, 4))) for p in P]
    P += [np.zeros_like(P[0])] * (-len(P) % 4)
    a = np.concatenate([np.concatenate(P[i:i + 4], 1) for i in range(0, len(P), 4)])
    Image.fromarray(np.stack([(a >> 16) & 255, (a >> 8) & 255, a & 255], -1).astype("u1")).save(f"{OUT}/{sys.argv[1]}.png")
