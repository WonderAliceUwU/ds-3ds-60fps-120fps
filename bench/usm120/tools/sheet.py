import sys,glob
from PIL import Image,ImageDraw
pre,out=sys.argv[1:3]; fs=sorted(glob.glob(pre+"_*.ppm")); n=len(fs); c=min(6,n); r=(n+c-1)//c
S=Image.new("RGB",(c*256,r*396))
for i,f in enumerate(fs):
    S.paste(Image.open(f),(i%c*256,i//c*396+12)); ImageDraw.Draw(S).text((i%c*256+2,i//c*396),f.split("_")[-1][:-4],fill="white")
S.save(out)
