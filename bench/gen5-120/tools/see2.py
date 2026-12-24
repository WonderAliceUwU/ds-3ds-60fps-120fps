# per original step: the original's picture, and the nearest one of the 120 run for both screens
from tour import *
c=S+"/%s_all.txt"%G
n,i0,i1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); stp=int(sys.argv[4]) if len(sys.argv)>4 else 1
st,seq=SC[n]; m0,a=run(st,seq,warm=0); m1,b=run(st,seq,4,c,2,0)
ims=[]
for i in range(i0,i1,stp):
    ims+=[a[i],b[2*i],b[2*i+1]]
sheet(ims,"see.png",12)
