import sys,glob,os
import numpy as np
from PIL import Image,ImageDraw
S=os.environ['S'];n,t0,c=sys.argv[1],float(sys.argv[2]),int(sys.argv[3])
F=sorted(glob.glob(f'{S}/r/{n}_*.ppm'),key=lambda f:float(f.rsplit('_',1)[1][:-4])); F=[f for f in F if float(f.rsplit('_',1)[1][:-4])>=t0][:c]
I=[np.asarray(Image.open(f)).astype(int)[192:] for f in F]
m=sum((np.abs(a-b).max(2)>40).astype(int) for a,b in zip(I,I[1:])); ys,xs=np.where(m>1)
x0,x1,y0,y1=[int(v) for v in(np.percentile(xs,1),np.percentile(xs,99),np.percentile(ys,1),np.percentile(ys,99))]; print('box',x0,y0,x1,y1)
C=6;W,H=256,192
im=Image.new('RGB',(C*W,((len(F)+C-1)//C)*H))
for i,f in enumerate(F):
    p=Image.open(f).crop((0,192,256,384)); ImageDraw.Draw(p).text((2,2),f.rsplit('_',1)[1][:-4],fill=(255,0,255)); im.paste(p,(i%C*W,i//C*H))
im.save(S+'/vs_'+n+'.png')
