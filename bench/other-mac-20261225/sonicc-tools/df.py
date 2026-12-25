# df.py NAME : for each picture, changed pixels per screen and their box
import sys,glob,os,numpy as np
from PIL import Image
S=os.environ['S'];F=sorted(glob.glob(f'{S}/r/{sys.argv[1]}_*.ppm')); I=[np.asarray(Image.open(f)).astype(int) for f in F]
for f,a,b in list(zip(F[1:],I,I[1:]))[:int(sys.argv[2])]:
    o=f[-12:-4]
    for nm,s in(('top',slice(0,192)),('bot',slice(192,384))):
        ys,xs=np.where((a[s]!=b[s]).any(2)); o+=f' {nm} {len(xs):5d}'+(f' [{xs.min()},{ys.min()}-{xs.max()},{ys.max()}]' if len(xs) else '')
    print(o)
