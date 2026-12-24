from wm import *; from concurrent.futures import ThreadPoolExecutor
import sys
def one(c,z,k):
    m=M(0 if c else 1,z,'street',c); o=[]
    H=(0x022438FC,0x02215CC4); h=[m.r(a) for a in H]
    while m.t<5:
        t=m.t-k/60; m.f('Y' if t>0 and (t%.4)<.1 else 0)
    return [(a-(m.r(b)))/4096 for a,b in zip(h,H)]
c,z=(None,1) if sys.argv[1]=='-' else (sys.argv[1],4)
r=[one(c,z,k) for k in range(12)]; print(sys.argv[1],'health lost, 12 timings:',[sum(x) for x in r],'mean',np.mean([sum(x) for x in r]))
