from tour import *
from PIL import Image
c=S+"/%s_all.txt"%G
n,s,i0,i1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); off=int(sys.argv[5]) if len(sys.argv)>5 else 0
st,seq=SC[n]; cut=[];t=0
for x in seq:
    cut.append(x); t+=x[2]
    if t>i1+2: break
m0,a=run(st,cut,warm=0); m1,b=run(st,cut,4,c,2,0)
sheet([[a[i][s],b[2*i+off][s],b[2*i+1+off][s]] for i in range(i0,i1)],"see.png",12)
