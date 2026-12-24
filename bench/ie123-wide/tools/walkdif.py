import numpy as np,sys
from PIL import Image
t=sys.argv[1]; a=np.load(f'out/wide/wk_{t}o.npy',mmap_mode='r'); b=np.load(f'out/wide/wk_{t}n.npy',mmap_mode='r'); n,h,w=a.shape; bp=w//400 if w<3000 else 4; bp=int(sys.argv[2])
def col(i): 
    d=(a[i]!=b[i]).reshape(h,w//bp,bp).any(2); c=np.nonzero(d.any(0))[0]; return c
R=[(i,col(i)) for i in range(n)]; D=[(i,c) for i,c in R if len(c)]
print(t,'pictures',n,'that differ',len(D))
runs=[]
for i,c in D:
    if runs and i-runs[-1][1]<=2: runs[-1][1]=i; runs[-1][2]=min(runs[-1][2],c[0]); runs[-1][3]=max(runs[-1][3],c[-1])
    else: runs.append([i,i,c[0],c[-1]])
for r in runs[:20]: print('  VBlanks',r[0],r[1],'columns',r[2],r[3])

a=np.load(f'out/wide/hp_{t}o.npy'); b=np.load(f'out/wide/hp_{t}n.npy'); d=np.nonzero(a!=b)[0]
print('heap words that differ',len(d),'of',len(a),[(hex(int(a[i])),hex(int(b[i]))) for i in d[:8]])

