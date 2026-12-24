"""mid.py TAG [first] [n] [crop x0,y0,x1,y1] [scr]: sheet of 120 fps frames with the originals that match; also in-betweenness"""
import sys,numpy as np
from PIL import Image,ImageDraw
R="<repo>/out/usm/"
tag=sys.argv[1]; f=int(sys.argv[2]) if len(sys.argv)>2 else 0; n=int(sys.argv[3]) if len(sys.argv)>3 else 8
c=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else [0,0,256,192]
s=sys.argv[5] if len(sys.argv)>5 else ''
z=np.load(R+tag+'.npz'); o,x=z['o'+s],z['x'+s]
def im(a): return Image.fromarray(np.stack([(a>>16)&255,(a>>8)&255,a&255],-1).astype('u1')).crop(c)
k=max(1,min(4,1900//(4*(c[2]-c[0])))); w,h=(c[2]-c[0])*k,(c[3]-c[1])*k
S=Image.new('RGB',(w*4,(h+12)*((n+3)//4)));D=ImageDraw.Draw(S)
H={a.tobytes():i for i,a in enumerate(o)}
for i in range(n):
    p=(i%4*w,i//4*(h+12)); S.paste(im(x[f+i]).resize((w,h),0),(p[0],p[1]+12)); D.text(p,f'{f+i} orig {H.get(x[f+i].tobytes(),"-")}',fill='white')
S.save(R+'mid_'+tag+'.png'); print(S.size)
