# gl.py NAME STATE T0 T1 KEYS CODES : every 120 Hz image; flags image n far from both neighbours while they are close
import sys,os,glob,subprocess
import numpy as np
from PIL import Image
S=os.environ['S'];n,st,t0,t1,k,cf=sys.argv[1:7];t0=float(t0);t1=float(t1)
subprocess.run([sys.executable,S+'/h3.py',n,str(t1),'--in',st,'--keys',k,'--quiet','--scale','.02','--every',str(1/119.65),'--start',str(t0),'--r','2','--x','0','--cf',cf],check=True)
F=sorted(glob.glob(f'{S}/r/{n}_*.ppm'),key=lambda f:float(f.rsplit('_',1)[1][:-4]))
I=[np.asarray(Image.open(f)).astype(np.int16)[192:] for f in F]
d=lambda a,b:(np.abs(a-b).max(2)>40).sum()
R=[]
for i in range(1,len(I)-1):
    a,b,c=d(I[i-1],I[i]),d(I[i],I[i+1]),d(I[i-1],I[i+1]); R.append((min(a,b)-c,i,a,b,c))
R.sort(reverse=True); print(n,len(I),'images; worst:',[(F[i].rsplit('_',1)[1][:-4],a,b,c) for _,i,a,b,c in R[:6]])
