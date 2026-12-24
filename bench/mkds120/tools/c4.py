# c4.py route t0 n out: n consecutive pictures of the 120 version, both screens
from clip import *
n,t0,m=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); st,k,_=R[n]
t,s,im=clip(st,k,t0,t0+m/119.65+.004,os.environ.get("V","120")); c=6
W=Image.new("RGB",(256*c,384*-(-m//c)))
for i in range(min(m,len(t))): W.paste(Image.fromarray(im[i]),(256*(i%c),384*(i//c)))
W.save(sys.argv[4]); print(s[:m])
