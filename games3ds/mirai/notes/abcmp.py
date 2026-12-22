"""Compare two bench runs on a real-time axis: abcmp.py <dirA> <stepA> <dirB> <stepB>
Screenshots NNNNNN.png of run A every stepA VBlanks and of run B every stepB VBlanks are paired by index
(same real time when stepA/stepB = multA/multB). Prints the mean absolute pixel difference of the top
screen per pair and overall (0 = identical)."""
import os, sys
import numpy as np
from PIL import Image

def top(p):
    a = np.asarray(Image.open(p).convert("RGB"), dtype=np.int16)
    return a[: a.shape[0] // 2]

a, sa, b, sb = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4])
ds = []
i = 1
while os.path.exists(os.path.join(a, "%06d.png" % (i * sa))) and os.path.exists(os.path.join(b, "%06d.png" % (i * sb))):
    ds.append(float(np.abs(top(os.path.join(a, "%06d.png" % (i * sa))) - top(os.path.join(b, "%06d.png" % (i * sb)))).mean()))
    i += 1
print(" ".join("%.1f" % d for d in ds))
print("pairs %d, mean %.2f" % (len(ds), sum(ds) / max(1, len(ds))))
