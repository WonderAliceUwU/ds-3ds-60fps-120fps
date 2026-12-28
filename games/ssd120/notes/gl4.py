"""OpenGL at 4x resolution: each picture of the original against the nearest one with the codes; the worst pair of each place side by side.

    python games/ssd120/notes/gl4.py L05_1,a1 out.png ["1.0:10:0.6"]       needs tools/wm120/build.sh --gl"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(__file__ + "/../../../..")
W, H, S, D = 256, 386, 4, ROOT + "/out/ssd120/"


def pictures(st, codes, press, a, b):
    f = f"{D}full_{os.getpid()}.raw"
    e = dict(os.environ, REFRESH="0" if codes else "1", ARM9X="0" if codes else "4", GLSCALE=str(S))
    r = subprocess.run([ROOT + "/out/wm120/glhost", ROOT + "/roms/Spiderman Shattered Dimensions.nds", "--secs", str(b + .1), "--state-in", D + f"st/{st}.mln",
                        "--keys", press, "--full", f"{a}:{b}", "--fullout", f] + (["--codes", ROOT + "/games/ssd120/codes.txt"] if codes else []),
                       env=e, capture_output=True, text=True)
    p = np.fromfile(f, "u1").reshape(-1, H * S, W * S, 4)[..., [2, 1, 0]].astype(np.int16)
    os.remove(f)
    return p, r.stderr.count("GL error")


rows, press = [], sys.argv[3] if len(sys.argv) > 3 else ""
for st in sys.argv[1].split(","):
    (o, e0), (c, e1) = pictures(st, 0, press, 1.5, 1.85), pictures(st, 1, press, 1.4, 1.95)
    far = []
    for i, x in enumerate(o):
        d = [float((np.abs(x[::3, ::3] - y[::3, ::3]).max(-1) > 24).mean()) for y in c]
        far.append((min(d), i, int(np.argmin(d))))
    w, i, j = max(far)
    print(f"{st}: {len(o)} pictures, unlike by {100 * np.median([f[0] for f in far]):.2f} % of the pixels, worst {100 * w:.2f} %; GL errors {e0} | {e1}", flush=True)
    rows.append(np.concatenate([o[i], c[j]], 1)[:, :, ::1].astype("u1"))
Image.fromarray(np.concatenate(rows, 0)).save(sys.argv[2])
