"""Record every VBlank screenshot while holding a key (current patch60 words forced after the load), for pose120.py.
Usage: frames120.py <state> <out prefix> <vblanks> <key|STICK> [--ie2]  -> <out prefix>.npy (run at EMU3DS_VBLANK_MULT
1 and 2). --ie2: ie2_match.bench_patches() (an IE2 state) instead of patch60's words."""
import sys, os, numpy as np
sys.path.insert(0, ".")
if "--ie2" in sys.argv:
    import ie2_match
    words = ie2_match.bench_patches()
else:
    import patch60 as P
    words = P.patches()
from ie import make_emu
e = make_emu(sys.argv[1])
for a, (_, v) in words.items():
    if e.host(a): e.write(a, v, 4)
n = int(sys.argv[3]); key = sys.argv[4]; frames = []
if key == "STICK":
    e.stick = (1.0, 0.0); key = None
tmp = sys.argv[2] + "_tmp.png"
from PIL import Image
for i in range(n):
    e.step(key)
    e.screenshot(tmp)
    frames.append(np.asarray(Image.open(tmp).convert("RGB")))
np.save(sys.argv[2] + ".npy", np.stack(frames))
