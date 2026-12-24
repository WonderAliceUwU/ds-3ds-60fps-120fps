# hero.py STATE KEYS STEPS: by picture: middle of the hero's polygons (px), layer scrolls, camera corner, MODE
from mid import *
st=sys.argv[1]; m=M(2,4,state=st,codes=CO); q=k(sys.argv[2]); m.f(q,n=60)
for i in range(int(sys.argv[3])*2):
    m.f(q); a,o,p=snapshot(m); w=p[(p[:,0].astype('u4')==0x1db300c4)]
    print(i,"n",len(w),"x %.2f y %.2f"%(w[:,3].mean()/256,w[:,4].mean()/256) if len(w) else "","bgx",a[5:9]&511,"cam",hex(m.r(0x21d8b18)),hex(m.r(0x23c4480+12)),"camback",hex(m.r(0x23c4428)),"d",hex(m.r(0x23c4420)))
