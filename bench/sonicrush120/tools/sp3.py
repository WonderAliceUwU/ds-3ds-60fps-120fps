from wm import *
from mem import rg
ims=[]
def quitto(fn,src="z11",ov=1):
    m=M(1,2,state=src); m.f(0,n=60); m.w(0x2055008,fn); m.w(0x2055004,ov)
    for k_,n in (("START",6),(0,60),("DOWN",6),(0,30),("A",6)): m.f(k_,n=n)
    return m
if __name__=="__main__":
    m=quitto(0x230c9f4); m.f(0,n=560); ims.append(m.scr()); m.save("s1"); print(rg(m))
    for i in range(6): m.f(0,touch=(128,120),n=8); m.f(0,n=30)
    m.f(0,n=200); ims.append(m.scr()); m.save("s2"); print(rg(m))
    for i in range(6): m.f(0,touch=(60+i%130,130),n=60); 
    ims.append(m.scr()); m.f(0,n=600);ims.append(m.scr()); print(rg(m)); 
    sheet(ims,"sp3.png",6)
