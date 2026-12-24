from wm import *
import numpy as np,time
m=M(1,2); t=time.time(); ims=[]; last=None; ch=0; st=[]
for i in range(60*40):
    m.f("START" if i%240==200 else 0)
    a=m.scr(); 
    if last is not None: ch+=int((a!=last).any())
    last=a
    if i%120==119: ims.append(a); st.append(ch); ch=0
print(time.time()-t,st); sheet(ims,"o/boot.png",7)
