"""Walk-cycle check at 120 Hz: match each 120 Hz image (every 2nd VBlank) to the closest pose of the 60 Hz run
(template match on a crop, +-4 px). Same speed = the matched 60 Hz frame index advances ~1 per sample.
Usage: pose120.py <60.npy> <120.npy> 2 [x0,x1,y0,y1 bottom-screen crop; default Mark in field_rf.st]."""
import numpy as np, sys
a=np.load(sys.argv[1]).astype(np.int16); b=np.load(sys.argv[2]).astype(np.int16); mult=int(sys.argv[3]) if len(sys.argv)>3 else 2
h=a.shape[1]//2
x0,x1,y0,y1=(int(v) for v in sys.argv[4].split(",")) if len(sys.argv)>4 else (186,226,72,128)
def crop(f,dx=0,dy=0): return f[h+y0+dy:h+y1+dy, x0+dx:x1+dx]
ref=list(range(20,len(a)))
def best(f):
    sc=[]
    for i in ref:
        r=crop(a[i]); m=min(np.abs(crop(f,dx,dy)-r).mean() for dx in range(-4,5,2) for dy in range(-2,3,2))
        sc.append(m)
    return ref[int(np.argmin(sc))], min(sc)
seq=[best(b[k]) for k in range(40*mult, min(len(b), 40*mult+60*mult), mult)]
print(" ".join(str(i) for i,_ in seq))
print("mean match err %.1f" % np.mean([e for _,e in seq]))
