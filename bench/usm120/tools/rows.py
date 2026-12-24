import sys,numpy as np
from PIL import Image,ImageDraw
R="<repo>/out/usm/"
tag,s,rows,box=sys.argv[1],sys.argv[2].strip('-'),[int(v) for v in sys.argv[3].split(',')],[int(v) for v in sys.argv[4].split(',')]
off=int(sys.argv[5]) if len(sys.argv)>5 else 1
z=np.load(R+tag+'.npz');o,x=z['o'+s],z['x'+s]; w,h=box[2]-box[0],box[3]-box[1]; k=max(1,380//w)
f=lambda a:Image.fromarray(np.stack([(a>>16)&255,(a>>8)&255,a&255],-1).astype('u1')).crop(box).resize((w*k,h*k),0)
S=Image.new('RGB',(w*k*5,(h*k+12)*len(rows)));D=ImageDraw.Draw(S)
for r,i in enumerate(rows):
    q=2*i+int(z['x'+s].shape[0]*0+1)
    for c,(n,a) in enumerate([('orig prev',o[i+off-1]),('120 half',x[q-1]),('120 whole',x[q]),('orig',o[i+off]),('120 half next',x[q+1])]):
        S.paste(f(a),(c*w*k,r*(h*k+12)+12));D.text((c*w*k,r*(h*k+12)),f'{i} {n}')
S.save(R+'rows.png');print(S.size)
