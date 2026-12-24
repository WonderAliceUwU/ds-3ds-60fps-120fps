from tour import *
c=S+"/%s_all.txt"%G; st,seq=SC["main"]
m0,a=run(st,seq,warm=0); m1,b=run(st,seq,4,c,2,0)
def f(x): return [int(v) for v in x[0][120,192:200]&0xffffff],hash(x[0][108:155,186:218].tobytes())%9999
for i in range(22,34): print(i,f(a[i]),"|",f(b[2*i])[1],f(b[2*i+1])[1])
sheet([a[27],b[53],b[54],b[55]],"see.png",4)
from PIL import Image
im=Image.open("see.png"); w=Image.new("RGB",(4*160,200))
for k in range(4): w.paste(im.crop((k*260+180,105,k*260+220,155)).resize((160,200),0),(k*160,0))
w.save("see.png")
