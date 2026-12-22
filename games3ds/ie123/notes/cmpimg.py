"""Pictures that differ between two even120.py runs at mult 2: cmpimg.py <tagA> <tagB> (count, first ones, area)."""
import os, sys
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "out", "ie123", "hz120")
for scr in ("img", "top"):
  a, b = (np.load(os.path.join(D, f"even_{t}_2.npz"))[scr].astype(int) for t in sys.argv[1:3])
  bad = [(i, np.abs(x - y).max(2) > 8) for i, (x, y) in enumerate(zip(a, b)) if np.abs(x - y).max() > 8]
  print(f"{scr}: {len(bad)}/{min(len(a), len(b))} pictures differ")
  for i, d in bad[:4]:
      ys, xs = np.nonzero(d)
      print(f"  {i}: {len(xs)} px in x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}")
